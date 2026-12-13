"""POST /upload/direct: the browser has already put the files in temporary Blob storage; Flask validates and files them."""
import pytest

import storage
from conftest import JPG_BYTES, PNG_BYTES, login, pdf_bytes
from test_upload import letters_and_pages, upload_folders

BATCH = "3f2b8c1e-5d4a-4b7e-9c0d-1a2b3c4d5e6f"


class FakeTemp:
    """In-memory stand-in for the temporary upload area."""

    def __init__(self):
        self.files = {}
        self.reads = []
        self.deleted = []

    def put(self, name, data, user_id=None, batch=BATCH):
        key = f"tmp/u{user_id}/{batch}/{name}"
        self.files[key] = data
        return key

    def read(self, key):
        self.reads.append(key)
        if key not in self.files:
            raise storage.ScanNotFound(key)
        return self.files[key]

    def delete(self, key):
        self.deleted.append(key)
        self.files.pop(key, None)


@pytest.fixture
def temp(monkeypatch):
    fake = FakeTemp()
    monkeypatch.setattr(storage, "read_upload", fake.read)
    monkeypatch.setattr(storage, "delete_upload", fake.delete)
    return fake


@pytest.fixture
def me(client, models):
    login(client)
    with models.app.app_context():
        return models.User.query.filter_by(username="alice").one().id


def finish(client, keys, **extra):
    body = {"pathnames": keys, "sender": "Ada", "recipient": "Bo", "date": "1901-02-03", **extra}
    return client.post("/upload/direct", json=body)


def test_it_needs_a_login(client, temp):
    assert finish(client, []).status_code == 302


def test_a_pdf_becomes_a_letter_with_one_page_each_and_the_temp_file_is_deleted(client, app, models, temp, me):
    key = temp.put("letter.pdf", pdf_bytes(2), me)
    response = finish(client, [key])
    assert response.status_code == 200
    letters, pages = letters_and_pages(app, models)
    assert [name for _, name in letters] == ["letter.pdf"]
    assert [n for n, _ in pages] == [1, 2]
    assert response.get_json()["redirect"] == f"/details?id={letters[0][0]}&uploaded=1"
    assert temp.files == {} and temp.deleted == [key]


def test_images_are_ordered_naturally_and_saved_with_their_own_data(client, app, models, temp, me):
    keys = [temp.put("scan_10.jpg", JPG_BYTES + b"ten", me), temp.put("scan_2.png", PNG_BYTES + b"two", me)]
    assert finish(client, keys).status_code == 200
    _, pages = letters_and_pages(app, models)
    assert [path.split("/")[1] for _, path in pages] == ["page_1.png", "page_2.jpg"]
    assert storage.read_scan(pages[0][1]) == PNG_BYTES + b"two"
    assert storage.read_scan(pages[1][1]) == JPG_BYTES + b"ten"
    assert sorted(temp.deleted) == sorted(keys)


def test_sender_recipient_and_date_are_kept(client, models, temp, me):
    finish(client, [temp.put("a.png", PNG_BYTES, me)])
    with models.app.app_context():
        letter = models.Letter.query.one()
        assert (letter.sender, letter.recipient, letter.letter_date) == ("Ada", "Bo", "1901-02-03")


@pytest.mark.parametrize("make_key", [
    lambda me: f"tmp/u{me + 1}/{BATCH}/a.png",            # someone else's folder
    lambda me: f"tmp/u{me}/{BATCH}/../x.png",             # path tricks
    lambda me: f"scans/{BATCH}/page_1.png",               # an existing scan, not a temporary upload
    lambda me: f"tmp/u{me}/{BATCH}/a.exe",                # wrong type
    lambda me: f"tmp/u{me}/not-a-batch/a.png",
])
def test_pathnames_outside_my_temporary_folder_are_refused_before_anything_is_read(client, app, models, temp, me, make_key):
    key = make_key(me)
    temp.files[key] = PNG_BYTES
    response = finish(client, [key])
    assert response.status_code == 400
    assert temp.reads == []
    assert letters_and_pages(app, models) == ([], [])


def test_files_from_two_batches_are_refused(client, temp, me):
    a = temp.put("a.png", PNG_BYTES, me)
    b = temp.put("b.png", PNG_BYTES, me, batch="aaaaaaaa-5d4a-4b7e-9c0d-1a2b3c4d5e6f")
    assert finish(client, [a, b]).status_code == 400


def test_no_files_is_refused(client, temp, me):
    response = finish(client, [])
    assert response.status_code == 400 and "choose a file" in response.get_json()["error"]


def test_a_file_that_was_never_uploaded_is_refused(client, app, models, temp, me):
    response = finish(client, [f"tmp/u{me}/{BATCH}/ghost.png"])
    assert response.status_code == 400
    assert letters_and_pages(app, models) == ([], [])


def test_a_renamed_file_is_rejected_and_nothing_is_left_behind(client, app, models, temp, me):
    key = temp.put("fake.png", b"this is not a png", me)
    response = finish(client, [key])
    assert response.status_code == 400
    assert "fake.png could not be read" in response.get_json()["error"]
    assert letters_and_pages(app, models) == ([], [])
    assert temp.files == {}
    assert upload_folders(app) == []


def test_a_pdf_mixed_with_an_image_is_rejected_and_cleaned_up(client, app, models, temp, me):
    keys = [temp.put("a.pdf", pdf_bytes(1), me), temp.put("b.png", PNG_BYTES, me)]
    response = finish(client, keys)
    assert response.status_code == 400
    assert temp.files == {}
    assert letters_and_pages(app, models) == ([], [])


def test_files_over_25_mb_in_total_are_rejected_and_cleaned_up(client, app, models, temp, me):
    big = PNG_BYTES + b"\x00" * (13 * 1024 * 1024)
    keys = [temp.put("a.png", big, me), temp.put("b.png", big, me)]
    response = finish(client, keys)
    assert response.status_code == 413
    assert temp.files == {}
    assert letters_and_pages(app, models) == ([], [])


def test_a_storage_failure_is_a_503_and_still_cleans_up_the_temp_files(client, app, models, temp, me, monkeypatch):
    def broken(key, data):
        raise storage.StorageError("blob is down")
    monkeypatch.setattr(storage, "save_scan", broken)
    key = temp.put("a.png", PNG_BYTES, me)
    response = finish(client, [key])
    assert response.status_code == 503
    assert temp.files == {}
    assert letters_and_pages(app, models) == ([], [])


def test_garbage_bodies_are_a_400_not_a_crash(client, temp, me):
    assert client.post("/upload/direct", data="nope", content_type="application/json").status_code == 400
    assert client.post("/upload/direct", json={"pathnames": "a.png"}).status_code == 400
    assert client.post("/upload/direct", json=[1]).status_code == 400


def test_a_failure_reading_the_temp_files_is_a_503_and_cleans_up(client, app, models, temp, me, monkeypatch):
    key = temp.put("a.png", PNG_BYTES, me)

    def broken(k):
        raise storage.StorageError("blob is down")
    monkeypatch.setattr(storage, "read_upload", broken)
    response = finish(client, [key])
    assert response.status_code == 503
    assert temp.deleted == [key]
    assert letters_and_pages(app, models) == ([], [])


def test_the_upload_page_is_a_plain_form_on_the_local_backend(client, me, monkeypatch):
    monkeypatch.delenv("STORAGE_BACKEND", raising=False)
    page = client.get("/upload").get_data(as_text=True)
    assert 'action="/upload"' in page and "data-direct-upload" not in page
    assert "blob-client.js" not in page and "upload.js" not in page


def test_the_upload_page_uploads_directly_on_the_blob_backend(client, me, monkeypatch):
    monkeypatch.setenv("STORAGE_BACKEND", "blob")
    page = client.get("/upload").get_data(as_text=True)
    assert 'data-direct-upload="1"' in page and f'data-user-id="{me}"' in page
    assert "vendor/blob-client.js" in page and "static/upload.js" in page
