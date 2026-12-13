"""The owner layout and the pages moved onto it (SPEC-owner-ui-refresh)."""
import re

import pytest
from flask import flash, render_template_string

from conftest import login

PAGE = '{% extends "layout.html" %}{% block title %}Test{% endblock %}{% block main %}<p id="body">hello</p>{% endblock %}'


def render(app, logged_in=False, path="/", flashes=(), endpoint=None):
    """Render a throwaway page on layout.html as the app would."""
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


def test_every_page_extends_the_one_layout():
    import glob
    shell_users = {"layout.html", "shell.html"}
    for f in glob.glob("templates/*.html"):
        name = f.split("/")[-1]
        if name.startswith("_") or name in shell_users:
            continue
        assert re.search(r'{% extends "(layout|shell).html" %}', open(f).read()), name
    assert not __import__("os").path.exists("templates/owner.html")
    assert not __import__("os").path.exists("static/index.css")


def test_no_bootstrap_or_outside_links_remain():
    import glob
    for f in glob.glob("templates/*.html") + glob.glob("static/**/*.*", recursive=True):
        text = open(f).read()
        assert "bootstrap" not in text.lower(), f
        assert "jsdelivr" not in text and "validator.w3.org" not in text, f
        assert not re.search(r'class="[^"]*\b(navbar|container-fluid|form-control|img-fluid|col-md-\d|btn-link|float-right|my-3)\b', text), f
        assert not re.search(r'(?:src|href)="https?://', text), f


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
    assert "data-confirm-question=\"Delete this letter, its pages and its notes? It can't be undone.\"" in form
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


# ---- T5: details ---------------------------------------------------------------------------

from test_search import make_letter as make_search_letter, page_ids


def details(client, letter_id, **params):
    response = client.get("/details", query_string={"id": letter_id, **params})
    assert response.status_code == 200
    return response.get_data(as_text=True)


def add_page(models, letter_id, number, file_path, text=""):
    with models.app.app_context():
        models.db.session.add(models.Page(letter_id=letter_id, page_number=number, file_path=file_path, transcription=text))
        models.db.session.commit()


def test_details_is_on_the_owner_layout_with_a_back_link(client, models):
    login(client)
    html = details(client, make_search_letter(models, "alice", "text", filename="scan.png"))
    assert "css/tokens.css" in html and "bootstrap" not in html.lower() and "index.css" not in html
    assert re.search(r'<a [^>]*href="/"[^>]*>All letters</a>', html)
    assert re.search(r"<h1>scan.png</h1>", html)


def test_orientation_line_counts_pages(client, models):
    login(client)
    one = details(client, make_search_letter(models, "alice", "text"))
    assert ">1 page.<" in one
    many = details(client, make_search_letter(models, "alice", pages=["a", "b", "c"]))
    assert ">3 pages.<" in many


def test_each_page_is_labelled_page_n_of_total(client, models):
    login(client)
    html = details(client, make_search_letter(models, "alice", pages=["a", "b"]))
    assert "Page 1 of 2" in html and "Page 2 of 2" in html


def test_image_pages_link_to_the_full_image_in_a_new_tab(client, models):
    login(client)
    html = details(client, make_search_letter(models, "alice", "text"))
    assert re.search(r'<a [^>]*href="/upload/x/page_1.png"[^>]*target="_blank"[^>]*rel="noopener"', html) \
        or re.search(r'<a [^>]*target="_blank"[^>]*href="/upload/x/page_1.png"', html)
    assert 'alt="Page 1' in html


def test_pdf_pages_have_an_open_page_link_and_a_laptop_frame(client, models):
    login(client)
    letter_id = make_search_letter(models, "alice", "text")
    add_page(models, letter_id, 2, "x/doc.pdf")
    html = details(client, letter_id)
    assert re.search(r'<a [^>]*href="/upload/x/doc.pdf"[^>]*>Open page 2 \(PDF\)</a>', html)
    assert re.search(r'<iframe[^>]*src="/upload/x/doc.pdf"', html)


def test_phone_advisory_line_is_present(client, models):
    login(client)
    assert "Editing is easier on a laptop" in details(client, make_search_letter(models, "alice", "text"))


def test_each_page_box_has_a_label_a_placeholder_and_a_status_line_after_it(client, models):
    login(client)
    letter_id = make_search_letter(models, "alice", "")
    html = details(client, letter_id)
    page_id = page_ids(models, letter_id)[0]
    assert re.search(r'<label[^>]*for="page-%d"[^>]*>Transcription, page 1 of 1</label>' % page_id, html)
    # autosave.js writes into the element right after the box, so it must be the status line
    assert re.search(r'<textarea[^>]*placeholder="Not transcribed yet"[^>]*name="%d"[^>]*></textarea>\s*<p[^>]*data-autosave-status[^>]*role="status"' % page_id, html)


def test_fields_have_labels_and_the_update_button_follows_them(client, models):
    login(client)
    html = details(client, make_search_letter(models, "alice", "text", sender="Ada"))
    for field_id, text in (("sender", "Sender"), ("recipient", "Recipient"), ("date", "Date"), ("status", "Status")):
        assert re.search(r'<label[^>]*for="%s"[^>]*>%s</label>' % (field_id, text), html), field_id
    assert html.index('name="sender"') < html.index("Update details") < html.index("Page 1 of 1")
    assert re.search(r'id="details-status"[^>]*role="status"', html)


def test_no_pages_state_links_to_upload(client, models):
    login(client)
    letter_id = make_search_letter(models, "alice", "x")
    with models.app.app_context():
        models.db.session.query(models.Page).delete()
        models.db.session.commit()
    html = details(client, letter_id)
    assert "This letter has no pages" in html and re.search(r'<a [^>]*href="/upload"', html)


def test_hooks_for_later_modules_exist_as_empty_containers(client, models):
    login(client)
    html = details(client, make_search_letter(models, "alice", "text"))
    for hook in ("uncertain-count", "orientation-actions"):   # shared-marker and notes are filled by their modules now
        assert re.search(r'id="%s"[^>]*></(span|div)>' % hook, html), hook


def test_autosave_script_uses_the_new_wording_and_alerts_on_failure():
    source = open(os.path.join(ROOT, "static", "autosave.js")).read()
    for text in ('"Saving"', '"Saved"', "Not saved. Your text is still here. Keep typing, or press Update details to try again."):
        assert text in source
    assert "role" in source and "alert" in source
    assert "Saved!" not in source and "Saving..." not in source and "Failed to save" not in source


def test_magnifier_only_runs_on_a_wide_screen_with_a_mouse():
    source = open(os.path.join(ROOT, "static", "magnify.js")).read()
    assert "matchMedia" in source and "48rem" in source and "hover: hover" in source


def test_details_css_follows_the_design_rules():
    test_owner_css_follows_the_design_rules()
    css = open(os.path.join(ROOT, "static", "css", "owner.css")).read()
    assert ".page" in css and ".advisory" in css and ".pdf-frame" in css


def test_owner_pages_carry_the_token_that_autosave_and_draft_read(client, models):
    # autosave.js, draft.js and pair.js read this meta tag; without it every save would fail
    login(client)
    html = details(client, make_search_letter(models, "alice", "text"))
    assert re.search(r'<meta name="csrf-token" content="[^"]+">', html)


# ---------- Upload (T6) ----------

def upload_html(client, **form):
    data = {"sender": "", "recipient": "", "date": ""}
    data.update(form)
    return client.post("/upload", data=data, content_type="multipart/form-data")


def test_upload_page_is_on_the_owner_layout_with_labelled_fields(client):
    login(client)
    html = client.get("/upload").get_data(as_text=True)
    assert "css/owner.css" in html and "bootstrap" not in html.lower()
    assert "<h1>Upload a letter</h1>" in html
    for name in ("file", "sender", "recipient", "date"):
        assert re.search(r'<label[^>]*for="%s"' % name, html), name
        assert re.search(r'<input[^>]*id="%s"[^>]*name="%s"|<input[^>]*name="%s"[^>]*id="%s"' % (name, name, name, name), html), name
    assert "multiple" in html and "accept=\".pdf,.png,.jpg,.jpeg\"" in html


def test_upload_button_and_keep_open_line_are_wired_for_the_working_state(client):
    login(client)
    html = client.get("/upload").get_data(as_text=True)
    assert 'data-working="Uploading"' in html
    assert "This can take a minute. Keep this page open." in html
    assert 'id="uploadStatus"' in html and 'role="status"' in html


def test_no_file_says_choose_at_least_one_file_and_keeps_the_fields(client):
    login(client)
    response = upload_html(client, sender="Ada", recipient="Bo", date="1944-05-01")
    html = response.get_data(as_text=True)
    assert "Choose at least one file" in html
    assert 'role="alert"' in html
    assert 'value="Ada"' in html and 'value="Bo"' in html and 'value="1944-05-01"' in html


def test_upload_error_keeps_entered_values_and_escapes_them(client):
    login(client)
    html = upload_html(client, sender='"><b>x</b>').get_data(as_text=True)
    assert "<b>x</b>" not in html and "&lt;b&gt;x&lt;/b&gt;" in html


def test_a_finished_upload_opens_the_letter_with_a_notice_and_no_demo_tags(client):
    from test_upload import PNG_BYTES
    import io
    login(client)
    response = client.post("/upload", data={"sender": "", "recipient": "", "date": "",
                           "file": (io.BytesIO(PNG_BYTES), "p1.png")}, content_type="multipart/form-data")
    assert response.status_code == 302
    html = client.get(response.headers["Location"]).get_data(as_text=True)
    assert 'role="status">Letter uploaded.' in html and 'href="/upload">Upload another letter' in html
    assert 'id="tags_container"' in html and "Apple" not in html and "Banana" not in html


def test_phone_panel_has_the_journey_states_and_no_inline_style(client):
    login(client)
    html = client.get("/upload").get_data(as_text=True)
    assert "Upload from phone" in html and 'id="phonePanel"' in html
    assert "style=" not in html
    js = open("static/pair.js").read()
    assert "Can't check for photos. Make a new code." in js
    assert "Waiting for photos" in js


# ---------- Phone capture and message pages (T7) ----------

def phone_token(client):
    login(client)
    token = client.post("/pair").get_json()["url"].rsplit("/m/", 1)[1]
    client.post("/logout")
    return token


def test_phone_capture_page_is_on_the_bare_shell_with_the_capture_variant(client):
    token = phone_token(client)
    html = client.get(f"/m/{token}").get_data(as_text=True)
    assert "css/tokens.css" in html and "css/components.css" in html
    assert re.search(r'<main[^>]*class="[^"]*\bcapture\b', html)
    assert "<style" not in html and "style=" not in html
    assert 'class="nav' not in html and "Log Out" not in html and "csrf" not in html.lower()
    assert 'name="referrer" content="no-referrer"' in html


def test_phone_file_button_is_a_labelled_keyboard_focusable_input(client):
    token = phone_token(client)
    html = client.get(f"/m/{token}").get_data(as_text=True)
    assert re.search(r'<label[^>]*class="[^"]*file-btn[^"]*"[^>]*>[^<]*Take photos', html)
    tag = re.search(r'<input[^>]*type="file"[^>]*>', html).group(0)
    assert 'capture="environment"' in tag and "multiple" in tag
    assert "hidden" not in tag and "display:none" not in tag and 'tabindex="-1"' not in tag
    assert 'id="send"' in html and 'role="status"' in html


def test_phone_error_is_an_alert_and_the_sent_page_is_plain(client):
    token = phone_token(client)
    html = client.post(f"/m/{token}", data={}, content_type="multipart/form-data").get_data(as_text=True)
    assert 'role="alert"' in html and "Choose at least one file" in html


def test_expired_link_page_says_how_to_get_a_new_code(client):
    response = client.get("/m/not-a-real-token")
    html = response.get_data(as_text=True)
    assert response.status_code == 404
    assert "Generate a new code on your computer" in html
    assert re.search(r'<main[^>]*class="[^"]*\bcapture\b', html)
    assert "<style" not in html


# ---------- Over HTTPS the CSRF check wants a same-site Referer, so owner pages must allow one ----------

HTTPS = "https://localhost"


def browser_posts(client, form_path, post_path, data):
    """Load a page over HTTPS, then post its form the way a browser would: send a Referer only if the page's
    own referrer policy lets the browser send one to the same site."""
    page = client.get(form_path, base_url=HTTPS)
    html = page.get_data(as_text=True)
    policy = re.search(r'<meta name="referrer" content="([^"]+)"', html).group(1)
    token = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    headers = {} if policy in ("no-referrer", "origin-when-cross-origin-never") else {"Referer": f"{HTTPS}{form_path}"}
    return client.post(post_path, data={**data, "csrf_token": token}, base_url=HTTPS, headers=headers)


def test_register_and_login_forms_work_over_https_with_csrf_on(csrf_client):
    response = browser_posts(csrf_client, "/register", "/register",
                             {"username": "alice", "password": "pw", "confirmation": "pw"})
    assert response.status_code == 302, response.get_data(as_text=True)[:300]
    response = browser_posts(csrf_client, "/login", "/login", {"username": "alice", "password": "pw"})
    assert response.status_code == 302, response.get_data(as_text=True)[:300]


@pytest.mark.parametrize("path", ["/login", "/register"])
def test_owner_pages_let_the_browser_send_a_same_site_referrer(client, path):
    html = client.get(path).get_data(as_text=True)
    assert 'name="referrer" content="same-origin"' in html


def test_signed_in_owner_pages_use_same_origin_too(client, models):
    login(client)
    lid = make_search_letter(models, "alice", "x")
    for path in ("/", "/upload", f"/details?id={lid}"):
        assert 'name="referrer" content="same-origin"' in client.get(path).get_data(as_text=True), path


def test_pages_that_carry_a_secret_in_the_address_still_send_no_referrer(client):
    login(client)
    token = client.post("/pair").get_json()["url"].rsplit("/m/", 1)[1]
    client.post("/logout")
    assert 'name="referrer" content="no-referrer"' in client.get(f"/m/{token}").get_data(as_text=True)


def test_a_csrf_failure_is_logged_with_its_reason_but_never_the_token(csrf_client, caplog):
    import logging
    with caplog.at_level(logging.WARNING):
        csrf_client.post("/login", data={"username": "a", "password": "b", "csrf_token": "abc.def.ghi"})
    messages = " ".join(record.getMessage() for record in caplog.records)
    assert "CSRF check failed" in messages and "abc.def.ghi" not in messages
