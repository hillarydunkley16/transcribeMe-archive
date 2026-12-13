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
