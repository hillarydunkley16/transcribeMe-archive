"""Notes on a letter (SPEC-letter-notes.md): validation, the table, order and the cascade."""
import pytest

from conftest import login
from test_search import make_letter


@pytest.fixture
def notes(app):
    import notes as module
    return module


@pytest.fixture
def sharing(app):
    import sharing as module
    return module


def made(models, **kwargs):
    return make_letter(models, kwargs.pop("owner", "alice"), **kwargs)


def letter_obj(models, letter_id):
    return models.db.session.get(models.Letter, letter_id)


# ---------- validate: limits and the exact words ----------

NAME_EMPTY = "Add your name so people know who wrote this."
NOTE_EMPTY = "Write a note to add it."


def test_a_good_note_has_no_errors_and_is_trimmed(notes):
    assert notes.validate("  Ada  ", "  Hello there.  ") == ("Ada", "Hello there.", {})


@pytest.mark.parametrize("name", ["", "   ", "\n\t", None])
def test_an_empty_name_is_refused_with_the_journey_words(notes, name):
    _, _, errors = notes.validate(name, "A note")
    assert errors == {"name": NAME_EMPTY}


@pytest.mark.parametrize("text", ["", "   ", "\n\n", None])
def test_an_empty_note_is_refused_with_the_journey_words(notes, text):
    _, _, errors = notes.validate("Ada", text)
    assert errors == {"text": NOTE_EMPTY}


def test_both_empty_reports_both_fields(notes):
    assert notes.validate("", "")[2] == {"name": NAME_EMPTY, "text": NOTE_EMPTY}


def test_a_note_of_exactly_1000_characters_is_fine_and_1001_is_not(notes):
    assert notes.validate("Ada", "x" * 1000)[2] == {}
    _, _, errors = notes.validate("Ada", "x" * 1001)
    assert errors == {"text": "This note is 1,001 characters. The limit is 1,000, so 1 need to go."}


def test_the_too_long_message_counts_what_is_over(notes):
    errors = notes.validate("Ada", "x" * 1500)[2]
    assert errors["text"] == "This note is 1,500 characters. The limit is 1,000, so 500 need to go."


def test_characters_are_counted_not_bytes(notes):
    assert notes.validate("Ada", "é" * 1000)[2] == {}          # 2,000 bytes, 1,000 characters
    assert notes.validate("Ada", "日" * 1000)[2] == {}
    assert notes.validate("Ada", "😀" * 1000)[2] == {}
    assert "text" in notes.validate("Ada", "😀" * 1001)[2]


def test_trailing_spaces_do_not_count_toward_the_limit(notes):
    assert notes.validate("Ada", "x" * 1000 + "   \n")[2] == {}


def test_a_name_of_80_characters_is_fine_and_81_is_not(notes):
    assert notes.validate("n" * 80, "A note")[2] == {}
    assert notes.validate("n" * 81, "A note")[2] == {"name": "Names can be up to 80 characters."}


def test_line_breaks_inside_a_note_are_kept_and_windows_ones_are_made_plain(notes):
    _, text, _ = notes.validate("Ada", "One\r\nTwo\n\nThree")
    assert text == "One\nTwo\n\nThree"


def test_a_name_with_a_line_break_in_it_becomes_one_line(notes):
    name, _, _ = notes.validate("Ada\nLovelace", "A note")
    assert "\n" not in name and name == "Ada Lovelace"


# ---------- the table, order and removal ----------

def test_add_note_saves_name_text_and_time_and_list_is_oldest_first(client, models, notes):
    login(client)
    lid = made(models)
    with models.app.app_context():
        letter = letter_obj(models, lid)
        notes.add_note(letter, "Ada", "First", now=1000)
        notes.add_note(letter, "Bo", "Second", now=1000)      # same second: the one added first stays first
        notes.add_note(letter, "Cy", "Third", now=900)         # an older timestamp sorts earlier
        shown = notes.list_notes(letter)
        assert [(n.author_name, n.text) for n in shown] == [("Cy", "Third"), ("Ada", "First"), ("Bo", "Second")]
        assert shown[1].created_at == 1000 and shown[1].letter_id == lid


def test_add_note_uses_the_clock_when_no_time_is_given(client, models, notes):
    import time
    login(client)
    lid = made(models)
    with models.app.app_context():
        note = notes.add_note(letter_obj(models, lid), "Ada", "Hi")
        assert abs(note.created_at - int(time.time())) < 5


def test_a_letter_with_no_notes_lists_nothing(client, models, notes):
    login(client)
    lid = made(models)
    with models.app.app_context():
        assert notes.list_notes(letter_obj(models, lid)) == []


def test_remove_note_removes_only_that_note(client, models, notes):
    login(client)
    lid = made(models)
    with models.app.app_context():
        letter = letter_obj(models, lid)
        keep = notes.add_note(letter, "Ada", "Keep me")
        drop = notes.add_note(letter, "Bo", "Drop me")
        notes.remove_note(drop)
        assert [n.id for n in notes.list_notes(letter)] == [keep.id]


def test_notes_belong_to_their_own_letter(client, models, notes):
    login(client)
    one, two = made(models, filename="a.png"), made(models, filename="b.png")
    with models.app.app_context():
        notes.add_note(letter_obj(models, one), "Ada", "On one")
        assert notes.list_notes(letter_obj(models, two)) == []


def test_text_is_stored_exactly_as_typed_with_no_html_changes(client, models, notes):
    login(client)
    lid = made(models)
    hostile = "<script>alert('x')</script> & \"quotes\" <b>bold</b>"
    with models.app.app_context():
        note = notes.add_note(letter_obj(models, lid), "<i>Ada</i>", hostile)
        assert note.text == hostile and note.author_name == "<i>Ada</i>"


# ---------- cascade, and turning a link off ----------

def test_deleting_a_letter_deletes_its_notes(client, models, notes):
    login(client)
    lid = made(models)
    with models.app.app_context():
        notes.add_note(letter_obj(models, lid), "Ada", "Hello")
        for page in models.Page.query.filter_by(letter_id=lid):    # as the delete route does; pages have no cascade
            models.db.session.delete(page)
        models.db.session.delete(letter_obj(models, lid))
        models.db.session.commit()
        assert models.Note.query.count() == 0


def test_deleting_a_letter_through_the_owner_route_deletes_its_notes(client, models, notes):
    login(client)
    lid = made(models)
    with models.app.app_context():
        notes.add_note(letter_obj(models, lid), "Ada", "Hello")
    assert client.post(f"/delete/{lid}").status_code == 302
    with models.app.app_context():
        assert models.Note.query.count() == 0


def test_turning_the_link_off_keeps_the_notes(client, models, notes, sharing):
    login(client)
    lid = made(models)
    with models.app.app_context():
        letter = letter_obj(models, lid)
        sharing.create_link(letter)
        notes.add_note(letter, "Ada", "Hello")
        sharing.turn_off(letter)
        assert [n.text for n in notes.list_notes(letter)] == ["Hello"]


def test_creating_a_new_link_keeps_the_notes(client, models, notes, sharing):
    login(client)
    lid = made(models)
    with models.app.app_context():
        letter = letter_obj(models, lid)
        sharing.create_link(letter)
        notes.add_note(letter, "Ada", "Hello")
        sharing.create_link(letter)
        assert len(notes.list_notes(letter)) == 1


def test_init_db_creates_the_notes_table(app, models):
    from sqlalchemy import inspect
    from schema import init_db
    with models.app.app_context():
        init_db()
        assert "notes" in inspect(models.db.engine).get_table_names()


# ---------- T2: the owner's notes on the details page ----------

import os
import re

from sqlalchemy.exc import SQLAlchemyError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def details_html(client, lid, **kwargs):
    response = client.get(f"/details?id={lid}", **kwargs)
    assert response.status_code == 200
    return response.get_data(as_text=True)


def notes_section(html):
    return re.search(r'<section[^>]*id="notes".*?</section>', html, re.S).group(0)


def add(models, notes, lid, name, text, now=None):
    with models.app.app_context():
        return notes.add_note(letter_obj(models, lid), name, text, now=now).id


def csrf_in(html):
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def sign_in_with_csrf(csrf_client, username="alice"):
    page = csrf_client.get("/register").get_data(as_text=True)
    csrf_client.post("/register", data={"username": username, "password": "pw", "confirmation": "pw", "csrf_token": csrf_in(page)})
    page = csrf_client.get("/login").get_data(as_text=True)
    csrf_client.post("/login", data={"username": username, "password": "pw", "csrf_token": csrf_in(page)})


def test_details_has_a_notes_section_after_the_form_and_not_inside_it(client, models):
    login(client)
    lid = made(models)
    html = details_html(client, lid)
    assert html.index("</form>", html.index('class="details-form')) < html.index('id="notes"')
    section = notes_section(html)
    assert re.search(r'<h2[^>]*id="notes-heading"[^>]*tabindex="-1"[^>]*>Notes</h2>', section)
    assert "Notes are visible to anyone who has this letter&#39;s link. Names aren&#39;t checked." in section \
        or "Notes are visible to anyone who has this letter's link. Names aren't checked." in section


def test_an_owner_with_no_pages_still_sees_the_notes_section(client, models):
    login(client)
    lid = made(models)
    with models.app.app_context():
        for page in models.Page.query.filter_by(letter_id=lid):
            models.db.session.delete(page)
        models.db.session.commit()
    assert 'id="notes-heading"' in details_html(client, lid)


def test_empty_state_and_the_form_for_the_owner(client, models):
    login(client)
    section = notes_section(details_html(client, made(models)))
    assert "No notes yet. Notes from people with the link appear here." in section
    assert re.search(r'<label[^>]*for="note-text"[^>]*>Add a note</label>', section)
    assert re.search(r'<textarea[^>]*id="note-text"[^>]*name="text"', section)
    assert re.search(r'<button[^>]*type="submit"[^>]*>Add note</button>', section)
    assert "Posting as alice." in section
    assert 'name="name"' not in section and "Not you?" not in section and "Your name" not in section
    assert 'name="csrf_token"' in section


def test_the_note_form_is_not_part_of_the_autosaving_letter_form(client, models):
    login(client)
    html = details_html(client, made(models))
    assert re.search(r'<form[^>]*action="/details/\d+/notes"', html)
    assert 'name="id"' not in notes_section(html)       # autosave finds the letter by [name="id"]


def test_autosave_only_watches_the_letter_form_not_the_note_box():
    source = open(os.path.join(ROOT, "static", "autosave.js")).read()
    assert 'querySelectorAll(".details-form textarea")' in source
    assert 'querySelectorAll("textarea")' not in source


def test_the_orientation_line_has_a_jump_to_notes_link(client, models):
    login(client)
    html = details_html(client, made(models))
    assert re.search(r'id="orientation".*?<a href="#notes">Jump to notes</a>', html, re.S)


def test_notes_are_listed_oldest_first_with_name_and_date_and_a_remove_control(client, models, notes):
    login(client)
    lid = made(models)
    add(models, notes, lid, "Bo", "Second note", now=1796000000)   # Nov 30, 2026
    add(models, notes, lid, "Ada", "First note", now=1790000000)
    section = notes_section(details_html(client, lid))
    assert section.index("First note") < section.index("Second note")
    assert "Ada, Sep 21, 2026" in section and "Bo, Nov 30, 2026" in section
    assert "No notes yet" not in section
    assert len(re.findall(r'action="/notes/\d+/delete"', section)) == 2
    form = re.search(r'<form[^>]*action="/notes/\d+/delete"[^>]*>', section).group(0)
    assert "Remove this note? It will disappear for everyone with the link and can&#39;t be undone." in form \
        or "Remove this note? It will disappear for everyone with the link and can't be undone." in form
    assert 'data-confirm-verb="remove"' in form and 'data-confirm-working="Removing"' in form
    assert re.search(r"<button[^>]*data-confirm-trigger[^>]*>Remove</button>", section)


def test_hostile_text_and_names_come_out_as_plain_text(client, models, notes):
    login(client)
    lid = made(models)
    add(models, notes, lid, "<img src=x onerror=alert(1)>", "<script>alert('x')</script> https://example.com **bold**")
    section = notes_section(details_html(client, lid))
    assert "<script>alert" not in section and "<img src=x" not in section
    assert "&lt;script&gt;alert(" in section and "&lt;img src=x onerror=alert(1)&gt;" in section
    assert "<a href=\"https://example.com" not in section and "<strong>" not in section


def test_skip_link_appears_only_with_more_than_five_notes(client, models, notes):
    login(client)
    lid = made(models)
    for n in range(5):
        add(models, notes, lid, "Ada", f"Note {n}")
    assert "Skip to add a note" not in notes_section(details_html(client, lid))
    add(models, notes, lid, "Ada", "Note 6")
    section = notes_section(details_html(client, lid))
    assert '<a href="#note-text">Skip to add a note</a>' in section


# ----- posting as the owner -----

def post_note(client, lid, text="A note", **extra):
    return client.post(f"/details/{lid}/notes", data={"text": text, **extra})


def test_the_owner_route_needs_a_login(client, models):
    login(client)
    lid = made(models)
    client.post("/logout")
    assert post_note(client, lid).status_code == 302
    with models.app.app_context():
        assert models.Note.query.count() == 0


def test_another_owners_letter_is_a_404_and_saves_nothing(client, models):
    login(client, "alice")
    lid = made(models)
    client.post("/logout")
    login(client, "bob")
    assert post_note(client, lid).status_code == 404
    assert post_note(client, 999999).status_code == 404
    with models.app.app_context():
        assert models.Note.query.count() == 0


def test_the_owner_post_needs_a_csrf_token(csrf_client, models):
    sign_in_with_csrf(csrf_client)
    lid = made(models)
    assert csrf_client.post(f"/details/{lid}/notes", data={"text": "Hi"}).status_code == 400
    page = csrf_client.get(f"/details?id={lid}").get_data(as_text=True)
    ok = csrf_client.post(f"/details/{lid}/notes", data={"text": "Hi", "csrf_token": csrf_in(notes_section(page))})
    assert ok.status_code == 303
    with models.app.app_context():
        assert models.Note.query.count() == 1


def test_a_valid_post_saves_under_the_username_and_redirects_to_the_notes(client, models, notes):
    login(client)
    lid = made(models)
    response = post_note(client, lid, "  Welcome home.  ", name="Mallory")        # a name field is ignored
    assert response.status_code == 303 and response.headers["Location"].endswith(f"/details?id={lid}#notes")
    with models.app.app_context():
        saved = notes.list_notes(letter_obj(models, lid))
        assert [(n.author_name, n.text) for n in saved] == [("alice", "Welcome home.")]
    html = details_html(client, lid)
    assert re.search(r'<p[^>]*role="status"[^>]*>Note added\.</p>', notes_section(html))
    assert "Welcome home." in notes_section(html)
    assert "Note added." not in details_html(client, lid)          # said once, not on every visit


def test_the_note_added_message_is_not_also_drawn_at_the_top_of_the_page(client, models):
    login(client)
    lid = made(models)
    post_note(client, lid)
    html = details_html(client, lid)
    assert html.count("Note added.") == 1 and html.index("Note added.") > html.index('id="notes"')


def test_line_breaks_in_a_note_are_kept(client, models, notes):
    login(client)
    lid = made(models)
    post_note(client, lid, "One\r\nTwo")
    with models.app.app_context():
        assert notes.list_notes(letter_obj(models, lid))[0].text == "One\nTwo"


@pytest.mark.parametrize("text", ["", "   "])
def test_an_empty_note_is_refused_with_the_words_and_the_page_comes_back(client, models, text):
    login(client)
    lid = made(models)
    response = post_note(client, lid, text)
    assert response.status_code == 400
    section = notes_section(response.get_data(as_text=True))
    assert re.search(r'<p[^>]*class="field__error"[^>]*id="note-text-error"[^>]*>Write a note to add it\.</p>', section)
    assert re.search(r'<textarea[^>]*aria-describedby="note-text-error"', section) and "autofocus" in section
    with models.app.app_context():
        assert models.Note.query.count() == 0


def test_a_note_that_is_too_long_is_refused_and_keeps_the_typed_text(client, models):
    login(client)
    lid = made(models)
    typed = "word " * 250                                      # 1,250 characters
    response = post_note(client, lid, typed)
    assert response.status_code == 400
    html = response.get_data(as_text=True)
    assert "This note is 1,249 characters. The limit is 1,000, so 249 need to go." in html
    assert typed.strip() in notes_section(html)
    with models.app.app_context():
        assert models.Note.query.count() == 0


def test_a_failed_save_says_so_keeps_the_text_and_saves_nothing(client, models, notes, monkeypatch):
    login(client)
    lid = made(models)

    def boom(*args, **kwargs):
        raise SQLAlchemyError("down")
    monkeypatch.setattr(notes, "add_note", boom)
    response = post_note(client, lid, "Please keep me")
    assert response.status_code == 500
    section = notes_section(response.get_data(as_text=True))
    assert re.search(r'<p[^>]*role="alert"[^>]*>Not saved\. Your note didn(?:&#39;|\')t go through\. What you typed is still here\. Try again in a moment\.</p>', section)
    assert "Please keep me" in section


# ----- removing a note -----

def test_remove_needs_a_login(client, models, notes):
    login(client)
    lid = made(models)
    nid = add(models, notes, lid, "Ada", "Hello")
    client.post("/logout")
    assert client.post(f"/notes/{nid}/delete").status_code == 302
    with models.app.app_context():
        assert models.Note.query.count() == 1


def test_someone_elses_note_and_a_missing_note_are_404(client, models, notes):
    login(client, "alice")
    lid = made(models)
    nid = add(models, notes, lid, "Ada", "Hello")
    client.post("/logout")
    login(client, "bob")
    assert client.post(f"/notes/{nid}/delete").status_code == 404
    assert client.post("/notes/999999/delete").status_code == 404
    with models.app.app_context():
        assert models.Note.query.count() == 1


def test_remove_needs_a_csrf_token(csrf_client, models, notes):
    sign_in_with_csrf(csrf_client)
    lid = made(models)
    nid = add(models, notes, lid, "Ada", "Hello")
    assert csrf_client.post(f"/notes/{nid}/delete").status_code == 400
    page = csrf_client.get(f"/details?id={lid}").get_data(as_text=True)
    token = csrf_in(re.search(r'<form[^>]*action="/notes/\d+/delete".*?</form>', page, re.S).group(0))
    assert csrf_client.post(f"/notes/{nid}/delete", data={"csrf_token": token}).status_code == 303


def test_remove_removes_only_that_note_and_says_so(client, models, notes):
    login(client)
    lid = made(models)
    keep = add(models, notes, lid, "Ada", "Keep me")
    drop = add(models, notes, lid, "Bo", "Drop me")
    response = client.post(f"/notes/{drop}/delete")
    assert response.status_code == 303 and response.headers["Location"].endswith(f"/details?id={lid}#notes")
    section = notes_section(details_html(client, lid))
    assert "Keep me" in section and "Drop me" not in section
    with models.app.app_context():
        assert [n.id for n in notes.list_notes(letter_obj(models, lid))] == [keep]


def test_note_removed_is_announced_once_in_the_notes_section(client, models, notes):
    login(client)
    lid = made(models)
    nid = add(models, notes, lid, "Ada", "Hello")
    client.post(f"/notes/{nid}/delete")
    html = client.get(f"/details?id={lid}").get_data(as_text=True)
    assert re.search(r'<p[^>]*role="status"[^>]*>Note removed\.</p>', notes_section(html)) and html.count("Note removed.") == 1


def test_a_failed_remove_says_the_note_is_still_there(client, models, notes, monkeypatch):
    login(client)
    lid = made(models)
    nid = add(models, notes, lid, "Ada", "Hello")

    def boom(note):
        raise SQLAlchemyError("down")
    monkeypatch.setattr(notes, "remove_note", boom)
    response = client.post(f"/notes/{nid}/delete")
    assert response.status_code == 500
    section = notes_section(response.get_data(as_text=True))
    assert re.search(r'<p[^>]*role="alert"[^>]*>Not removed\. Couldn(?:&#39;|\')t remove this note\. It(?:&#39;|\')s still there\. Try again\.</p>', section)
    assert "Hello" in section
    with models.app.app_context():
        assert models.Note.query.count() == 1


def test_there_is_no_way_to_edit_a_note(app):
    for rule in app.url_map.iter_rules():
        if "note" in rule.rule:
            assert rule.methods - {"OPTIONS"} == {"POST"}, rule.rule
            assert not re.search(r"edit|update|change", rule.rule), rule.rule
    assert not [r for r in app.url_map.iter_rules() if "note" in r.rule and ({"PUT", "PATCH"} & r.methods)]


def test_a_removed_notes_letter_still_shows_other_notes_when_the_link_is_off(client, models, notes, sharing):
    login(client)
    lid = made(models)
    with models.app.app_context():
        sharing.create_link(letter_obj(models, lid))
        notes.add_note(letter_obj(models, lid), "Ada", "Still here")
        sharing.turn_off(letter_obj(models, lid))
    assert "Still here" in notes_section(details_html(client, lid))


# ----- the delete-letter wording -----

def index_html(client):
    return client.get("/").get_data(as_text=True)


def test_deleting_a_letter_now_says_it_deletes_the_notes_too(client, models, sharing):
    login(client)
    plain = made(models, filename="plain.png")
    shared = made(models, filename="shared.png")
    with models.app.app_context():
        sharing.create_link(letter_obj(models, shared))
    html = index_html(client)
    rows = {f: r for f in ("plain.png", "shared.png") for r in re.findall(r'<tr class="data".*?</tr>', html, re.S) if f'data-filename="{f}"' in r}
    assert "Delete this letter, its pages and its notes? It can&#39;t be undone." in rows["plain.png"] \
        or "Delete this letter, its pages and its notes? It can't be undone." in rows["plain.png"]
    assert "Its link will stop working." not in rows["plain.png"] and "Its link will stop working." in rows["shared.png"]


# ----- the script that moves focus to the heading -----

def test_the_details_page_loads_notes_js(client, models):
    login(client)
    assert "notes.js" in details_html(client, made(models))


# ---------- T3: the public note post ----------

BAD_TEXT = "It may have been typed wrong, or it may have been turned off. Ask the person who sent it to you for a new link."
STABLE_HEADERS = ("Content-Type", "X-Robots-Tag", "Referrer-Policy", "Cache-Control")


def shared(models, sharing, **kwargs):
    """A letter with a live link, owned by a user who is not signed in. Returns (letter id, token)."""
    with models.app.app_context():
        if not models.User.query.filter_by(username="alice").first():
            models.db.session.add(models.User(username="alice", hash="not-a-real-hash"))
            models.db.session.commit()
    lid = made(models, **kwargs)
    with models.app.app_context():
        return lid, sharing.create_link(letter_obj(models, lid))


def public_post(client, token, name="Aunt Martha", text="That is Joe on the left.", visitor="10.0.0.1", path=None):
    return client.post(path or f"/s/{token}/notes", data={"name": name, "text": text}, environ_overrides={"REMOTE_ADDR": visitor})


def count_notes(models):
    with models.app.app_context():
        return models.Note.query.count()


def test_a_relative_adds_a_note_with_no_account_and_no_csrf_token(csrf_client, models, sharing):
    _, token = shared(models, sharing)
    response = public_post(csrf_client, token)               # csrf_client: protection on, and no session at all
    assert response.status_code == 303
    assert response.headers["Location"].startswith(f"/s/{token}") and response.headers["Location"].endswith("#notes")
    assert count_notes(models) == 1


def test_the_note_is_saved_as_typed_under_the_typed_name_and_shows_at_the_end(client, models, sharing, notes):
    lid, token = shared(models, sharing)
    add(models, notes, lid, "Ada", "Earlier note", now=1000)
    public_post(client, token, name="  Aunt   Martha ", text="  The farm photo.  ")
    html = client.get(f"/s/{token}").get_data(as_text=True)
    section = notes_section(html)
    assert section.index("Earlier note") < section.index("The farm photo.")
    assert "Aunt Martha, " in section
    with models.app.app_context():
        assert [(n.author_name, n.text) for n in notes.list_notes(letter_obj(models, lid))][-1] == ("Aunt Martha", "The farm photo.")


def test_a_relative_can_type_any_name_even_the_owners(client, models, sharing, notes):
    lid, token = shared(models, sharing)
    public_post(client, token, name="alice")
    with models.app.app_context():
        assert notes.list_notes(letter_obj(models, lid))[0].author_name == "alice"


def test_the_post_sets_no_cookie_and_keeps_the_shared_page_headers(client, models, sharing):
    _, token = shared(models, sharing)
    response = public_post(client, token)
    assert response.headers.getlist("Set-Cookie") == []
    assert response.headers["X-Robots-Tag"] == "noindex, nofollow"
    assert response.headers["Referrer-Policy"] == "no-referrer" and response.headers["Cache-Control"] == "no-store"
    page = client.get(response.headers["Location"].split("#")[0])
    assert page.headers.getlist("Set-Cookie") == []


def test_note_added_is_shown_once_after_a_post_and_not_on_a_plain_visit(client, models, sharing):
    _, token = shared(models, sharing)
    location = public_post(client, token).headers["Location"].split("#")[0]
    after = client.get(location).get_data(as_text=True)
    assert re.search(r'<p[^>]*role="status"[^>]*>Note added\.</p>', notes_section(after))
    assert "Note added." not in client.get(f"/s/{token}").get_data(as_text=True)


def test_the_shared_page_has_the_relative_form_and_words(client, models, sharing):
    _, token = shared(models, sharing)
    section = notes_section(client.get(f"/s/{token}").get_data(as_text=True))
    assert re.search(r"Everyone with this link can see notes\. Names aren(?:&#39;|')t checked\.", section)
    assert re.search(r"No notes yet\. If you know something about this letter, such as who is in it or where it was written, you can add it below\.", section)
    assert re.search(r'<form[^>]*method="post"[^>]*action="/s/%s/notes"|<form[^>]*action="/s/%s/notes"[^>]*method="post"' % (token, token), section)
    assert re.search(r'<label[^>]*for="note-name"[^>]*>Your name</label>', section)
    assert re.search(r'<input[^>]*id="note-name"[^>]*name="name"', section)
    assert re.search(r"Shown beside your note\. It isn(?:&#39;|')t checked, and everyone with this link can see it\.", section)
    assert re.search(r'<label[^>]*for="note-text"[^>]*>Add a note</label>', section)
    assert re.search(r'<button[^>]*type="submit"[^>]*>Add note</button>', section)
    assert 'name="csrf_token"' not in section and "Posting as" not in section and "Remove" not in section


def test_relatives_never_see_remove_controls_on_existing_notes(client, models, sharing, notes):
    lid, token = shared(models, sharing)
    add(models, notes, lid, "Ada", "A note")
    section = notes_section(client.get(f"/s/{token}").get_data(as_text=True))
    assert "A note" in section and "/delete" not in section and "Remove" not in section


def test_hostile_notes_come_out_as_plain_text_on_the_shared_page(client, models, sharing):
    _, token = shared(models, sharing)
    public_post(client, token, name="<img src=x onerror=alert(1)>", text="<script>alert(1)</script> https://example.com")
    section = notes_section(client.get(f"/s/{token}").get_data(as_text=True))
    assert "<script>alert" not in section and "<img src=x" not in section and "&lt;script&gt;" in section
    assert 'href="https://example.com' not in section


# ----- when the note is not good -----

def test_an_empty_note_and_name_come_back_with_messages_text_kept_and_nothing_saved(client, models, sharing):
    _, token = shared(models, sharing)
    response = public_post(client, token, name="", text="   ")
    assert response.status_code == 400
    section = notes_section(response.get_data(as_text=True))
    assert re.search(r'<p[^>]*id="note-name-error"[^>]*>Add your name so people know who wrote this\.</p>', section)
    assert re.search(r'<p[^>]*id="note-text-error"[^>]*>Write a note to add it\.</p>', section)
    assert re.search(r'<input[^>]*id="note-name"[^>]*autofocus|<input[^>]*autofocus[^>]*id="note-name"', section)
    assert section.count("autofocus") == 1                       # only the first bad field
    assert count_notes(models) == 0


def test_only_the_bad_field_is_flagged_and_focused(client, models, sharing):
    _, token = shared(models, sharing)
    response = public_post(client, token, name="Ada", text="")
    section = notes_section(response.get_data(as_text=True))
    assert "note-name-error" not in section and "note-text-error" in section
    assert re.search(r'<textarea[^>]*autofocus', section)
    assert 'value="Ada"' in section                                # the good field keeps its value


def test_a_too_long_note_keeps_the_typed_text_and_says_how_much_to_cut(client, models, sharing):
    _, token = shared(models, sharing)
    typed = "word " * 250
    response = public_post(client, token, text=typed)
    assert response.status_code == 400
    html = response.get_data(as_text=True)
    assert "This note is 1,249 characters. The limit is 1,000, so 249 need to go." in html
    assert typed.strip() in notes_section(html) and 'value="Aunt Martha"' in notes_section(html)
    assert count_notes(models) == 0


def test_a_failed_save_keeps_everything_typed_and_says_so(client, models, sharing, notes, monkeypatch):
    _, token = shared(models, sharing)

    def boom(*args, **kwargs):
        raise SQLAlchemyError("down")
    monkeypatch.setattr(notes, "add_note", boom)
    response = public_post(client, token, text="Please keep me")
    assert response.status_code == 500
    section = notes_section(response.get_data(as_text=True))
    assert re.search(r'<p[^>]*role="alert"[^>]*>Not saved\. Your note didn(?:&#39;|\')t go through\. What you typed is still here\. Try again in a moment\.</p>', section)
    assert "Please keep me" in section and 'value="Aunt Martha"' in section
    assert count_notes(models) == 0


# ----- limits -----

def test_the_sixth_note_in_a_minute_from_one_visitor_is_refused_and_another_visitor_is_not(client, models, sharing):
    _, token = shared(models, sharing)
    assert [public_post(client, token, visitor="10.0.0.1").status_code for _ in range(5)] == [303] * 5
    sixth = public_post(client, token, text="Sixth note, keep me", visitor="10.0.0.1")
    assert sixth.status_code == 429 and sixth.headers["Retry-After"] == "60"
    section = notes_section(sixth.get_data(as_text=True))
    assert "Sixth note, keep me" in section and 'value="Aunt Martha"' in section
    assert re.search(r'<p[^>]*role="alert"[^>]*>', section)
    assert count_notes(models) == 5
    assert public_post(client, token, visitor="10.0.0.2").status_code == 303


def test_twenty_notes_an_hour_per_link_and_other_links_are_not_affected(client, models, sharing, app):
    app.config["NOTE_MINUTE_LIMIT"] = 1000
    _, token = shared(models, sharing, filename="a.png")
    _, other = shared(models, sharing, filename="b.png")
    assert [public_post(client, token, visitor=f"10.1.0.{n}").status_code for n in range(20)] == [303] * 20
    refused = public_post(client, token, visitor="10.1.1.1")
    assert refused.status_code == 429 and refused.headers["Retry-After"] == "3600"
    assert count_notes(models) == 20
    assert public_post(client, other, visitor="10.1.1.1").status_code == 303


def test_the_201st_note_on_a_letter_is_refused_plainly(client, models, sharing, notes):
    lid, token = shared(models, sharing)
    with models.app.app_context():
        letter = letter_obj(models, lid)
        for n in range(200):
            notes.add_note(letter, "Ada", f"Note {n}", now=1000 + n)
    response = public_post(client, token, text="One too many")
    assert response.status_code == 400
    assert "This letter already has 200 notes, the most it can hold. No more can be added." in response.get_data(as_text=True)
    assert count_notes(models) == 200


# ----- a bad link at post time -----

def get_bad_link(client, path="/s/not-a-link"):
    return client.get(path, environ_overrides={"REMOTE_ADDR": "10.9.9.9"})


def test_a_bad_token_gets_the_bad_link_page_with_the_typed_text_and_saves_nothing(client, models, sharing):
    shared(models, sharing)
    response = public_post(client, "not-a-real-token", name="Aunt Martha", text="Line one\nLine two", visitor="10.9.9.9")
    html = response.get_data(as_text=True)
    assert response.status_code == 404 and BAD_TEXT in html and "This link isn't working" in html
    assert "Your note, in case you want to keep it" in html
    assert "It wasn&#39;t saved. Select the text below to copy it." in html or "It wasn't saved. Select the text below to copy it." in html
    assert "Name: Aunt Martha" in html and "Note: Line one\nLine two" in html
    assert count_notes(models) == 0


def test_a_bad_note_post_matches_a_bad_page_load_except_for_the_echo_block(client, models, sharing):
    shared(models, sharing)
    load = get_bad_link(client)
    post = public_post(client, "not-a-link", visitor="10.9.9.8")
    assert post.status_code == load.status_code == 404
    for header in STABLE_HEADERS:
        assert post.headers.get(header) == load.headers.get(header), header
    names = lambda r: sorted(h for h in r.headers.keys() if h not in ("Date", "Content-Length"))
    assert names(post) == names(load)
    assert post.headers.getlist("Set-Cookie") == load.headers.getlist("Set-Cookie") == []
    load_html, post_html = load.get_data(as_text=True), post.get_data(as_text=True)
    for fixed in ("<title>Link not working</title>", "<h1>This link isn't working</h1>", BAD_TEXT):
        assert fixed in load_html and fixed in post_html, fixed
    assert "Your note, in case you want to keep it" in post_html and "Your note" not in load_html


def test_a_turned_off_link_and_an_unknown_link_answer_a_note_post_identically(client, models, sharing):
    lid, token = shared(models, sharing)
    with models.app.app_context():
        sharing.turn_off(letter_obj(models, lid))
    off = public_post(client, token, visitor="10.2.0.1")
    unknown = public_post(client, "1-1-" + "A" * 43, visitor="10.2.0.2")
    assert off.status_code == unknown.status_code == 404
    assert off.get_data() == unknown.get_data()
    assert count_notes(models) == 0


def test_the_echo_block_is_plain_escaped_text(client, models, sharing):
    html = public_post(client, "nope", name="<b>x</b>", text="<script>alert(1)</script> \"quoted\" & more", visitor="10.3.0.1").get_data(as_text=True)
    assert "<script>alert" not in html and "<b>x</b>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html and "&lt;b&gt;x&lt;/b&gt;" in html


def test_a_blank_name_leaves_the_name_line_out_of_the_echo(client, models, sharing):
    html = public_post(client, "nope", name="", text="Just a note", visitor="10.3.0.2").get_data(as_text=True)
    assert "Note: Just a note" in html and "Name:" not in html


def test_a_very_long_echo_is_cut_so_the_page_cannot_be_used_to_bounce_big_text(client, models, sharing):
    html = public_post(client, "nope", name="n" * 500, text="x" * 20000, visitor="10.3.0.3").get_data(as_text=True)
    assert "x" * 5000 in html and "x" * 5001 not in html
    assert "n" * 200 in html and "n" * 201 not in html


def test_an_encoded_slash_token_and_a_wrong_method_are_bad_links_too(client, models, sharing):
    lid, token = shared(models, sharing)
    odd = public_post(client, token, path="/s/a%2Fb/notes", visitor="10.4.0.1")
    assert odd.status_code == 404 and BAD_TEXT in odd.get_data(as_text=True)
    wrong = client.get(f"/s/{token}/notes", environ_overrides={"REMOTE_ADDR": "10.4.0.2"})
    assert wrong.status_code == 404 and BAD_TEXT in wrong.get_data(as_text=True)
    assert count_notes(models) == 0


def test_bad_token_note_posts_count_toward_the_bad_link_limit_and_still_echo(client, models, sharing, app):
    app.config["BAD_LINK_LIMIT"] = 2
    codes = [public_post(client, "nope", text=f"note {n}", visitor="10.5.0.1").status_code for n in range(3)]
    assert codes == [404, 404, 429]
    limited = public_post(client, "nope", text="keep this text", visitor="10.5.0.1")
    assert limited.status_code == 429 and "keep this text" in limited.get_data(as_text=True)


def test_a_failed_save_never_logs_the_note_or_the_name(client, models, sharing, notes, monkeypatch, caplog):
    """A database error carries the statement's values, so the log may say what failed but never what was typed."""
    import logging
    lid, token = shared(models, sharing)

    def boom(*args, **kwargs):
        raise SQLAlchemyError("[parameters: ('Aunt Martha', 'a private family secret')]")
    monkeypatch.setattr(notes, "add_note", boom)
    with caplog.at_level(logging.DEBUG):
        public_post(client, token, name="Aunt Martha", text="a private family secret")
        login(client)
        client.post(f"/details/{lid}/notes", data={"text": "a private family secret"})
    logged = " ".join(record.getMessage() + str(record.exc_info) for record in caplog.records)
    assert "private family secret" not in logged and "Aunt Martha" not in logged
    assert "Could not save a note" in logged


# ---------- T4: the shared page loads the notes script and has somewhere to say things ----------

def test_the_shared_page_loads_notes_js_and_has_a_live_status_line(client, models, sharing):
    _, token = shared(models, sharing)
    html = client.get(f"/s/{token}").get_data(as_text=True)
    assert "notes.js" in html
    assert re.search(r'<p[^>]*id="note-status"[^>]*role="status"|<p[^>]*role="status"[^>]*id="note-status"', notes_section(html))
    assert not re.search(r'(?:src|href)="https?://', html)


def test_a_hidden_name_field_really_hides_even_though_fields_are_grids():
    css = open(os.path.join(ROOT, "static", "css", "components.css")).read()
    assert re.search(r"\.notes\s+\[hidden\]\s*\{\s*display:\s*none", css)


# ---------- T5: the whole journey, relative and owner ----------

def test_whole_journey_relative_posts_owner_sees_and_removes_link_off_echo_cascade(csrf_client, app, models, sharing, notes):
    owner = csrf_client
    relative = app.test_client()                      # a private window: no cookies, no login
    sign_in_with_csrf(owner)
    lid = made(models, pages=["Dear [Martha?],", "Love, Ada"], sender="Ada", recipient="Martha")

    # The owner makes a link
    page = owner.get(f"/share/{lid}").get_data(as_text=True)
    owner.post(f"/share/{lid}/create", data={"csrf_token": csrf_in(page)})
    url = re.search(r'id="share-link"[^>]*value="([^"]+)"', owner.get(f"/share/{lid}").get_data(as_text=True)).group(1)
    path = "/" + url.split("/", 3)[3]
    token = path.rsplit("/", 1)[1]

    # A relative reads it and adds a note, with no account and no token
    shown = relative.get(path)
    assert shown.status_code == 200 and "No notes yet. If you know something" in shown.get_data(as_text=True)
    added = relative.post(path + "/notes", data={"name": "Aunt Martha", "text": "That's Joe on the left."})
    assert added.status_code == 303 and added.headers.getlist("Set-Cookie") == []
    again = relative.get(added.headers["Location"].split("#")[0]).get_data(as_text=True)
    assert "Note added." in notes_section(again) and "That&#39;s Joe on the left." in notes_section(again)
    assert "Aunt Martha, " in notes_section(again)

    # The owner sees it on details and posts under their own name
    details = owner.get(f"/details?id={lid}").get_data(as_text=True)
    assert "Aunt Martha, " in notes_section(details) and "Posting as alice." in notes_section(details)
    owner.post(f"/details/{lid}/notes", data={"text": "Thank you, Martha.", "csrf_token": csrf_in(notes_section(details))})
    details = owner.get(f"/details?id={lid}").get_data(as_text=True)
    assert "Thank you, Martha." in notes_section(details)
    # ...and the relative sees the owner's note too
    both = relative.get(path).get_data(as_text=True)
    assert "Thank you, Martha." in notes_section(both) and "alice, " in notes_section(both)

    # The owner removes the relative's note; it disappears for everyone with the link
    form = re.search(r'<form[^>]*action="/notes/(\d+)/delete".*?</form>', notes_section(details), re.S)
    owner.post(f"/notes/{form.group(1)}/delete", data={"csrf_token": csrf_in(form.group(0))})
    after = relative.get(path).get_data(as_text=True)
    assert "That&#39;s Joe on the left." not in notes_section(after) and "Thank you, Martha." in notes_section(after)

    # Turning the link off: the relative gets the bad-link page and their typed text back, nothing is saved, notes stay
    page = owner.get(f"/share/{lid}").get_data(as_text=True)
    owner.post(f"/share/{lid}/off", data={"csrf_token": csrf_in(page)})
    gone = relative.post(path + "/notes", data={"name": "Cousin Ben", "text": "Is anyone still reading this?"})
    body = gone.get_data(as_text=True)
    assert gone.status_code == 404 and BAD_TEXT in body
    assert "Name: Cousin Ben" in body and "Note: Is anyone still reading this?" in body
    assert relative.get(path).status_code == 404
    still = owner.get(f"/details?id={lid}").get_data(as_text=True)
    assert "Thank you, Martha." in notes_section(still) and "Cousin Ben" not in still
    with models.app.app_context():
        assert models.Note.query.count() == 1

    # Deleting the letter deletes its notes
    index = owner.get("/").get_data(as_text=True)
    delete_form = re.search(r'<form[^>]*action="/delete/%d".*?</form>' % lid, index, re.S).group(0)
    assert owner.post(f"/delete/{lid}", data={"csrf_token": csrf_in(delete_form)}).status_code == 302
    with models.app.app_context():
        assert models.Note.query.count() == 0
