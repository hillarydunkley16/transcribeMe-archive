import os
from functools import wraps
from flask import Flask, flash, redirect, render_template, request, session, make_response, Response, abort, jsonify, url_for
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime, timedelta
from sqlalchemy.exc import SQLAlchemyError
from pypdf import PdfReader, PdfWriter
import hashlib
import io
import mimetypes
import re
from urllib.parse import urlsplit


from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from flask_wtf.csrf import CSRFError
from dotenv import load_dotenv
from config import cookie_settings, database_uri, is_production, secret_key
import storage
from extensions import csrf, db
from sqlalchemy import func, or_, text, update
from pathlib import Path
import uuid

# Configure application
app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, ".env"))
# Sessions live in a signed cookie, so no server holds any state (needed on Vercel). SECRET_KEY signs it.
app.config["SECRET_KEY"] = secret_key(os.environ.get("SECRET_KEY"))
app.config["SESSION_PERMANENT"] = False
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=1)
app.config.update(cookie_settings(is_production(os.environ)))
# Behind Vercel's proxy: trust one hop for the scheme and host, so pairing links are https://
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
# The database is Postgres. DATABASE_URL comes from the environment or .env (real environment wins).
app.config["SQLALCHEMY_DATABASE_URI"] = database_uri(os.environ.get("DATABASE_URL"))
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = storage.local_root()
# CSRF tokens are signed with SECRET_KEY (set above). A letter page can stay open for hours while someone
# types, so a token must not time out mid-session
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
from models import Letter, User, Page, Tag, RateHit, ShareLink, Note  # noqa: E402
import flags  # noqa: E402
import search  # noqa: E402
import drafting  # noqa: E402
import pairing  # noqa: E402
import ratelimit  # noqa: E402
import sharing  # noqa: E402
import notes  # noqa: E402

LINK_EXPIRED = "This link has expired. Generate a new code on your computer."


def phone_response(template, status=200, **context):
    """A phone page. The token is in the URL, so keep it out of Referer headers and caches."""
    context.setdefault("direct_upload", storage.direct_uploads_enabled())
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
    return render_template("upload.html", error_message="That file is too large. The limit is 25 MB.",
                           direct_upload=storage.direct_uploads_enabled()), 413

CSRF_MESSAGE = "Your session expired. Reload the page and try again."


@app.errorhandler(CSRFError)
def csrf_failed(error):
    """A form or fetch arrived without a valid token: JSON for fetch calls, the apology page for forms."""
    # The reason is short text such as "The referrer header is missing." It never contains the token.
    app.logger.warning("CSRF check failed on %s %s: %s", request.method, request.path, error.description)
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


# Shared pages: how many bad-link requests one visitor may make a minute before they get a 429
app.config["BAD_LINK_LIMIT"] = int(os.environ.get("BAD_LINK_LIMIT", "30"))
app.config["NOTE_MINUTE_LIMIT"] = int(os.environ.get("NOTE_MINUTE_LIMIT", "5"))    # notes per visitor per minute
app.config["NOTE_HOUR_LIMIT"] = int(os.environ.get("NOTE_HOUR_LIMIT", "20"))       # notes per link per hour

app.add_template_filter(search.highlight_markup, "highlight")
app.add_template_filter(flags.render, "flagged")
app.add_template_filter(sharing.format_timestamp, "stamp")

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

def shared_response(body, status=200):
    """Every page a relative sees. They are never indexed, never send a referrer, and are never cached, so
    turning a link off takes effect at once."""
    response = make_response(body, status)
    response.headers["X-Robots-Tag"] = "noindex, nofollow"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


def visitor_key():
    """Who is asking, for the rate limit. A hash, so the table never holds anyone's address as written."""
    address = request.remote_addr or "unknown"
    return hashlib.sha256(address.encode()).hexdigest()[:16]


ECHO_NAME_LIMIT = 200      # the bad-link page repeats what was typed; cut it so the page cannot bounce big text
ECHO_TEXT_LIMIT = 5000


def note_echo():
    """For a note post that reached a bad link: the name and note the person typed, to show back to them and never
    to store. None for any other request. It only reflects their own request, so it reveals nothing about a letter."""
    if request.method != "POST" or not request.path.endswith("/notes"):
        return None
    name = (request.form.get("name") or "").strip()[:ECHO_NAME_LIMIT]
    body = (request.form.get("text") or "")[:ECHO_TEXT_LIMIT]
    return {"name": name, "text": body} if (name or body) else None


def bad_link_response():
    """The one answer for every bad token (unknown, turned off, replaced, malformed): same page, same 404, same
    headers. A visitor who keeps asking gets a 429 instead. A note post adds a block with what they typed."""
    echo = note_echo()
    if not ratelimit.allow("bad-link", visitor_key(), app.config["BAD_LINK_LIMIT"], 60):
        response = shared_response(render_template("bad_link_limited.html", echo=echo), 429)
        response.headers["Retry-After"] = "60"
        return response
    return shared_response(render_template("bad_link.html", echo=echo), 404)


@app.errorhandler(404)
def not_found(error):
    """Anything missing under /s/ (a token with a slash in it, a page that is not there) is a bad link, so it
    looks exactly like every other bad link. Elsewhere Flask's usual 404 page is kept."""
    if request.path.startswith("/s/"):
        return bad_link_response()
    return error


@app.errorhandler(405)
def method_not_allowed(error):
    """A wrong method on a /s/ address is a bad link too, so no /s/ address answers differently from the rest."""
    if request.path.startswith("/s/"):
        return bad_link_response()
    return error


SCAN_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".pdf": "application/pdf"}


def render_shared(token, letter, status=200, **extra):
    """The shared page. Used for a plain visit and for a note post that has to show a message."""
    pages = letter.pages
    return shared_response(render_template(
        "shared_letter.html", token=token, letter=letter, pages=pages, heading=sharing.heading_for(letter),
        status_line=sharing.status_for(letter), notes=notes.list_notes(letter),
        has_flags=any(flags.count(page.transcription) for page in pages), **extra), status)


@app.route("/s/<token>")
def shared_letter(token):
    letter = sharing.find_letter_by_token(token)
    if letter is None:
        return bad_link_response()
    return render_shared(token, letter, added=request.args.get("added") == "1")


NOTE_BUSY_MINUTE = "You've added several notes in a short time. Wait a minute, then try again. What you typed is still here."
NOTE_BUSY_HOUR = "This letter has had a lot of notes in the last hour. Try again a little later. What you typed is still here."
NOTE_FULL = f"This letter already has {notes.MAX_NOTES} notes, the most it can hold. No more can be added."


@app.route("/s/<token>/notes", methods=["POST"])
@csrf.exempt  # a relative has no session, so there is nothing for another site to ride on; the signed link is the credential
def shared_note(token):
    """A relative adds a note. No account, no cookie. A bad token gets the bad-link page like every other request."""
    letter = sharing.find_letter_by_token(token)
    if letter is None:
        return bad_link_response()
    form = {"note_name": request.form.get("name", ""), "note_text": request.form.get("text", "")}
    link_key = f"{letter.id}-{letter.share.generation}"
    for bucket, key, limit, window, message in (
            ("note-visitor", visitor_key(), app.config["NOTE_MINUTE_LIMIT"], 60, NOTE_BUSY_MINUTE),
            ("note-link", link_key, app.config["NOTE_HOUR_LIMIT"], 3600, NOTE_BUSY_HOUR)):
        if not ratelimit.allow(bucket, key, limit, window):
            response = render_shared(token, letter, status=429, note_failed=message, **form)
            response.headers["Retry-After"] = str(window)
            return response
    if notes.is_full(letter):
        return render_shared(token, letter, status=400, note_failed=NOTE_FULL, **form)
    name, body, errors = notes.validate(request.form.get("name"), request.form.get("text"))
    if errors:
        return render_shared(token, letter, status=400, note_errors=errors, **form)
    try:
        notes.add_note(letter, name, body)
    except SQLAlchemyError as error:
        db.session.rollback()
        # The class name only: a database error repeats the values it was saving, which are the note and the name
        app.logger.error("Could not save a note (%s)", type(error).__name__)
        return render_shared(token, letter, status=500, note_failed=NOTE_NOT_SAVED, **form)
    # Back to the notes with a marker in the address, not a flash message: a flash would set a cookie on a relative
    response = redirect(url_for("shared_letter", token=token, added=1) + "#notes", code=303)
    for header, value in shared_response("").headers.items():
        if header in ("X-Robots-Tag", "Referrer-Policy", "Cache-Control"):
            response.headers[header] = value
    return response


@app.route("/s/<token>/page/<int:page_id>")
def shared_scan(token, page_id):
    """One page's scan, for a relative. The page must belong to the letter this token opens, and the bytes come
    from storage by the key in the database, never from anything in the URL."""
    letter = sharing.find_letter_by_token(token)
    page = db.session.get(Page, page_id) if letter is not None else None
    if page is None or page.letter_id != letter.id:
        return bad_link_response()
    content_type = SCAN_TYPES.get(os.path.splitext(page.file_path)[1].lower())
    if content_type is None:
        return bad_link_response()
    try:
        data = storage.read_scan(page.file_path)
    except storage.ScanNotFound:
        return bad_link_response()
    response = shared_response(data)
    response.headers["Content-Type"] = content_type
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def owned_letter_or_404(letter_id):
    """The signed-in user's letter. Someone else's letter looks the same as a missing one."""
    letter = db.session.execute(db.select(Letter).filter_by(id=letter_id, owner_id=session["user_id"])).scalars().first()
    if letter is None:
        abort(404)
    return letter


@app.route("/share/<int:letter_id>")
@login_required
def share_controls(letter_id):
    """The owner's page for one letter's link. What it shows always comes from the database."""
    letter = owned_letter_or_404(letter_id)
    token = sharing.link_for(letter)
    return render_template(
        "share.html", letter=letter, has_pages=bool(letter.pages), status_line=sharing.status_for(letter),
        link=letter.share, url=url_for("shared_letter", token=token, _external=True) if token else None)


@app.route("/share/<int:letter_id>/create", methods=["POST"])
@login_required
def share_create(letter_id):
    letter = owned_letter_or_404(letter_id)
    if not letter.pages:
        flash("Add at least one page before sharing.", "error")
    else:
        try:
            sharing.create_link(letter)
            flash("Link created.")
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.error("Could not create a share link", exc_info=True)
            flash("Not created. Couldn't create the link, so nothing is shared. Try again.", "error")
    return redirect(url_for("share_controls", letter_id=letter_id))


@app.route("/share/<int:letter_id>/off", methods=["POST"])
@login_required
def share_off(letter_id):
    letter = owned_letter_or_404(letter_id)
    try:
        sharing.turn_off(letter)
        flash("Link turned off.")
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.error("Could not turn off a share link", exc_info=True)
        flash("Not turned off. Couldn't turn off the link, so it still works. Try again.", "error")
    return redirect(url_for("share_controls", letter_id=letter_id))


@app.route("/healthz")
def healthz():
    """Is the app up and the database reachable? Public, and shows nothing but the answer."""
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        app.logger.error("Health check failed", exc_info=True)
        return jsonify(status="unavailable"), 503
    return jsonify(status="ok")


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
        string_agg(pages.transcription, ' ' ORDER BY pages.page_number) AS transcribed_pages
    FROM letters
    LEFT JOIN pages ON letters.id = pages.letter_id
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

    # Which of this user's letters have a live share link
    shared_ids = set(db.session.execute(
        text("""
            SELECT share_links.letter_id
            FROM share_links
            JOIN letters ON letters.id = share_links.letter_id
            WHERE letters.owner_id = :user_id AND share_links.active
        """),
        {"user_id": session["user_id"]},
    ).scalars())

    letters = [{**row, "tags": tags_by_letter.get(row["id"], []), "snippet": None, "shared": row["id"] in shared_ids}
               for row in rows]
    query = request.args.get("q", "").strip()
    has_letters = bool(letters)
    matches = search.search_letters(session["user_id"], query)
    if matches is not None:
        # Keep only matching letters, best match first, each with its highlighted snippet
        by_id = {letter["id"]: letter for letter in letters}
        letters = [{**by_id[letter_id], "snippet": snippet} for letter_id, snippet in matches if letter_id in by_id]
    return render_template("index.html", letters = letters, query = query, searched = matches is not None, has_letters = has_letters)
def render_details(letter, status=200, **extra):
    """The details page. Used for a plain visit and for a note post or remove that has to show a message."""
    query = request.args.get("q", "").strip()
    # With a search, each page gets a read-only preview of its transcription with the matches highlighted
    previews = {page.id: search.highlight_terms(page.transcription, query) for page in letter.pages} if query else {}
    uncertain_count = sum(flags.count(page.transcription) for page in letter.pages)
    return render_template("details.html", letter = letter, pages = letter.pages, query = query, previews = previews,
                           uncertain_count = uncertain_count,
                           drafting_enabled = drafting.is_configured(), reviewed_message = drafting.REVIEWED_MESSAGE,
                           just_uploaded = request.args.get("uploaded") == "1",
                           notes = notes.list_notes(letter), username = session_username(), **extra), status


def session_username():
    user = db.session.get(User, session["user_id"])
    return user.username if user else ""


@app.route("/details")
@login_required
def details():
    letter_id = request.args.get('id', type=int)
    if letter_id is None:
        abort(404)
    # Only the owner can open a letter; pages come from that letter, so they are owner-checked too
    return render_details(owned_letter_or_404(letter_id))


NOTE_NOT_SAVED = "Not saved. Your note didn't go through. What you typed is still here. Try again in a moment."
NOTE_NOT_REMOVED = "Not removed. Couldn't remove this note. It's still there. Try again."


@app.route("/details/<int:letter_id>/notes", methods=["POST"])
@login_required
def owner_note(letter_id):
    """The owner adds a note under their username. There is no name field: the name is never taken from the form."""
    letter = owned_letter_or_404(letter_id)
    name, body, errors = notes.validate(session_username()[:notes.NAME_LIMIT], request.form.get("text"))
    errors.pop("name", None)
    if errors:
        return render_details(letter, status=400, note_text=request.form.get("text", ""), note_errors=errors)
    try:
        notes.add_note(letter, name, body)
    except SQLAlchemyError as error:
        db.session.rollback()
        # The class name only: a database error repeats the values it was saving, which are the note and the name
        app.logger.error("Could not save a note (%s)", type(error).__name__)
        return render_details(letter, status=500, note_text=request.form.get("text", ""), note_failed=NOTE_NOT_SAVED)
    flash("Note added.", "note")
    return redirect(url_for("details", id=letter_id) + "#notes", code=303)


@app.route("/notes/<int:note_id>/delete", methods=["POST"])
@login_required
def remove_note(note_id):
    """The owner removes any note on their own letter. Other owners' notes look like missing ones."""
    note = db.session.execute(
        db.select(Note).join(Letter, Note.letter_id == Letter.id).where(Note.id == note_id, Letter.owner_id == session["user_id"])
    ).scalars().first()
    if note is None:
        abort(404)
    letter = note.letter
    try:
        notes.remove_note(note)
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.error("Could not remove a note", exc_info=True)
        return render_details(db.session.get(Letter, letter.id), status=500, remove_failed_id=note_id, remove_failed_message=NOTE_NOT_REMOVED)
    flash("Note removed.", "note")
    return redirect(url_for("details", id=letter.id) + "#notes", code=303)


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "GET":
        return render_template("upload.html", direct_upload=storage.direct_uploads_enabled())
    if request.method == "POST":
        try:
            letter_object, _ = create_letter_from_uploads(
                session["user_id"], request.files.getlist("file"),
                request.form.get("sender"), request.form.get("recipient"), request.form.get("date"))
        except UploadRejected as rejected:
            return render_template("upload.html", error_message=rejected.message, form=request.form,
                                   direct_upload=storage.direct_uploads_enabled()), rejected.status
        # Redirect so a refresh can't upload the letter again, and so the letter opens in the real editor
        return redirect(url_for("details", id=letter_object.id, uploaded=1))

MAX_UPLOAD_BYTES = 25 * 1024 * 1024
DIRECT_UPLOAD_KEY = re.compile(r"tmp/u(\d+)/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/([A-Za-z0-9._-]+\.(?:pdf|png|jpe?g))", re.IGNORECASE)


class BlobUpload:
    """A file that was uploaded to temporary storage, shaped like the uploads Flask receives from a form."""
    def __init__(self, filename, data):
        self.filename = filename
        self.data = data

    def read(self):
        return self.data


def load_temporary_uploads(keys):
    """Read the files a browser put in temporary storage. keys are already checked. Raises UploadRejected."""
    uploads, total = [], 0
    for key in keys:
        try:
            data = storage.read_upload(key)
        except storage.ScanNotFound:
            raise UploadRejected("Those files could not be found. Please upload them again.")
        except storage.StorageError:
            app.logger.error("Could not read the temporary uploads", exc_info=True)
            raise UploadRejected("Your files could not be saved right now. Please try again in a moment.", 503)
        total += len(data)
        if total > MAX_UPLOAD_BYTES:
            raise UploadRejected("That is too large. The limit is 25 MB in total.", 413)
        uploads.append(BlobUpload(key.rsplit("/", 1)[1], data))
    return uploads


def delete_temporary_uploads(keys):
    """Always called afterwards, whether or not the letter was accepted."""
    for key in keys:
        try:
            storage.delete_upload(key)
        except Exception:
            app.logger.warning("Could not delete temporary upload %s", key, exc_info=True)


def pathnames_from(body):
    """The list of pathnames in a JSON body, or None if the body is not shaped right."""
    keys = body.get("pathnames") if isinstance(body, dict) else None
    return keys if isinstance(keys, list) and all(isinstance(key, str) for key in keys) else None


@app.route("/upload/direct", methods=["POST"])
@login_required
def upload_direct():
    """The browser has uploaded the files to temporary Blob storage; file them as one letter.
    The files are always deleted from temporary storage afterwards, whether or not the letter was accepted."""
    body = request.get_json(silent=True)
    keys = pathnames_from(body)
    if keys is None:
        return jsonify(error="Invalid request"), 400
    if not keys:
        return jsonify(error="Please choose a file."), 400

    # Only this user's own temporary folder, and one batch at a time
    matches = [DIRECT_UPLOAD_KEY.fullmatch(key) for key in keys]
    if (not all(matches) or any(int(m.group(1)) != session["user_id"] for m in matches)
            or len({m.group(2).lower() for m in matches}) != 1):
        return jsonify(error="Those files could not be found. Please upload them again."), 400

    try:
        letter_object, _ = create_letter_from_uploads(
            session["user_id"], load_temporary_uploads(keys), body.get("sender"), body.get("recipient"), body.get("date"))
        return jsonify(redirect=url_for("details", id=letter_object.id, uploaded=1))
    except UploadRejected as rejected:
        return jsonify(error=rejected.message), rejected.status
    finally:
        delete_temporary_uploads(keys)


PHONE_UPLOAD_KEY = re.compile(r"tmp/m/([0-9a-f]{16})/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/([A-Za-z0-9._-]+\.(?:png|jpe?g))", re.IGNORECASE)


@app.route("/m/<token>/direct", methods=["POST"])
@csrf.exempt  # the phone has no session to hold a token; the one-time URL is the credential
def phone_upload_direct(token):
    """The phone has uploaded its photos to temporary Blob storage. The pairing token is its credential."""
    body = request.get_json(silent=True)
    keys = pathnames_from(body)
    if keys is None or not keys:
        return phone_json(dict(error="Invalid request" if keys is None else "Please choose a file."), 400)
    # Only the folder made from this pairing's own token, images only, one batch. Checked before the link is spent.
    folder = pairing.hash_token(token)[:16]
    matches = [PHONE_UPLOAD_KEY.fullmatch(key) for key in keys]
    if (not all(matches) or any(m.group(1) != folder for m in matches)
            or len({m.group(2).lower() for m in matches}) != 1):
        return phone_json(dict(error="Those photos could not be found. Please send them again."), 400)

    claimed = pairing.claim_pairing(token)
    if claimed is None:
        delete_temporary_uploads(keys)  # they sit in this link's own folder; nothing will ever use them
        return phone_json(dict(error=LINK_EXPIRED), 404)
    pairing_id, user_id = claimed
    try:
        create_letter_from_uploads(
            user_id, load_temporary_uploads(keys), "", "", "", images_only=True,
            before_commit=lambda letter: pairing.finish_pairing(pairing_id, letter.id))
    except UploadRejected as rejected:
        pairing.release_pairing(pairing_id)
        return phone_json(dict(error=rejected.message), rejected.status)
    finally:
        delete_temporary_uploads(keys)
    return phone_json(dict(ok=True))


def phone_json(payload, status=200):
    response = jsonify(payload)
    response.status_code = status
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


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
            data = storage.read_scan(page.file_path)
            return Response(data, mimetype=mimetypes.guess_type(page.file_path)[0] or "application/octet-stream")
        else: 
            abort(404)
       
    except storage.ScanNotFound:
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
    saved_keys = []  # every scan written so far, so a failed upload can remove them
    try:
        letter_object = Letter(owner_id=owner_id, letter_date=date, sender=sender, recipient=recipient, filename=first_name)
        db.session.add(letter_object)
        db.session.flush()
        if is_pdf:
            pages = split_pdf_to_individual_files(files[0][2].read(), id_string, letter_object.id, saved_keys)
        else:
            pages = save_images_as_pages(files, id_string, letter_object.id, saved_keys)
        search.reindex_letter(letter_object.id)
        if before_commit:
            before_commit(letter_object)
        db.session.commit()
    except Exception as error:
        # Not a readable file (or something else failed): undo the Letter/Page rows and remove the folder
        db.session.rollback()
        for key in saved_keys:
            storage.delete_scan(key)
        if isinstance(error, storage.StorageError):
            app.logger.error("Upload failed: the scans could not be saved", exc_info=True)
            raise UploadRejected("Your file could not be saved right now. Please try again in a moment.", 503) from error
        failed_name = error.filename if isinstance(error, UnreadableFile) else first_name
        # The user only sees the generic message below, so keep the real reason (never the file's contents) in the log
        app.logger.error("Upload rejected: %s could not be read", failed_name, exc_info=True)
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


def save_images_as_pages(images, folder, id, saved_keys):
    """Save PNG/JPG uploads, already in page order, as page_1, page_2, ... of one letter.
    images is a list of (sanitized name, extension, file). Raises UnreadableFile for a file that isn't really that type.
    Every key written is added to saved_keys."""
    page_objects = []
    for number, (name, extension, file) in enumerate(images, start=1):
        data = file.read()
        if not data.startswith(IMAGE_SIGNATURES[extension]):
            raise UnreadableFile(name)
        # Keep the extension in the key so the file is served with the right content type
        key = f"{folder}/page_{number}{extension}"
        storage.save_scan(key, data)
        saved_keys.append(key)
        page_object = Page(letter_id = id, page_number = number, file_path = key, transcription = "")
        db.session.add(page_object)
        page_objects.append(page_object)
    return page_objects

def split_pdf_to_individual_files(pdf_bytes, folder, id, saved_keys):
    """Split a PDF (its bytes) into one single-page PDF per page, saved as page_1.pdf, page_2.pdf, ... Done in memory."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    page_objects = []
    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        out = io.BytesIO()
        writer.write(out)
        key = f"{folder}/page_{i + 1}.pdf"
        storage.save_scan(key, out.getvalue())
        saved_keys.append(key)
        page_object = Page(letter_id = id, page_number= i+1, file_path = key, transcription = "")
        db.session.add(page_object)
        page_objects.append(page_object)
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
@app.route("/autosave-status", methods = ["POST"])
@login_required
def autosave_status():
    """Save a letter's status (draft or reviewed) as soon as it is changed on the details page.
    400: no JSON body, a missing or invalid letter id, or a status that is not allowed.
    404: no such letter, or it belongs to someone else."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400)
    try:
        letter_id = int(data.get("letter"))
    except (TypeError, ValueError):
        abort(400)
    status = data.get("status")
    if status not in ("draft", "reviewed"):
        abort(400)

    letter = db.session.execute(db.select(Letter).filter_by(id=letter_id, owner_id=session["user_id"])).scalars().first()
    if letter is None:
        abort(404)

    letter.status = status
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise
    return jsonify(status=status)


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
        draft_text = drafting.draft_page(page.file_path, drafting.model_name())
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
    Delete one of the user's own letters with all its pages (its search data is part of the letter row).
    Someone else's letter looks the same as a missing one: 404.
    """
    letter = db.session.execute(db.select(Letter).filter_by(id=letter_id, owner_id = session["user_id"])).scalars().first()
    if letter is None:
        abort(404)
    for page in letter.pages: 
        db.session.delete(page)
    db.session.delete(letter)
    db.session.commit()
    flash('Letter deleted')
    return redirect("/")