import os
from functools import wraps
from flask import Flask, flash, redirect, render_template, request, session, make_response, send_from_directory, abort, jsonify, url_for
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime, timedelta
from sqlalchemy.exc import SQLAlchemyError
from pypdf import PdfReader, PdfWriter
import re
from urllib.parse import urlsplit

import shutil

from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from extensions import csrf, db
from flask_wtf.csrf import CSRFError
from sqlalchemy import func, or_, text, update
from pathlib import Path
import uuid

# Configure application
app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=1)
basedir = os.path.abspath(os.path.dirname(__file__))
# Paths can be overridden with environment variables (the tests use this to stay off real data).
# Defaults are the same files and folders the app has always used.
if os.environ.get("LETTER_ARCHIVE_SESSION_DIR"):
    app.config["SESSION_FILE_DIR"] = os.environ["LETTER_ARCHIVE_SESSION_DIR"]
Session(app)
DATABASE_PATH = os.environ.get("LETTER_ARCHIVE_DB", os.path.join(basedir, "transcribe.db"))
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + DATABASE_PATH
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.abspath(os.environ.get("LETTER_ARCHIVE_UPLOADS", os.path.join(basedir, "uploads")))
# Signs the CSRF tokens. Set SECRET_KEY in the environment for any deployed copy; without it each
# process makes its own random key, so tokens only survive until the app restarts (and break across workers).
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32).hex()
# A letter page can stay open for hours while someone types, so a token must not time out mid-session
app.config["WTF_CSRF_TIME_LIMIT"] = None
db.init_app(app)
csrf.init_app(app)
ALLOWED_EXTENSIONS = [".pdf", ".png", ".jpg", ".jpeg"]
# The first bytes every real file of that type starts with, used to reject renamed files
IMAGE_SIGNATURES = {
    ".png": b"\x89PNG\r\n\x1a\n",
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
}
# Reject request bodies over 25 MB (Flask raises RequestEntityTooLarge, handled below)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
from models import Letter, User, Page, Tag, RateHit  # noqa: E402
import flags  # noqa: E402
import search  # noqa: E402
import drafting  # noqa: E402
import pairing  # noqa: E402

LINK_EXPIRED = "This link has expired. Generate a new code on your computer."


def phone_response(template, status=200, **context):
    """A phone page. The token is in the URL, so keep it out of Referer headers and caches."""
    response = make_response(render_template(template, **context), status)
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(RequestEntityTooLarge)
def file_too_large(error):
    if request.path.startswith("/m/"):
        token = (request.view_args or {}).get("token", "")
        if not pairing.is_usable(token):
            return phone_response("phone_message.html", 404, title="Link expired", message=LINK_EXPIRED)
        return phone_response("phone_upload.html", 413, token=token,
                              error_message="Those photos are too large. The limit is 25 MB in total, so send fewer photos at a time.")
    return render_template("upload.html", error_message="That file is too large. The limit is 25 MB."), 413

CSRF_MESSAGE = "Your session expired. Reload the page and try again."


@app.errorhandler(CSRFError)
def csrf_failed(error):
    """A form or fetch arrived without a valid token: JSON for fetch calls, the apology page for forms."""
    if request.accept_mimetypes.best == "application/json" or request.is_json:
        return jsonify(error=CSRF_MESSAGE), 400
    return apology(CSRF_MESSAGE)


TOO_MANY_MESSAGE = "Too many requests. Wait a minute and try again."


def too_many_requests(retry_after=60):
    """A limited request: 429 with Retry-After. JSON for fetch calls, the apology page for forms."""
    if request.accept_mimetypes.best == "application/json" or request.is_json:
        response = jsonify(error=TOO_MANY_MESSAGE)
        response.status_code = 429
    else:
        response = make_response(*apology(TOO_MANY_MESSAGE, 429))
    response.headers["Retry-After"] = str(retry_after)
    return response


with app.app_context():
    db.create_all()
    search.init_search_index()

app.add_template_filter(search.highlight_markup, "highlight")
app.add_template_filter(flags.render, "flagged")

def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function

@app.route("/logout", methods=["POST"])
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")

@app.route("/")
@login_required
def index():
    query = text("""
    SELECT
        letters.id,
        letters.sender,
        letters.recipient,
        letters.filename,
        letters.letter_date,
        letters.status,
        GROUP_CONCAT(pages.transcription, ' ') AS transcribed_pages
    FROM letters
    LEFT JOIN (
        SELECT letter_id, transcription
        FROM pages
        ORDER BY page_number ASC
    ) AS pages ON letters.id = pages.letter_id
    WHERE letters.owner_id = :user_id
    GROUP BY letters.id
""")
    rows = db.session.execute(query, {"user_id": session["user_id"]}).mappings().all()

    # One query for every tag on this user's letters, grouped by letter id
    tag_rows = db.session.execute(
        text("""
            SELECT tags.letter_id, tags.name
            FROM tags
            JOIN letters ON letters.id = tags.letter_id
            WHERE letters.owner_id = :user_id
            ORDER BY tags.id
        """),
        {"user_id": session["user_id"]},
    ).all()
    tags_by_letter = {}
    for letter_id, name in tag_rows:
        tags_by_letter.setdefault(letter_id, []).append(name)

    letters = [{**row, "tags": tags_by_letter.get(row["id"], []), "snippet": None} for row in rows]
    query = request.args.get("q", "").strip()
    has_letters = bool(letters)
    matches = search.search_letters(session["user_id"], query)
    if matches is not None:
        # Keep only matching letters, best match first, each with its highlighted snippet
        by_id = {letter["id"]: letter for letter in letters}
        letters = [{**by_id[letter_id], "snippet": snippet} for letter_id, snippet in matches if letter_id in by_id]
    return render_template("index.html", letters = letters, query = query, searched = matches is not None, has_letters = has_letters)
@app.route("/details")
@login_required
def details():
    letter_id = request.args.get('id', type=int)
    if letter_id is None:
        abort(404)
    # Only the owner can open a letter; pages come from that letter, so they are owner-checked too
    letter = db.session.execute(db.select(Letter).filter_by(id=letter_id, owner_id = session["user_id"])).scalars().first()
    if letter is None:
        abort(404)
    query = request.args.get("q", "").strip()
    # With a search, each page gets a read-only preview of its transcription with the matches highlighted
    previews = {page.id: search.highlight_terms(page.transcription, query) for page in letter.pages} if query else {}
    uncertain_count = sum(flags.count(page.transcription) for page in letter.pages)
    return render_template("details.html", letter = letter, pages = letter.pages, query = query, previews = previews,
                           uncertain_count = uncertain_count,
                           drafting_enabled = drafting.is_configured(), reviewed_message = drafting.REVIEWED_MESSAGE)
    
    
@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "GET":
        return render_template("upload.html")
    if request.method == "POST":
        try:
            letter_object, pages = create_letter_from_uploads(
                session["user_id"], request.files.getlist("file"),
                request.form.get("sender"), request.form.get("recipient"), request.form.get("date"))
        except UploadRejected as rejected:
            return render_template("upload.html", error_message=rejected.message, form=request.form), rejected.status
        return render_template("upload.html", success_message = "File uploaded successfully", pages = pages, id = letter_object.id )

@app.route("/pair", methods=["POST"])
@login_required
def create_pairing():
    """Start a phone pairing for the logged-in user. The raw token only appears in the two URLs returned."""
    token = pairing.create_pairing(session["user_id"])
    url = url_for("phone_upload", token=token, _external=True)
    response = jsonify(url=url, svg=pairing.qr_svg(url), expires_in=pairing.LIFETIME_SECONDS,
                       status_url=url_for("pair_status", token=token))
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/pair/<token>/status")
@login_required
def pair_status(token):
    """Where the phone upload is at. Only the user who made the pairing can ask."""
    status = pairing.pairing_status(token, session["user_id"])
    if status is None:
        abort(404)
    response = jsonify(status)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/m/<token>", methods=["GET", "POST"])
@csrf.exempt  # the phone has no session to hold a token; the one-time URL is the credential
def phone_upload(token):
    """The phone's page. No login: the unguessable one-time token in the URL is the credential."""
    if request.method == "GET":
        if not pairing.is_usable(token):
            return phone_response("phone_message.html", 404, title="Link expired", message=LINK_EXPIRED)
        return phone_response("phone_upload.html", token=token)

    # Read the files first: a too-large request fails here, before the token is spent
    uploads = request.files.getlist("file")
    claimed = pairing.claim_pairing(token)
    if claimed is None:
        return phone_response("phone_message.html", 404, title="Link expired", message=LINK_EXPIRED)
    pairing_id, user_id = claimed
    try:
        create_letter_from_uploads(
            user_id, uploads, "", "", "", images_only=True,
            before_commit=lambda letter: pairing.finish_pairing(pairing_id, letter.id))
    except UploadRejected as rejected:
        pairing.release_pairing(pairing_id)
        return phone_response("phone_upload.html", rejected.status, token=token, error_message=rejected.message)
    return phone_response("phone_message.html", 200, title="Sent", message="Your photos are on their way. Check your computer.")


@app.route('/upload/<path:filename>')
@login_required
def view_file(filename):
    print("IN VIEW FILE")
    print("FILENAME: ", filename)
    try:
        page = db.session.execute(db.select(Page).filter_by(file_path = filename)).scalars().first()
        if page and page.letter.owner_id == session["user_id"]: 
            print("RIGHT OWNER")
            return send_from_directory(app.config['UPLOAD_FOLDER'], page.file_path)
        else: 
            abort(404)
       
    except FileNotFoundError:
        abort(404)

class UploadRejected(Exception):
    """An upload that can't be accepted. message is shown to the user, status is the HTTP status."""
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def create_letter_from_uploads(owner_id, uploads, sender, recipient, date, images_only=False, before_commit=None):
    """Validate the uploaded files and save them as one letter owned by owner_id.
    Returns (letter, pages). Raises UploadRejected, with nothing saved, if anything is wrong.
    before_commit(letter) runs in the same transaction, just before the commit."""
    uploads = [f for f in uploads if f and f.filename]

    # Validate before anything is written to disk or the database
    if not uploads:
        raise UploadRejected("Choose at least one file")
    files = []  # (sanitized name, extension, file)
    for f in uploads:
        name = secure_filename(f.filename)
        extension = os.path.splitext(name)[1].lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise UploadRejected("Only PDF, PNG and JPG files are allowed.")
        if images_only and extension == ".pdf":
            raise UploadRejected("Only PNG and JPG photos can be sent from a phone.")
        files.append((name, extension, f))
    is_pdf = any(extension == ".pdf" for _, extension, _ in files)
    if is_pdf and len(files) > 1:
        raise UploadRejected("Upload one PDF, or one or more images, not both.")
    files.sort(key=lambda item: natural_sort_key(item[0]))
    first_name = files[0][0]

    id_string = str(uuid.uuid4())
    folder = os.path.join(app.config['UPLOAD_FOLDER'], id_string)
    os.makedirs(folder, exist_ok=True)
    try:
        letter_object = Letter(owner_id=owner_id, letter_date=date, sender=sender, recipient=recipient, filename=first_name)
        db.session.add(letter_object)
        db.session.flush()
        if is_pdf:
            files[0][2].save(f'{folder}/{id_string}')
            pages = split_pdf_to_individual_files({first_name}, f'{folder}/{id_string}', folder, letter_object.id)
        else:
            pages = save_images_as_pages(files, folder, letter_object.id)
        search.reindex_letter(letter_object.id)
        if before_commit:
            before_commit(letter_object)
        db.session.commit()
    except Exception as error:
        # Not a readable file (or something else failed): undo the Letter/Page rows and remove the folder
        db.session.rollback()
        shutil.rmtree(folder, ignore_errors=True)
        failed_name = error.filename if isinstance(error, UnreadableFile) else first_name
        raise UploadRejected(f"{failed_name} could not be read. Check that it is a valid PDF, PNG or JPG.") from error
    return letter_object, pages


class UnreadableFile(Exception):
    """An uploaded file whose content doesn't match its type. Carries the user's filename for the error message."""
    def __init__(self, filename):
        super().__init__(filename)
        self.filename = filename


def natural_sort_key(name):
    """Sort key that compares numbers as numbers, ignoring case: scan_2 comes before scan_10."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", name)]


def save_images_as_pages(images, output_dir, id):
    """Save PNG/JPG uploads, already in page order, as page_1, page_2, ... of one letter.
    images is a list of (sanitized name, extension, file). Raises UnreadableFile for a file that isn't really that type."""
    page_objects = []
    for number, (name, extension, file) in enumerate(images, start=1):
        # Keep the extension on disk so send_from_directory serves the right content type
        page_name = f"page_{number}{extension}"
        page_path = os.path.join(output_dir, page_name)
        file.save(page_path)
        with open(page_path, "rb") as f:
            start = f.read(8)
        if not start.startswith(IMAGE_SIGNATURES[extension]):
            raise UnreadableFile(name)
        page_object = Page(letter_id = id, page_number = number, file_path = f'{os.path.basename(output_dir)}/{page_name}', transcription = "")
        db.session.add(page_object)
        page_objects.append(page_object)
    return page_objects

def split_pdf_to_individual_files(filename, input_path, output_dir, id):
 
    reader = PdfReader(input_path)
    print("INPUT PATH: ", input_path)
    total_pages = len(reader.pages)
    # print("OUTPUT DIR: ", output_dir)
    # print("INPUT DIR: ", input_path)
    print("OS PATH BASENAME : ", os.path.basename(output_dir))
    pages = []
    page_objects = []
    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        pages.append(f'{os.path.basename(output_dir)}/page_{i+1}.pdf')
        """
        letter_id = db.Column(db.Integer, db.ForeignKey("letters.id"), nullable=False)
        page_number = db.Column(db.Integer, nullable=False)
        file_path = db.Column(db.Text, nullable=False)
        transcription = db.Column(db.Text)
        """
        page_object = Page(letter_id = id, page_number= i+1, file_path = f'{os.path.basename(output_dir)}/page_{i+1}.pdf', transcription = "")
        db.session.add(page_object)
        # db.execute("INSERT INTO pages (letter_id, page_number, file_path VALUES (?, ?, ?);", i+1, output_dir)
        # Create a unique filename for each page
        output_filename = f"{output_dir}/page_{i + 1}.pdf"
        # print(output_filename)
        with open(output_filename, "wb") as out:
            writer.write(out)
        page_objects.append(page_object)
    print(pages)
    print(f"Successfully split {total_pages} pages into individual files in '{output_dir}'.")
    return page_objects
@app.route("/submit", methods = ["POST"])
@login_required
def submit_pages():
    if request.method == "POST":
        
        print("IN SUBMIT FUNCTION")
        print(request.form)
        print(request.form.getlist('tag'))
        #   user = User.query.filter_by(username=request.form.get("username")).first()
        # get pages by filtering by letter id and user id
        letter_id = request.form.get('id', type=int)
        letter = db.session.execute(db.select(Letter).filter_by(id=letter_id, owner_id = session["user_id"])).scalars().first()
        if letter is None:
            return apology("Incorrect LETTER")
        status = request.form.get('status')
        if status not in ("draft", "reviewed"):
            return apology("Invalid status")
        for page in letter.pages:
            text_value = request.form.get(str(page.id))
            # Only overwrite a transcription when the form actually sent one
            if text_value is not None:
                page.transcription = text_value

        # Letter details: only overwrite what the form actually sent
        for field, column in (("sender", "sender"), ("recipient", "recipient"), ("date", "letter_date")):
            value = request.form.get(field)
            if value is not None:
                setattr(letter, column, value.strip())

        # Replace the letter's tags with the submitted set (trimmed, de-duplicated, order kept)
        names = list(dict.fromkeys(t.strip() for t in request.form.getlist('tag') if t.strip()))
        letter.tags = [Tag(name=n) for n in names]
        
        print("LETTER: ", letter)
        letter.status = status
        search.reindex_letter(letter.id)
        db.session.commit()

        # print("pages: ", pages)
        # update letter and pages with values from the form 
        
        
    return redirect("/")
@app.route("/autosave", methods = ["POST"])
@login_required
def autosave():
    """
    1. no JSON body
    2. page id missing or not a valid number
    3. transcription missing
    4. page not found, or not yours

    """
    print("IN AUTOSAVE")
    
    data = request.get_json() 
    if not data: 
        abort(400)
    
    print(data.get("page"))
    print(type(data.get("page")))
    try:
        value = int(data.get("page"))
    except (ValueError, TypeError) as e:
        print(f"Conversion failed: {e}")
        abort(400)
    # if data.get("page").isnumeric():
    print(data.get("transcription"))
    if data.get("transcription") is None: 
        abort(400)
    page = db.session.execute(db.select(Page).filter_by(id = value)).scalars().first()
    if page is None or page.letter.owner_id != session["user_id"]:
        abort(404)
    
    print("RIGHT OWNER")
    page.transcription = data.get("transcription")
    print("PAGE TRANSCRIPTION IS NOW: ", page.transcription)
    try:
        search.reindex_letter(page.letter_id)
        db.session.commit()
        return jsonify(status = "saved", code= 200)
    except SQLAlchemyError:
        db.session.rollback()
        # Handle or log the error
        raise
        
@app.route("/draft", methods=["POST"])
@login_required
def draft():
    """Fill one empty page with a first-draft transcription from Claude. Never replaces existing text."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Invalid request"), 400
    try:
        page_id = int(data.get("page"))
    except (TypeError, ValueError):
        return jsonify(error="Invalid page"), 400

    page = db.session.get(Page, page_id)
    if page is None or page.letter.owner_id != session["user_id"]:
        return jsonify(error="Page not found"), 404
    if page.letter.status == "reviewed":
        return jsonify(error=drafting.REVIEWED_MESSAGE), 409
    if (page.transcription or "").strip():
        return jsonify(error=drafting.NOT_EMPTY_MESSAGE), 409
    if not drafting.is_configured():
        return jsonify(error=drafting.NOT_CONFIGURED_MESSAGE), 503

    try:
        draft_text = drafting.draft_page(os.path.join(app.config["UPLOAD_FOLDER"], page.file_path),
                                         drafting.model_name())
    except drafting.DraftError as e:
        return jsonify(error=e.message), e.status

    # Write only if the page is still empty: the user may have typed while Claude was working
    blank = or_(Page.transcription.is_(None), func.trim(Page.transcription, " \t\r\n") == "")
    result = db.session.execute(update(Page).where(Page.id == page.id, blank).values(transcription=draft_text))
    if result.rowcount == 0:
        db.session.rollback()
        return jsonify(error=drafting.CHANGED_MESSAGE), 409
    try:
        search.reindex_letter(page.letter_id)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise
    return jsonify(status="drafted", transcription=draft_text)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    # Forget any user_id
    session.clear()
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username")

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password")

        # Query database for username
        user = User.query.filter_by(username=request.form.get("username")).first()

        # Ensure username exists and password is correct
        if user is None or not check_password_hash(
            user.hash, request.form.get("password")
        ):
            return apology("invalid username and/or password")

        # Remember which user has logged in
        session["user_id"] = user.id
        session['current_date'] = datetime.now()
        # Redirect user to home pages
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    # check if username is already in the system
    if request.method == "POST":
        if not request.form.get("username"):
            return apology("must provide username")
        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password")
        elif not request.form.get("confirmation"):
            return apology("must confirm password")
        elif request.form.get("password") != request.form.get("confirmation"):
            return apology("passwords do not match")
        else:
            password = generate_password_hash(request.form.get("password"))
            username = request.form.get("username")
            if User.query.filter_by(username=username).first():
                return apology("already registered")
            db.session.add(User(username=username, hash=password))
            db.session.commit()
        return redirect("/")
    else:
        return render_template("register.html")


def back_target():
    """Where "Go back" leads: the page the visitor came from if it is on this site, else the index.

    Only a path and query are returned, never a full address, so it cannot send anyone to another site.
    """
    try:
        parts = urlsplit(request.referrer or "")
        same_site = parts.scheme in ("http", "https") and parts.netloc == request.host and parts.username is None
    except ValueError:  # a malformed address, such as an unclosed [ in the host
        return "/"
    if not same_site or not parts.path.startswith("/") or parts.path.startswith("//"):
        return "/"
    return parts.path + ("?" + parts.query if parts.query else "")


def apology(message, code=400):
    """Show the message as plain text with a way back."""
    return render_template("apology.html", message=message, back=back_target()), code


@app.route("/delete/<int:letter_id>", methods = ['POST'])
@login_required
def delete(letter_id): 
    """
    Delete one of the user's own letters with all its pages (and its search row).
    Someone else's letter looks the same as a missing one: 404.
    """
    letter = db.session.execute(db.select(Letter).filter_by(id=letter_id, owner_id = session["user_id"])).scalars().first()
    if letter is None:
        abort(404)
    for page in letter.pages: 
        db.session.delete(page)
    db.session.delete(letter)
    search.remove_letter(letter_id)
    db.session.commit()
    flash('Letter deleted')
    return redirect("/")