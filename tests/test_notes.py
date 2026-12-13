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
