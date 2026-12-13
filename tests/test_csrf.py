"""CSRF protection (SPEC-csrf-and-limits). The default test client has CSRF off; csrf_client has it on."""
import pytest
from flask import session
from flask_wtf.csrf import generate_csrf


@pytest.fixture
def token(csrf_client):
    """A valid token tied to csrf_client's session, the way a rendered form would carry one."""
    with csrf_client:
        csrf_client.get("/login")
        value = generate_csrf()
        raw = session["csrf_token"]
    with csrf_client.session_transaction() as sess:
        sess["csrf_token"] = raw
    return value


def test_token_never_expires_mid_session(app_module):
    # A letter page can stay open for hours while someone types, so a timed token would break autosave
    assert app_module.app.config["WTF_CSRF_TIME_LIMIT"] is None


def test_default_client_has_csrf_off(client):
    # Reaches the route's own validation instead of being stopped for a missing token
    response = client.post("/login", data={})
    assert b"must provide username" in response.data


def test_post_without_token_is_400_with_apology_page(csrf_client):
    response = csrf_client.post("/login", data={"username": "a", "password": "b"})
    assert response.status_code == 400
    assert response.mimetype == "text/html"
    assert b"must provide username" not in response.data


def test_post_without_token_is_400_json_for_fetch(csrf_client):
    response = csrf_client.post("/autosave", json={"page": "1", "transcription": "x"},
                                headers={"Accept": "application/json"})
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_post_with_valid_token_is_not_blocked(csrf_client, token):
    # Gets past the CSRF check and reaches the route's own validation
    response = csrf_client.post("/login", data={"csrf_token": token})
    assert b"must provide username" in response.data


# ---- T2: every HTML form carries the token -------------------------------------------------

import io
import re

from conftest import pdf_bytes

TOKEN_INPUT = re.compile(r'<input[^>]*name="csrf_token"[^>]*value="([^"]+)"')


def page_token(client, url):
    """The token a real form on this page would send back."""
    html = client.get(url).get_data(as_text=True)
    found = TOKEN_INPUT.findall(html)
    assert found, f"{url} has no csrf_token input"
    return found[0], len(found)


def sign_in(client, username="alice", password="pw"):
    token, _ = page_token(client, "/register")
    client.post("/register", data={"username": username, "password": password,
                                   "confirmation": password, "csrf_token": token})
    token, _ = page_token(client, "/login")
    response = client.post("/login", data={"username": username, "password": password, "csrf_token": token})
    assert response.status_code == 302


@pytest.mark.parametrize("path", ["/register", "/login", "/upload", "/submit", "/delete/1"])
def test_each_form_route_rejects_a_post_without_a_token(csrf_client, path):
    assert csrf_client.post(path, data={}).status_code == 400


def test_register_and_login_forms_have_tokens(csrf_client):
    assert page_token(csrf_client, "/register")[1] == 1
    assert page_token(csrf_client, "/login")[1] == 1


def test_upload_details_and_delete_work_with_tokens(csrf_client, models):
    sign_in(csrf_client)

    # Upload page: the upload form has a token, and the upload goes through with it
    token, _ = page_token(csrf_client, "/upload")
    response = csrf_client.post("/upload", data={"file": (io.BytesIO(pdf_bytes(1)), "l.pdf"), "csrf_token": token},
                                content_type="multipart/form-data")
    # A successful upload sends the user on to the details page
    assert response.status_code == 302

    with models.app.app_context():
        letter = models.Letter.query.one()
        letter_id = letter.id

    # Details page: the form has a token and saving works with it
    details_token, count = page_token(csrf_client, f"/details?id={letter_id}")
    assert count == 3  # the details form, the note form and Log Out
    response = csrf_client.post("/submit", data={"id": letter_id, "status": "draft", "sender": "Ann",
                                                 "csrf_token": details_token})
    assert response.status_code != 400

    # Home page: the delete form has a token and deleting works with it
    token, count = page_token(csrf_client, "/")
    assert count == 2  # the delete form and Log Out
    csrf_client.post(f"/delete/{letter_id}", data={"csrf_token": token})
    with models.app.app_context():
        assert models.Letter.query.count() == 0


# ---- T3: fetch calls send the token, the phone routes are exempt ---------------------------

import pathlib

STATIC = pathlib.Path(__file__).resolve().parent.parent / "static"


@pytest.mark.parametrize("path", ["/autosave", "/autosave-status", "/draft", "/pair"])
def test_each_fetch_route_rejects_a_post_without_a_token(csrf_client, path):
    response = csrf_client.post(path, json={}, headers={"Accept": "application/json"})
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_fetch_routes_accept_the_token_in_the_header(csrf_client, models):
    sign_in(csrf_client)
    header_token, _ = page_token(csrf_client, "/upload")
    response = csrf_client.post("/pair", headers={"Accept": "application/json", "X-CSRFToken": header_token})
    assert response.status_code == 200
    assert response.get_json()["url"]


def test_layout_carries_the_token_for_scripts(csrf_client):
    sign_in(csrf_client)
    html = csrf_client.get("/upload").get_data(as_text=True)
    assert re.search(r'<meta name="csrf-token" content="[^"]+">', html)


@pytest.mark.parametrize("script", ["autosave.js", "draft.js", "pair.js"])
def test_scripts_send_the_token_header(script):
    source = (STATIC / script).read_text()
    assert "X-CSRFToken" in source
    assert 'meta[name="csrf-token"]' in source


def test_every_post_in_a_script_sends_the_token_header():
    # One header somewhere in a file is not enough: autosave.js makes two POSTs (text and status).
    # Only POSTs need a token, so pair.js's GET that polls for the phone is not counted.
    for script in ("autosave.js", "draft.js", "pair.js", "upload.js"):
        source = (STATIC / script).read_text()
        calls = len(re.findall(r"method:\s*['\"]POST['\"]", source))
        headers = len(re.findall(r"X-CSRFToken", source))
        assert headers >= calls, f"{script}: {calls} POST calls but {headers} token headers"


def test_phone_upload_needs_no_token(csrf_client):
    # The one-time URL is the credential; the phone has no session, so it cannot hold a CSRF token.
    # Reaching the "link expired" answer (404) rather than the CSRF one (400) shows it is exempt.
    response = csrf_client.post("/m/not-a-real-token", data={})
    assert response.status_code == 404


# ---- direct uploads (added by the deployment work) ------------------------------------------

def test_laptop_direct_upload_rejects_a_post_without_a_token(csrf_client):
    sign_in(csrf_client)
    response = csrf_client.post("/upload/direct", json={"pathnames": []}, headers={"Accept": "application/json"})
    assert response.status_code == 400
    assert response.get_json()["error"] == "Your session expired. Reload the page and try again."


def test_laptop_direct_upload_accepts_the_token_in_the_header(csrf_client):
    sign_in(csrf_client)
    header_token, _ = page_token(csrf_client, "/upload")
    response = csrf_client.post("/upload/direct", json={"pathnames": []},
                                headers={"Accept": "application/json", "X-CSRFToken": header_token})
    # Past the CSRF check: the route's own validation answers (no files given)
    assert response.get_json()["error"] != "Your session expired. Reload the page and try again."


def test_upload_script_sends_the_token_header():
    source = (STATIC / "upload.js").read_text()
    assert "X-CSRFToken" in source
    assert 'meta[name="csrf-token"]' in source


def test_phone_direct_upload_needs_no_token(csrf_client):
    # Like /m/<token>: the one-time URL is the credential, so the route is exempt. Whatever the route
    # itself answers (here, that nothing was sent), it must not be the CSRF "session expired" answer.
    response = csrf_client.post("/m/not-a-real-token/direct", json={"pathnames": []},
                                headers={"Accept": "application/json"})
    assert response.get_json()["error"] != "Your session expired. Reload the page and try again."
