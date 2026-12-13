"""Notes on a letter (SPEC-letter-notes.md): checking what was typed, and saving, listing and removing notes."""
import time

from extensions import db
from models import Note

NAME_LIMIT = 80
NOTE_LIMIT = 1000
MAX_NOTES = 200      # a letter holds at most this many notes


def validate(name, text):
    """Trim and check a note. Returns (name, text, errors); errors maps a field to its message.

    Both post routes use this, so the limits and the words cannot differ. Lengths are in characters, not bytes.
    """
    name = " ".join((name or "").split())     # one line, single spaces
    text = (text or "").replace("\r\n", "\n").strip()
    errors = {}
    if not name:
        errors["name"] = "Add your name so people know who wrote this."
    elif len(name) > NAME_LIMIT:
        errors["name"] = f"Names can be up to {NAME_LIMIT} characters."
    if not text:
        errors["text"] = "Write a note to add it."
    elif len(text) > NOTE_LIMIT:
        over = len(text) - NOTE_LIMIT
        errors["text"] = f"This note is {len(text):,} characters. The limit is {NOTE_LIMIT:,}, so {over:,} need to go."
    return name, text, errors


def add_note(letter, name, text, now=None):
    """Save a note that has already been through validate. Text is stored as typed and escaped when shown."""
    note = Note(letter_id=letter.id, author_name=name, text=text, created_at=int(time.time()) if now is None else now)
    db.session.add(note)
    db.session.commit()
    return note


def list_notes(letter):
    """A letter's notes, oldest first."""
    return list(letter.notes)


def remove_note(note):
    db.session.delete(note)
    db.session.commit()


def is_full(letter):
    """True once a letter holds as many notes as it can."""
    return db.session.scalar(db.select(db.func.count()).select_from(Note).where(Note.letter_id == letter.id)) >= MAX_NOTES
