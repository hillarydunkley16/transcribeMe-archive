"""POST /m/<token>/direct: the phone has put its photos in temporary Blob storage; the pairing token is its credential."""
import pytest

import pairing as pairing_module
import storage
from conftest import JPG_BYTES, PNG_BYTES, login, pdf_bytes
from test_direct_upload import BATCH, FakeTemp
from test_pairing import expire, letters, make_user, start_pairing


@pytest.fixture
def temp(monkeypatch):
    fake = FakeTemp()
    monkeypatch.setattr(storage, "read_upload", fake.read)
    monkeypatch.setattr(storage, "delete_upload", fake.delete)
    return fake


@pytest.fixture
def phone(app):
    return app.test_client()  # no session cookie: the token is the only credential


@pytest.fixture
def paired(client, models):
    """A logged-in laptop with a fresh pairing. Returns (token, folder name the phone must use)."""
    login(client, "alice")
    token, _ = start_pairing(client)
    return token, pairing_module.hash_token(token)[:16]


def put(temp, folder, name, data, batch=BATCH):
    key = f"tmp/m/{folder}/{batch}/{name}"
    temp.files[key] = data
    return key


def finish(phone, token, keys):
    return phone.post(f"/m/{token}/direct", json={"pathnames": keys})


def status(client, token):
    return client.get(f"/pair/{token}/status").get_json()


def test_photos_become_one_letter_for_the_laptop_user_and_the_laptop_sees_it(client, phone, models, temp, paired):
    token, folder = paired
    keys = [put(temp, folder, "photo_001.jpg", JPG_BYTES + b"1"), put(temp, folder, "photo_002.png", PNG_BYTES + b"2")]
    response = finish(phone, token, keys)
    assert response.status_code == 200
    assert response.get_json() == {"ok": True}
    made = letters(models)
    assert len(made) == 1 and made[0][2] == "photo_001.jpg"
    assert [p.rsplit("/", 1)[1] for p in made[0][3]] == ["page_1.jpg", "page_2.png"]
    assert storage.read_scan(made[0][3][1]) == PNG_BYTES + b"2"
    assert status(client, token) == {"status": "done", "letter_id": made[0][0]}
    assert temp.files == {} and sorted(temp.deleted) == sorted(keys)


def test_the_response_is_private(phone, temp, paired):
    token, folder = paired
    response = finish(phone, token, [put(temp, folder, "photo_001.jpg", JPG_BYTES)])
    assert "no-store" in response.headers["Cache-Control"]
    assert response.headers["Referrer-Policy"] == "no-referrer"


def test_an_expired_link_is_refused_and_nothing_is_read(client, phone, models, temp, paired):
    token, folder = paired
    expire(models, token)
    response = finish(phone, token, [put(temp, folder, "photo_001.jpg", JPG_BYTES)])
    assert response.status_code == 404 and "expired" in response.get_json()["error"]
    assert temp.reads == [] and letters(models) == []


def test_a_link_that_already_sent_a_letter_cannot_be_used_again(phone, models, temp, paired):
    token, folder = paired
    assert finish(phone, token, [put(temp, folder, "photo_001.jpg", JPG_BYTES)]).status_code == 200
    again = finish(phone, token, [put(temp, folder, "photo_001.jpg", JPG_BYTES, batch="aaaaaaaa-5d4a-4b7e-9c0d-1a2b3c4d5e6f")])
    assert again.status_code == 404
    assert len(letters(models)) == 1


@pytest.mark.parametrize("make_key", [
    lambda folder: f"tmp/m/{'0' * 16}/{BATCH}/a.jpg",   # another pairing's folder
    lambda folder: f"tmp/u1/{BATCH}/a.jpg",             # a laptop user's folder
    lambda folder: f"scans/{BATCH}/a.jpg",              # an existing scan
    lambda folder: f"tmp/m/{folder}/{BATCH}/a.pdf",     # phones send images only
    lambda folder: f"tmp/m/{folder}/{BATCH}/../a.jpg",
])
def test_paths_outside_the_pairings_own_folder_are_refused_and_do_not_spend_the_link(client, phone, models, temp, paired, make_key):
    token, folder = paired
    key = make_key(folder)
    temp.files[key] = JPG_BYTES
    response = finish(phone, token, [key])
    assert response.status_code == 400
    assert temp.reads == [] and letters(models) == []
    assert status(client, token)["status"] == "waiting"


def test_no_files_is_refused_and_does_not_spend_the_link(client, phone, temp, paired):
    token, _ = paired
    assert finish(phone, token, []).status_code == 400
    assert status(client, token)["status"] == "waiting"


def test_garbage_bodies_are_a_400(phone, temp, paired):
    token, _ = paired
    assert phone.post(f"/m/{token}/direct", data="nope", content_type="application/json").status_code == 400
    assert phone.post(f"/m/{token}/direct", json={"pathnames": "a.jpg"}).status_code == 400


def test_a_renamed_file_is_rejected_cleaned_up_and_the_phone_can_try_again(client, phone, models, temp, paired):
    token, folder = paired
    key = put(temp, folder, "photo_001.jpg", b"not really a jpeg")
    response = finish(phone, token, [key])
    assert response.status_code == 400 and "could not be read" in response.get_json()["error"]
    assert letters(models) == [] and temp.files == {}
    assert status(client, token)["status"] == "waiting"
    retry = finish(phone, token, [put(temp, folder, "photo_001.jpg", JPG_BYTES, batch="bbbbbbbb-5d4a-4b7e-9c0d-1a2b3c4d5e6f")])
    assert retry.status_code == 200


def test_a_file_that_never_arrived_releases_the_link(client, phone, models, temp, paired):
    token, folder = paired
    response = finish(phone, token, [f"tmp/m/{folder}/{BATCH}/photo_001.jpg"])
    assert response.status_code == 400
    assert status(client, token)["status"] == "waiting"


def test_a_storage_failure_is_a_503_cleans_up_and_releases_the_link(client, phone, models, temp, paired, monkeypatch):
    token, folder = paired
    key = put(temp, folder, "photo_001.jpg", JPG_BYTES)

    def broken(k, data):
        raise storage.StorageError("blob is down")
    monkeypatch.setattr(storage, "save_scan", broken)
    response = finish(phone, token, [key])
    assert response.status_code == 503
    assert temp.files == {} and letters(models) == []
    assert status(client, token)["status"] == "waiting"


def test_photos_over_25_mb_in_total_are_rejected_cleaned_up_and_release_the_link(client, phone, models, temp, paired):
    token, folder = paired
    big = JPG_BYTES + b"\x00" * (13 * 1024 * 1024)
    keys = [put(temp, folder, "photo_001.jpg", big), put(temp, folder, "photo_002.jpg", big)]
    response = finish(phone, token, keys)
    assert response.status_code == 413
    assert temp.files == {} and letters(models) == []
    assert status(client, token)["status"] == "waiting"


def test_the_phone_page_sends_directly_only_on_the_blob_backend(phone, temp, paired, monkeypatch):
    token, _ = paired
    monkeypatch.delenv("STORAGE_BACKEND", raising=False)
    plain = phone.get(f"/m/{token}").get_data(as_text=True)
    assert "data-direct-upload" not in plain and "blob-client.js" not in plain
    monkeypatch.setenv("STORAGE_BACKEND", "blob")
    direct = phone.get(f"/m/{token}").get_data(as_text=True)
    assert 'data-direct-upload="1"' in direct and "vendor/blob-client.js" in direct and "phone-upload.js" in direct
