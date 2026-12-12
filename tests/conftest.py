import io
import os
import shutil
import sqlite3
import sys

import pytest
from pypdf import PdfWriter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REAL_DB = os.path.join(PROJECT_ROOT, "transcribe.db")
REAL_UPLOADS = os.path.join(PROJECT_ROOT, "uploads")


def _real_data_snapshot():
    """Letter count in the real database and the list of real upload folders (read-only)."""
    letters = None
    if os.path.exists(REAL_DB):
        with sqlite3.connect(f"file:{REAL_DB}?mode=ro", uri=True) as conn:
            letters = conn.execute("SELECT COUNT(*) FROM letters").fetchone()[0]
    uploads = sorted(os.listdir(REAL_UPLOADS)) if os.path.isdir(REAL_UPLOADS) else []
    return letters, uploads


@pytest.fixture(scope="session")
def app_module(tmp_path_factory):
    """Import app.py once, pointed at temporary database, upload and session folders."""
    before = _real_data_snapshot()

    base = tmp_path_factory.mktemp("letter_archive")
    os.environ["LETTER_ARCHIVE_DB"] = str(base / "test.db")
    os.environ["LETTER_ARCHIVE_UPLOADS"] = str(base / "uploads")
    os.environ["LETTER_ARCHIVE_SESSION_DIR"] = str(base / "sessions")
    os.makedirs(base / "uploads")
    sys.path.insert(0, PROJECT_ROOT)
    import app as module

    # Refuse to run if anything still points at real data
    assert module.app.config["UPLOAD_FOLDER"].startswith(str(base))
    assert str(base) in module.app.config["SQLALCHEMY_DATABASE_URI"]

    yield module

    assert _real_data_snapshot() == before, "the test run changed the real database or uploads folder"


@pytest.fixture
def app(app_module):
    """A fresh, empty database and upload folder for every test."""
    flask_app = app_module.app
    flask_app.config["TESTING"] = True
    flask_app.config["WTF_CSRF_ENABLED"] = False  # most tests post without a token; csrf_client turns it on
    with flask_app.app_context():
        app_module.db.drop_all()
        app_module.db.session.execute(app_module.text("DROP TABLE IF EXISTS letters_fts"))
        app_module.db.create_all()
        app_module.search.init_search_index()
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
