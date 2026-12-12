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
    assert b"must-provide-username" in response.data


def test_post_without_token_is_400_with_apology_page(csrf_client):
    response = csrf_client.post("/login", data={"username": "a", "password": "b"})
    assert response.status_code == 400
    assert response.mimetype == "text/html"
    assert b"must-provide-username" not in response.data


def test_post_without_token_is_400_json_for_fetch(csrf_client):
    response = csrf_client.post("/autosave", json={"page": "1", "transcription": "x"},
                                headers={"Accept": "application/json"})
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_post_with_valid_token_is_not_blocked(csrf_client, token):
    # Gets past the CSRF check and reaches the route's own validation
    response = csrf_client.post("/login", data={"csrf_token": token})
    assert b"must-provide-username" in response.data
