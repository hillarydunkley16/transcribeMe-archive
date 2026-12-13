"""The owner layout and the pages moved onto it (SPEC-owner-ui-refresh)."""
import re

import pytest
from flask import flash, render_template_string

from conftest import login

PAGE = '{% extends "owner.html" %}{% block title %}Test{% endblock %}{% block main %}<p id="body">hello</p>{% endblock %}'


def render(app, logged_in=False, path="/", flashes=(), endpoint=None):
    """Render a throwaway page on owner.html as the app would."""
    with app.test_request_context(path):
        from flask import session
        if logged_in:
            session["user_id"] = 1
        for category, message in flashes:
            flash(message, category)
        return render_template_string(PAGE)


def test_owner_layout_uses_design_css_not_bootstrap(app):
    html = render(app)
    assert "css/tokens.css" in html and "css/components.css" in html
    assert "bootstrap" not in html.lower()
    assert "navbar" not in html


def test_logged_in_nav_has_brand_upload_and_a_logout_button(app):
    html = render(app, logged_in=True)
    nav = re.search(r"<nav.*?</nav>", html, re.S).group(0)
    assert 'class="brand"' in nav and 'href="/upload"' in nav
    assert "Register" not in nav and "Log In" not in nav
    # Log Out is a POST form with a CSRF token, not a link
    form = re.search(r'<form[^>]*action="/logout"[^>]*>.*?</form>', nav, re.S).group(0)
    assert 'method="post"' in form.lower()
    assert 'name="csrf_token"' in form
    assert 'href="/logout"' not in nav


def test_logged_out_nav_has_register_and_login(app):
    nav = re.search(r"<nav.*?</nav>", render(app), re.S).group(0)
    assert 'href="/register"' in nav and 'href="/login"' in nav
    assert "/logout" not in nav and 'href="/upload"' not in nav


def test_nav_never_collapses(app):
    html = render(app, logged_in=True)
    assert "toggler" not in html and "collapse" not in html


def test_current_page_is_marked_in_the_nav(app):
    assert 'href="/upload" aria-current="page"' in render(app, logged_in=True, path="/upload")
    assert "aria-current" not in render(app, logged_in=True, path="/")


def test_flash_line_is_absent_when_empty(app):
    assert "flash" not in render(app).lower()
    assert 'role="status"' not in render(app) and 'role="alert"' not in render(app)


def test_flash_line_is_a_status_and_errors_are_alerts(app):
    html = render(app, flashes=[("message", "Item deleted successfully.")])
    assert 'role="status"' in html and "Item deleted successfully." in html
    html = render(app, flashes=[("error", "Not saved.")])
    assert 'role="alert"' in html


def test_no_footer_and_no_validator_badge(app):
    html = render(app, logged_in=True)
    assert "<footer" not in html and "validator" not in html.lower()


def test_page_content_is_inside_main(app):
    assert re.search(r'<main id="main"[^>]*>.*id="body".*</main>', render(app), re.S)


def test_get_logout_is_not_allowed(client):
    login(client)
    assert client.get("/logout").status_code == 405


def test_logout_without_a_token_is_rejected(csrf_client):
    assert csrf_client.post("/logout").status_code == 400


def test_logout_with_a_post_clears_the_session(client):
    login(client)
    response = client.post("/logout")
    assert response.status_code == 302
    assert client.get("/").status_code == 302  # back to login


def test_pages_not_yet_moved_still_have_a_working_logout_button(client):
    # layout.html (old) stays until the last task, so its Log Out must be a POST too
    login(client)
    html = client.get("/").get_data(as_text=True)
    assert re.search(r'<form action="/logout" method="post">', html)
    assert 'href="/logout"' not in html


# ---- T2: apology page and Go back --------------------------------------------------------

@pytest.fixture
def apology_html(app, app_module):
    def render_apology(message="must provide username", code=400, referrer=None):
        headers = {"Referer": referrer} if referrer else {}
        with app.test_request_context("/login", method="POST", headers=headers):
            response = app_module.apology(message, code)
            body, status = response
            return body, status
    return render_apology


def test_apology_shows_the_message_as_text_with_go_back(apology_html):
    html, status = apology_html("must provide username")
    assert status == 400
    assert "must provide username" in html
    assert re.search(r'<a [^>]*href="[^"]+"[^>]*>Go back</a>', html)


def test_apology_has_no_image_and_no_outside_requests(apology_html):
    html, _ = apology_html()
    assert "<img" not in html
    assert "memegen" not in html and "imgur" not in html
    assert not re.search(r'(?:src|href)="https?://', html)


def test_apology_escapes_the_message(apology_html):
    html, _ = apology_html("<script>alert(1)</script>")
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_apology_with_no_message_falls_back_to_a_generic_line(apology_html):
    html, _ = apology_html("")
    assert "Go back and try again" in html
    assert ">Go back</a>" in html


def test_apology_keeps_its_status_code(apology_html):
    assert apology_html("x", 429)[1] == 429


@pytest.mark.parametrize("referrer, expected", [
    ("http://localhost/details?id=3", "/details?id=3"),   # same host: back where they were
    ("http://localhost/upload", "/upload"),
    (None, "/"),                                           # no referrer
    ("", "/"),
    ("http://evil.example/phish", "/"),                    # another host
    ("http://localhost.evil.example/x", "/"),              # a host that only starts the same
    ("//evil.example/x", "/"),                             # scheme-relative
    ("javascript:alert(1)", "/"),
    ("http://[::1", "/"),                                  # malformed
    ("not a url at all", "/"),
    ("http://user@evil.example/", "/"),
])
def test_back_target_only_goes_to_this_site(app, app_module, referrer, expected):
    headers = {"Referer": referrer} if referrer is not None else {}
    with app.test_request_context("/login", method="POST", headers=headers):
        assert app_module.back_target() == expected


def test_a_failed_login_shows_the_apology_with_a_working_go_back(client):
    response = client.post("/login", data={}, headers={"Referer": "http://localhost/login"})
    html = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "must provide username" in html
    assert 'href="/login"' in html


# ---- T3: login and register ------------------------------------------------------------------

def field(html, name):
    """The <input> for this field name, and whether a visible <label for=...> points at it."""
    tag = re.search(r'<input[^>]*name="%s"[^>]*>' % name, html).group(0)
    field_id = re.search(r'id="([^"]+)"', tag).group(1)
    label = re.search(r'<label[^>]*for="%s"[^>]*>([^<]+)</label>' % re.escape(field_id), html)
    return tag, label.group(1).strip() if label else None


@pytest.mark.parametrize("path", ["/login", "/register"])
def test_auth_pages_are_on_the_owner_layout(client, path):
    html = client.get(path).get_data(as_text=True)
    assert "css/tokens.css" in html and "bootstrap" not in html.lower()
    assert "<h1>" in html
    assert 'name="csrf_token"' in html


def test_login_has_visible_labels_and_autocomplete_hints(client):
    html = client.get("/login").get_data(as_text=True)
    tag, label = field(html, "username")
    assert label == "Username" and 'autocomplete="username"' in tag
    tag, label = field(html, "password")
    assert label == "Password" and 'autocomplete="current-password"' in tag and 'type="password"' in tag


def test_register_has_visible_labels_and_autocomplete_hints(client):
    html = client.get("/register").get_data(as_text=True)
    tag, label = field(html, "username")
    assert label == "Username" and 'autocomplete="username"' in tag
    tag, label = field(html, "password")
    assert label == "Password" and 'autocomplete="new-password"' in tag
    tag, label = field(html, "confirmation")
    assert label == "Confirm password" and 'autocomplete="new-password"' in tag


def test_login_links_to_register_and_register_links_to_login(client):
    assert re.search(r'New here\? <a href="/register">Register</a>', client.get("/login").get_data(as_text=True))
    assert re.search(r'Already registered\? <a href="/login">Log in</a>', client.get("/register").get_data(as_text=True))


def test_auth_field_names_and_actions_are_unchanged(client):
    login_html = client.get("/login").get_data(as_text=True)
    assert 'action="/login"' in login_html and 'method="post"' in login_html
    register_html = client.get("/register").get_data(as_text=True)
    assert 'action="/register"' in register_html
    for name in ("username", "password", "confirmation"):
        assert f'name="{name}"' in register_html
