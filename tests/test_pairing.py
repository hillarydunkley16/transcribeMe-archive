import hashlib
import time

import pytest
from sqlalchemy import text

from conftest import login


@pytest.fixture
def pairing(app_module, app):
    import pairing as module
    return module


def make_user(models, name="alice"):
    with models.app.app_context():
        user = models.User(username=name, hash="x")
        models.db.session.add(user)
        models.db.session.commit()
        return user.id


def run(models, fn, *args):
    with models.app.app_context():
        return fn(*args)


def expire(models, token):
    import pairing
    with models.app.app_context():
        models.db.session.execute(text("UPDATE pairings SET expires_at = :t WHERE token_hash = :h"),
                                  {"t": int(time.time()) - 1, "h": pairing.hash_token(token)})
        models.db.session.commit()


# ---- core ----

def test_create_stores_only_the_hash(models, pairing):
    user_id = make_user(models)
    token = run(models, pairing.create_pairing, user_id)
    with models.app.app_context():
        rows = models.db.session.execute(text("SELECT token_hash FROM pairings")).all()
    assert [r[0] for r in rows] == [hashlib.sha256(token.encode()).hexdigest()]
    assert token not in rows[0][0]
    assert len(token) >= 43  # 32 random bytes, url-safe


def test_token_is_usable_then_spent_once(models, pairing):
    token = run(models, pairing.create_pairing, make_user(models))
    assert run(models, pairing.is_usable, token)
    first = run(models, pairing.claim_pairing, token)
    assert first is not None
    assert run(models, pairing.claim_pairing, token) is None  # second claim loses
    assert not run(models, pairing.is_usable, token)


def test_unknown_and_expired_tokens_cannot_be_claimed(models, pairing):
    token = run(models, pairing.create_pairing, make_user(models))
    expire(models, token)
    assert run(models, pairing.claim_pairing, token) is None
    assert run(models, pairing.claim_pairing, "not-a-real-token") is None
    assert not run(models, pairing.is_usable, token)


def test_release_gives_the_token_back(models, pairing):
    token = run(models, pairing.create_pairing, make_user(models))
    pairing_id, _ = run(models, pairing.claim_pairing, token)
    run(models, pairing.release_pairing, pairing_id)
    assert run(models, pairing.is_usable, token)


def test_status_only_for_the_owner(models, pairing):
    alice = make_user(models, "alice")
    bob = make_user(models, "bob")
    token = run(models, pairing.create_pairing, alice)
    assert run(models, pairing.pairing_status, token, alice) == {"status": "waiting", "letter_id": None}
    assert run(models, pairing.pairing_status, token, bob) is None
    assert run(models, pairing.pairing_status, "nope", alice) is None
    expire(models, token)
    assert run(models, pairing.pairing_status, token, alice)["status"] == "expired"


def test_old_rows_are_cleaned_up_when_a_new_pairing_is_made(models, pairing):
    user_id = make_user(models)
    old = run(models, pairing.create_pairing, user_id)
    with models.app.app_context():
        models.db.session.execute(text("UPDATE pairings SET created_at = :t"), {"t": int(time.time()) - 2 * 86400})
        models.db.session.commit()
    run(models, pairing.create_pairing, user_id)
    assert run(models, pairing.pairing_status, old, user_id) is None


def test_qr_svg_is_an_inline_svg(pairing):
    svg = pairing.qr_svg("http://192.168.1.20:5000/m/abc")
    assert svg.lstrip().startswith("<svg") and "</svg>" in svg


# ---- routes ----
import io
import re

from conftest import JPG_BYTES, PNG_BYTES, pdf_bytes
from test_search import found

EXPIRED_TEXT = "This link has expired"


def start_pairing(client):
    response = client.post("/pair")
    assert response.status_code == 200
    data = response.get_json()
    token = data["url"].rsplit("/m/", 1)[1]
    return token, data


def phone_post(client, token, files):
    """files: list of (bytes, filename). The phone has its own client: no login."""
    data = {"file": [(io.BytesIO(content), name) for content, name in files]}
    return client.post(f"/m/{token}", data=data, content_type="multipart/form-data")


@pytest.fixture
def phone(app):
    return app.test_client()  # a second client with no session cookie


def letters(models):
    with models.app.app_context():
        return [(l.id, l.owner_id, l.filename, [p.file_path for p in l.pages]) for l in models.Letter.query.all()]


def test_create_pairing_needs_login(client):
    assert client.post("/pair").status_code == 302


def test_create_pairing_returns_url_svg_and_status_url(client, models):
    login(client, "alice")
    token, data = start_pairing(client)
    assert data["url"].startswith("http://localhost/m/")
    assert data["svg"].lstrip().startswith("<svg")
    assert data["status_url"] == f"/pair/{token}/status"
    assert data["expires_in"] == 600
    assert "no-store" in client.post("/pair").headers["Cache-Control"]
    with models.app.app_context():
        stored = models.db.session.execute(text("SELECT token_hash FROM pairings")).scalars().all()
    assert token not in " ".join(stored)


def test_phone_page_loads_without_login_and_does_not_leak_the_token(client, phone):
    login(client, "alice")
    token, _ = start_pairing(client)
    response = phone.get(f"/m/{token}")
    assert response.status_code == 200
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "no-store" in response.headers["Cache-Control"]
    body = response.get_data(as_text=True)
    assert 'capture="environment"' in body
    assert "http://" not in body and "https://" not in body  # nothing external is loaded


def test_phone_upload_makes_one_ordered_letter_for_the_desktop_user(client, phone, models):
    login(client, "alice")
    token, _ = start_pairing(client)
    response = phone_post(phone, token, [(JPG_BYTES, "b_10.jpg"), (PNG_BYTES, "b_2.png"), (JPG_BYTES, "a_1.jpg")])
    assert response.status_code == 200
    assert response.headers["Referrer-Policy"] == "no-referrer"
    [(letter_id, owner_id, filename, paths)] = letters(models)
    assert filename == "a_1.jpg"
    assert [p.rsplit("/", 1)[1] for p in paths] == ["page_1.jpg", "page_2.png", "page_3.jpg"]
    with models.app.app_context():
        alice = models.User.query.filter_by(username="alice").first().id
    assert owner_id == alice
    status = client.get(f"/pair/{token}/status").get_json()
    assert status == {"status": "done", "letter_id": letter_id}


def test_phone_letter_has_blank_details_and_is_searchable_after_editing(client, phone, models):
    login(client, "alice")
    token, _ = start_pairing(client)
    phone_post(phone, token, [(PNG_BYTES, "photo.png")])
    [(letter_id, _, _, _)] = letters(models)
    body = client.get("/", query_string={"q": "photo"}).get_data(as_text=True)
    assert "photo.png" in body and "None" not in body
    client.post("/submit", data={"id": letter_id, "status": "draft", "sender": "Winifred"})
    assert "photo.png" in found(client, "winifred")


def test_token_works_once(client, phone, models):
    login(client, "alice")
    token, _ = start_pairing(client)
    assert phone_post(phone, token, [(PNG_BYTES, "a.png")]).status_code == 200
    again = phone_post(phone, token, [(PNG_BYTES, "b.png")])
    assert again.status_code == 404 and EXPIRED_TEXT in again.get_data(as_text=True)
    assert phone.get(f"/m/{token}").status_code == 404
    assert len(letters(models)) == 1


def test_expired_unknown_and_used_links_look_identical(client, phone, models):
    login(client, "alice")
    expired, _ = start_pairing(client)
    expire(models, expired)
    used, _ = start_pairing(client)
    phone_post(phone, used, [(PNG_BYTES, "a.png")])
    pages = [phone.get(f"/m/{t}") for t in (expired, used, "made-up-token")]
    assert {p.status_code for p in pages} == {404}
    assert len({p.get_data() for p in pages}) == 1
    post = phone_post(phone, expired, [(PNG_BYTES, "b.png")])
    assert post.status_code == 404 and EXPIRED_TEXT in post.get_data(as_text=True)
    assert len(letters(models)) == 1


def test_bad_image_rejects_everything_and_the_phone_can_retry(client, phone, models, app):
    login(client, "alice")
    token, _ = start_pairing(client)
    response = phone_post(phone, token, [(PNG_BYTES, "ok.png"), (b"not an image", "fake.jpg")])
    assert response.status_code == 400
    assert "fake.jpg" in response.get_data(as_text=True)
    assert letters(models) == []
    import os
    assert os.listdir(app.config["UPLOAD_FOLDER"]) == []
    assert client.get(f"/pair/{token}/status").get_json()["status"] == "waiting"
    assert phone_post(phone, token, [(PNG_BYTES, "ok.png")]).status_code == 200


def test_phone_cannot_send_a_pdf(client, phone, models):
    login(client, "alice")
    token, _ = start_pairing(client)
    response = phone_post(phone, token, [(pdf_bytes(), "scan.pdf")])
    assert response.status_code == 400
    assert letters(models) == []
    assert phone.get(f"/m/{token}").status_code == 200  # token not spent


def test_phone_with_no_files_gets_a_message(client, phone, models):
    login(client, "alice")
    token, _ = start_pairing(client)
    response = phone_post(phone, token, [])
    assert response.status_code == 400
    assert "Choose at least one file" in response.get_data(as_text=True)
    assert phone.get(f"/m/{token}").status_code == 200


def test_too_large_upload_answers_with_the_phone_page_and_keeps_the_token(client, phone, app):
    login(client, "alice")
    token, _ = start_pairing(client)
    app.config["MAX_CONTENT_LENGTH"] = 1000
    try:
        response = phone_post(phone, token, [(PNG_BYTES + b"x" * 5000, "big.png")])
    finally:
        app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
    assert response.status_code == 413
    body = response.get_data(as_text=True)
    assert "too large" in body and "capture" in body  # the phone page, with its camera input
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert phone.get(f"/m/{token}").status_code == 200


def test_status_needs_login_and_the_owner(client, phone, models):
    login(client, "alice")
    token, _ = start_pairing(client)
    assert client.get(f"/pair/{token}/status").get_json() == {"status": "waiting", "letter_id": None}
    assert phone.get(f"/pair/{token}/status").status_code == 302  # the phone itself can't ask
    login(client, "bob")
    assert client.get(f"/pair/{token}/status").status_code == 404
    login(client, "alice")
    expire(models, token)
    assert client.get(f"/pair/{token}/status").get_json()["status"] == "expired"


def test_the_phone_cannot_read_letters_or_files(client, phone, models):
    login(client, "alice")
    token, _ = start_pairing(client)
    phone_post(phone, token, [(PNG_BYTES, "a.png")])
    [(letter_id, _, _, paths)] = letters(models)
    assert phone.get("/details", query_string={"id": letter_id}).status_code == 302
    assert phone.get(f"/upload/{paths[0]}").status_code == 302
    assert phone.get("/").status_code == 302


def test_desktop_upload_still_works_and_is_unaffected(client, models):
    login(client, "alice")
    data = {"file": [(io.BytesIO(pdf_bytes(2)), "scan.pdf")], "sender": "Ada", "recipient": "C", "date": "1843-01-01"}
    assert client.post("/upload", data=data, content_type="multipart/form-data").status_code == 200
    assert len(letters(models)) == 1
