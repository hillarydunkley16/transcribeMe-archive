import io
import os
import shutil
import sys

import pytest
from dotenv import load_dotenv
from pypdf import PdfWriter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# TEST_DATABASE_URL (and the real DATABASE_URL, which it is checked against) can live in .env.
# Variables already in the environment win.
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
REAL_UPLOADS = os.path.join(PROJECT_ROOT, "uploads")


def _real_uploads_snapshot():
    """The list of real upload folders (read-only)."""
    return sorted(os.listdir(REAL_UPLOADS)) if os.path.isdir(REAL_UPLOADS) else []


def _test_database_url():
    """TEST_DATABASE_URL, checked so the tests can never wipe a real database.
    The tests drop and recreate every table, so this must be a throwaway database."""
    url = os.environ.get("TEST_DATABASE_URL", "").strip()
    if not url:
        pytest.exit("TEST_DATABASE_URL is not set. Point it at a throwaway Postgres database whose name "
                    "contains 'test', for example postgresql://user@localhost:5432/letter_archive_test.",
                    returncode=2)
    if url == os.environ.get("DATABASE_URL", "").strip():
        pytest.exit("TEST_DATABASE_URL is the same as DATABASE_URL. The tests wipe their database, "
                    "so use a separate one.", returncode=2)
    database_name = url.split("?")[0].rsplit("/", 1)[-1]
    if "test" not in database_name.lower():
        pytest.exit(f"The test database is called '{database_name}'. Its name must contain 'test', "
                    "because the tests wipe it.", returncode=2)
    return url


def _empty_the_test_database(url):
    """Start every test session from nothing, so tables left by an older version of the schema can't linger.
    (schema.init_db never rewrites a table that already exists, and there are no migrations.)
    Only ever called with the URL that _test_database_url has checked."""
    from sqlalchemy import create_engine, text
    from config import database_uri
    sys.path.insert(0, PROJECT_ROOT)
    engine = create_engine(database_uri(url))
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    engine.dispose()


@pytest.fixture(scope="session")
def app_module(tmp_path_factory):
    """Import app.py once, pointed at the test database and temporary upload and session folders."""
    before = _real_uploads_snapshot()

    base = tmp_path_factory.mktemp("letter_archive")
    # Set before the import so a DATABASE_URL in .env cannot win
    os.environ["DATABASE_URL"] = _test_database_url()
    _empty_the_test_database(os.environ["DATABASE_URL"])
    os.environ["LETTER_ARCHIVE_UPLOADS"] = str(base / "uploads")
    os.environ["SECRET_KEY"] = "test-secret-key-not-for-real-use"
    os.makedirs(base / "uploads")
    sys.path.insert(0, PROJECT_ROOT)
    import app as module

    # Refuse to run if anything still points at real data
    assert module.app.config["UPLOAD_FOLDER"].startswith(str(base))
    assert module.app.config["SQLALCHEMY_DATABASE_URI"] == module.database_uri(os.environ["TEST_DATABASE_URL"])

    yield module

    assert _real_uploads_snapshot() == before, "the test run changed the real uploads folder"


@pytest.fixture
def app(app_module):
    """A fresh, empty database and upload folder for every test."""
    import schema
    flask_app = app_module.app
    flask_app.config["TESTING"] = True
    flask_app.config["WTF_CSRF_ENABLED"] = False  # most tests post without a token; csrf_client turns it on
    with flask_app.app_context():
        app_module.db.drop_all()
        schema.init_db()
    upload_folder = flask_app.config["UPLOAD_FOLDER"]
    shutil.rmtree(upload_folder, ignore_errors=True)
    os.makedirs(upload_folder)
    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def csrf_client(app):
    """A client with CSRF checking on, as in production."""
    app.config["WTF_CSRF_ENABLED"] = True
    yield app.test_client()
    app.config["WTF_CSRF_ENABLED"] = False


@pytest.fixture
def models(app_module):
    return app_module


def login(client, username="alice", password="pw"):
    """Register (if needed) and log in as username."""
    client.post("/register", data={"username": username, "password": password, "confirmation": password})
    client.post("/login", data={"username": username, "password": password})


def pdf_bytes(pages=2):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=100, height=100)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


# Only the signature is checked by the app, so a signature plus filler is enough
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
JPG_BYTES = b"\xff\xd8\xff\xe0" + b"\x00" * 32
