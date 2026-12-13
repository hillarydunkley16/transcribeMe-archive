"""Production settings: signed-cookie sessions, SECRET_KEY, cookie flags, proxy headers and /healthz."""
import pytest

import config
from conftest import login


def test_a_missing_secret_key_stops_the_app_from_starting():
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        config.secret_key(None)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        config.secret_key("   ")


def test_a_secret_key_is_used_as_given():
    assert config.secret_key(" abc123 ") == "abc123"


def test_production_cookies_are_secure_httponly_and_lax():
    settings = config.cookie_settings(production=True)
    assert settings == {"SESSION_COOKIE_SECURE": True, "SESSION_COOKIE_HTTPONLY": True,
                        "SESSION_COOKIE_SAMESITE": "Lax"}


def test_local_cookies_are_not_secure_so_http_localhost_works():
    settings = config.cookie_settings(production=False)
    assert settings["SESSION_COOKIE_SECURE"] is False
    assert settings["SESSION_COOKIE_HTTPONLY"] is True
    assert settings["SESSION_COOKIE_SAMESITE"] == "Lax"


def test_production_is_detected_on_vercel_or_by_app_env():
    assert config.is_production({"VERCEL": "1"})
    assert config.is_production({"APP_ENV": "production"})
    assert not config.is_production({})


def test_the_session_cookie_is_signed_httponly_and_lax(client):
    client.post("/register", data={"username": "alice", "password": "pw", "confirmation": "pw"})
    response = client.post("/login", data={"username": "alice", "password": "pw"})
    cookie = response.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
    value = cookie.split(";")[0].split("=", 1)[1]
    assert "." in value  # a signed cookie carries a signature; a session id would not


def test_the_cookie_is_marked_secure_when_production_settings_are_on(app, client):
    app.config["SESSION_COOKIE_SECURE"] = True
    try:
        client.post("/register", data={"username": "alice", "password": "pw", "confirmation": "pw"},
                    base_url="https://localhost")
        response = client.post("/login", data={"username": "alice", "password": "pw"}, base_url="https://localhost")
        assert "Secure" in response.headers["Set-Cookie"]
    finally:
        app.config["SESSION_COOKIE_SECURE"] = False


def test_a_tampered_session_cookie_is_not_logged_in(client):
    login(client, "alice")
    assert client.get("/").status_code == 200
    cookie = client.get_cookie("session")
    client.set_cookie("session", cookie.value[:-3] + ("AAA" if not cookie.value.endswith("AAA") else "BBB"))
    assert client.get("/").status_code == 302


def test_pairing_url_is_https_when_the_proxy_says_https(client):
    login(client, "alice")
    response = client.post("/pair", headers={"X-Forwarded-Proto": "https", "X-Forwarded-Host": "letters.example.com"})
    assert response.get_json()["url"].startswith("https://letters.example.com/m/")


def test_healthz_is_public_and_checks_the_database(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_healthz_reports_503_when_the_database_is_down(client, monkeypatch, models):
    def broken(*args, **kwargs):
        raise RuntimeError("database is down")
    monkeypatch.setattr(models.db.session, "execute", broken)
    assert client.get("/healthz").status_code == 503
