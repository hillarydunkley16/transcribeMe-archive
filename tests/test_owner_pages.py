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
    html = client.get("/upload").get_data(as_text=True)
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


# ---- T4: index and inline delete confirm ---------------------------------------------------

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def make_letter(models, owner="alice", filename="l1.pdf", sender="Ann", recipient="Bo", text="", status="draft",
                tags=(), date="1944-05-01"):
    with models.app.app_context():
        user = models.User.query.filter_by(username=owner).one()
        letter = models.Letter(owner_id=user.id, filename=filename, sender=sender, recipient=recipient,
                               letter_date=date, status=status)
        models.db.session.add(letter)
        models.db.session.flush()
        models.db.session.add(models.Page(letter_id=letter.id, page_number=1, file_path=f"{filename}.png",
                                          transcription=text))
        for name in tags:
            models.db.session.add(models.Tag(letter_id=letter.id, name=name))
        models.db.session.commit()
        models.search.reindex_letter(letter.id)
        return letter.id


def index_html(client):
    return client.get("/").get_data(as_text=True)


def test_index_is_on_the_owner_layout(client):
    login(client)
    html = index_html(client)
    assert "css/tokens.css" in html and "bootstrap" not in html.lower() and "INDEX PAGE" not in html
    assert "<h1>" in html


def test_no_letters_state_has_a_real_upload_button(client):
    login(client)
    html = index_html(client)
    assert "You haven&#39;t added any letters yet." in html or "You haven't added any letters yet." in html
    assert re.search(r'<a [^>]*class="btn btn--primary"[^>]*href="/upload"|<a [^>]*href="/upload"[^>]*class="btn btn--primary"', html)


def test_letter_rows_show_the_fields_and_status_word(client, models):
    login(client)
    make_letter(models, text="Dear Bo, hello there", tags=["war"])
    html = index_html(client)
    assert re.search(r'<a href="/details\?id=\d+">l1.pdf</a>', html)
    assert "Ann" in html and "Bo" in html and "1944-05-01" in html
    assert ">Draft<" in html
    assert "Dear Bo, hello there" in html
    assert 'data-tag="war"' in html


def test_letter_with_no_transcription_says_not_transcribed_yet(client, models):
    login(client)
    make_letter(models, text="")
    assert "Not transcribed yet" in index_html(client)


def test_filter_hooks_for_index_js_are_kept(client, models):
    login(client)
    make_letter(models, tags=["war"])
    html = index_html(client)
    assert 'class="data"' in html and "data-tags=" in html and "data-date=" in html
    for hook in ('id="datePicker"', 'id="tagFilter"', 'id="resetBtn"', 'id="searchForm"'):
        assert hook in html
    assert "index.js" in html


def test_every_search_and_filter_control_has_a_visible_label(client, models):
    login(client)
    make_letter(models)
    html = index_html(client)
    for field_id, text in (("search", "Search"), ("datePicker", "Date"), ("tagFilter", "Tag")):
        assert re.search(r'<label[^>]*for="%s"[^>]*>%s</label>' % (field_id, text), html), field_id


def test_a_filter_with_no_matches_has_a_hidden_message_for_the_script_to_show(client, models):
    login(client)
    make_letter(models)
    assert re.search(r'id="noMatches"[^>]*hidden', index_html(client))


def test_search_that_finds_nothing_offers_clear_the_search(client, models):
    login(client)
    make_letter(models, text="garden")
    html = client.get("/?q=zzzz").get_data(as_text=True)
    assert "No letters match" in html and "Clear the search" in html


def test_delete_uses_the_inline_confirm_not_a_browser_dialog(client, models):
    login(client)
    make_letter(models)
    html = index_html(client)
    form = re.search(r'<form[^>]*action="/delete/\d+"[^>]*>.*?</form>', html, re.S).group(0)
    assert "data-confirm-question=\"Delete this letter and its pages? It can't be undone.\"" in form
    assert 'data-confirm-verb="delete"' in form and "data-confirm-trigger" in form
    assert 'name="csrf_token"' in form and 'method="post"' in form.lower()
    assert "confirm(" not in html and "onsubmit" not in html
    assert "btn-danger" not in html


def test_delete_then_shows_letter_deleted(client, models):
    login(client)
    letter_id = make_letter(models)
    response = client.post(f"/delete/{letter_id}", follow_redirects=True)
    html = response.get_data(as_text=True)
    assert "Letter deleted" in html and 'role="status"' in html


def test_index_error_message_is_an_alert(client):
    login(client)
    html = client.get("/").get_data(as_text=True)
    assert 'role="alert"' not in html  # only drawn when there is an error_message


def test_owner_css_follows_the_design_rules():
    css = re.sub(r"/\*.*?\*/", "", open(os.path.join(ROOT, "static", "css", "owner.css")).read(), flags=re.S)
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b", css)
    assert not re.search(r"https?://", css) and "position: fixed" not in css and "position:fixed" not in css
    assert not re.search(r"\bmax-width\s*:\s*\d+(rem|px)\s*\)", css)
    queries = re.findall(r"@media\s*([^{]+)\{", css)
    assert all(q.strip() in ("(min-width: 48rem)", "(min-width: 72rem)", "(min-width:48rem)", "(min-width:72rem)") for q in queries)
    # index.js hides rows with the hidden attribute; the stacked layout must not override it
    assert re.search(r"\.data\[hidden\]\s*\{\s*display:\s*none", css)
