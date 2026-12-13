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
