"""One-time seed: file the page images in eval/pages as one letter for a demo user, with no transcriptions.

    python scripts/import_eval_pages.py --username demo --dry-run     # show the plan, change nothing
    python scripts/import_eval_pages.py --username demo               # asks for the password

It uses DATABASE_URL and STORAGE_BACKEND like the app does, so point those at the database you mean.
The password is asked for at run time (or taken from IMPORT_PASSWORD) and is never stored.
Safe to run twice: a second run finds the letter and adds nothing. It never reads eval/truth.
"""
import argparse
import getpass
import io
import os
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from werkzeug.datastructures import FileStorage  # noqa: E402
from werkzeug.security import generate_password_hash  # noqa: E402

DEFAULT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "eval", "pages")
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")


class NothingToImport(Exception):
    """The folder has no page images."""


@dataclass
class Report:
    files: list = field(default_factory=list)
    user_exists: bool = False
    letter_exists: bool = False
    created_letter: bool = False


def image_names(folder):
    names = [n for n in os.listdir(folder) if n.lower().endswith(IMAGE_EXTENSIONS)]
    if not names:
        raise NothingToImport(f"No .jpg or .png images in {folder}")
    import app
    return sorted(names, key=app.natural_sort_key)


def import_pages(username, password, folder, dry_run=False):
    """Create the user if missing, then the letter if it is not there yet. Call inside app.app_context()."""
    import app
    from models import Letter, User

    names = image_names(folder)
    report = Report(files=names)
    user = User.query.filter_by(username=username).first()
    report.user_exists = user is not None
    # A letter is "already imported" when this user has one named after the first page
    report.letter_exists = bool(user) and Letter.query.filter_by(owner_id=user.id, filename=names[0]).first() is not None
    if dry_run or report.letter_exists:
        return report

    if user is None:
        user = User(username=username, hash=generate_password_hash(password))
        app.db.session.add(user)
        app.db.session.commit()
    uploads = []
    for name in names:
        with open(os.path.join(folder, name), "rb") as handle:
            uploads.append(FileStorage(stream=io.BytesIO(handle.read()), filename=name))
    app.create_letter_from_uploads(user.id, uploads, sender="", recipient="", date="", images_only=True)
    report.created_letter = True
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--username", required=True, help="the demo user's username")
    parser.add_argument("--folder", default=DEFAULT_FOLDER)
    parser.add_argument("--dry-run", action="store_true", help="show what would happen and change nothing")
    args = parser.parse_args()

    password = ""
    if not args.dry_run:
        password = os.environ.get("IMPORT_PASSWORD") or getpass.getpass("Password for the demo user: ")
        if not password:
            sys.exit("A password is required.")

    from app import app
    with app.app_context():
        from sqlalchemy.engine.url import make_url
        database = make_url(app.config["SQLALCHEMY_DATABASE_URI"])
        print(f"Database: host {database.host}, name {database.database}")
        print(f"Storage:  {os.environ.get('STORAGE_BACKEND', 'local')}")
        try:
            report = import_pages(args.username, password, args.folder, dry_run=args.dry_run)
        except NothingToImport as error:
            sys.exit(str(error))
    print(f"Images ({len(report.files)}): {', '.join(report.files)}")
    print(f"User '{args.username}': {'exists' if report.user_exists else 'would be created' if args.dry_run else 'created'}")
    if report.letter_exists:
        print("Letter already imported. Nothing to do.")
    elif args.dry_run:
        print("Dry run: would create one letter with these pages and empty transcriptions. Nothing was changed.")
    else:
        print("Created one letter with empty transcriptions.")


if __name__ == "__main__":
    main()
