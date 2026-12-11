"""Full-text search over letters (SQLite FTS5).

One row per letter in the letters_fts virtual table. It holds a copy of the searchable text,
so reindex_letter() just deletes and re-inserts that letter's row after any change.
"""
import re

from markupsafe import Markup, escape
from sqlalchemy import text

from extensions import db

# Private control characters that wrap matches in snippets. They are swapped for <mark> only
# after the text is HTML-escaped (see highlight_markup), so transcription text can't inject HTML.
MARK_OPEN = "\x02"
MARK_CLOSE = "\x03"

MAX_TERMS = 10
MAX_TERM_LENGTH = 64


def _on_sqlite():
    return db.session.get_bind().dialect.name == "sqlite"


def init_search_index():
    """Create the FTS table if needed and index every existing letter the first time."""
    if not _on_sqlite():
        return  # TODO(T3): Postgres full-text search replaces FTS5
    already_there = db.session.execute(
        text("SELECT 1 FROM sqlite_master WHERE name = 'letters_fts'")
    ).first()
    db.session.execute(text("""
        CREATE VIRTUAL TABLE IF NOT EXISTS letters_fts USING fts5(
            letter_id UNINDEXED, owner_id UNINDEXED,
            filename, sender, recipient, tags, transcription
        )
    """))
    if not already_there:
        for (letter_id,) in db.session.execute(text("SELECT id FROM letters")).all():
            reindex_letter(letter_id)
    db.session.commit()


def reindex_letter(letter_id):
    """Rebuild one letter's search row. Call it in the same transaction as the change."""
    if not _on_sqlite():
        return  # TODO(T3)
    db.session.execute(text("DELETE FROM letters_fts WHERE letter_id = :id"), {"id": letter_id})
    db.session.execute(text("""
        INSERT INTO letters_fts (letter_id, owner_id, filename, sender, recipient, tags, transcription)
        SELECT l.id, l.owner_id, l.filename, l.sender, l.recipient,
               (SELECT GROUP_CONCAT(name, ' ') FROM tags WHERE letter_id = l.id),
               (SELECT GROUP_CONCAT(transcription, ' ')
                  FROM (SELECT transcription FROM pages WHERE letter_id = l.id ORDER BY page_number))
        FROM letters l WHERE l.id = :id
    """), {"id": letter_id})


def remove_letter(letter_id):
    if not _on_sqlite():
        return  # TODO(T3)
    db.session.execute(text("DELETE FROM letters_fts WHERE letter_id = :id"), {"id": letter_id})


def query_terms(raw_query):
    """The words of a search, as the user typed them (letters and digits only)."""
    terms = re.findall(r"\w+", raw_query or "")
    return [term[:MAX_TERM_LENGTH] for term in terms[:MAX_TERMS]]


def build_match_query(raw_query):
    """A safe FTS5 MATCH string: every word quoted, matched as a prefix, and ANDed.
    Returns None when there is nothing to search for."""
    terms = query_terms(raw_query)
    if not terms:
        return None
    return " AND ".join(f'"{term}"*' for term in terms)


def search_letters(owner_id, raw_query):
    """[(letter_id, snippet)] for this owner's matching letters, best match first.
    None when the query has no usable words (the caller then lists everything)."""
    match = build_match_query(raw_query)
    if match is None:
        return None
    rows = db.session.execute(text("""
        SELECT letter_id, snippet(letters_fts, -1, :open, :close, '…', 12) AS snippet
        FROM letters_fts
        WHERE letters_fts MATCH :match AND owner_id = :owner_id
        ORDER BY bm25(letters_fts)
    """), {"match": match, "owner_id": owner_id, "open": MARK_OPEN, "close": MARK_CLOSE}).all()
    return [(letter_id, snippet) for letter_id, snippet in rows]


def highlight_markup(snippet):
    """Turn a snippet from search_letters into safe HTML with <mark> around matches."""
    return Markup(
        str(escape(snippet or "")).replace(MARK_OPEN, "<mark>").replace(MARK_CLOSE, "</mark>")
    )


def highlight_terms(value, raw_query):
    """Safe HTML of value with the searched words in <mark>, or None if nothing matches.
    Same rule as the search: each searched word matches the start of a word."""
    terms = query_terms(raw_query)
    if not terms or not value:
        return None
    pattern = re.compile(r"\b(?:" + "|".join(re.escape(term) for term in terms) + r")\w*", re.IGNORECASE)
    pieces, position, found = [], 0, False
    for match in pattern.finditer(value):
        found = True
        pieces.append(escape(value[position:match.start()]))
        pieces.append(Markup("<mark>") + escape(match.group()) + Markup("</mark>"))
        position = match.end()
    if not found:
        return None
    pieces.append(escape(value[position:]))
    return Markup("").join(pieces)
