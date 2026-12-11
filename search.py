"""Full-text search over letters (Postgres full-text search).

Each letter keeps one string of its searchable words (letters.search_text) and Postgres keeps an indexed
tsvector computed from it (letters.search_vector, see models.py). reindex_letter() rebuilds the string after
any change, and the vector follows by itself. Deleting a letter deletes its search data with it.
"""
import re

from markupsafe import Markup, escape
from sqlalchemy import text

from extensions import db

# Private control characters that wrap matches in snippets. They are swapped for <mark> only
# after the text is HTML-escaped (see highlight_markup), so transcription text can't inject HTML.
MARK_OPEN = "\x02"
MARK_CLOSE = "\x03"

# ts_headline treats <tags> in the text as markup and drops them. Letters can contain < and >, so they are
# swapped for these control characters while Postgres builds the snippet and swapped back afterwards.
HIDE_ANGLES = "\x04\x05"

MAX_TERMS = 10
MAX_TERM_LENGTH = 64
# Passed to ts_headline: one fragment of about a dozen words around the best match
HEADLINE_OPTIONS = f"StartSel={MARK_OPEN}, StopSel={MARK_CLOSE}, MaxFragments=1, MinWords=5, MaxWords=15"


def init_search_index():
    """Index every letter that has no search text yet (letters saved before search existed)."""
    for (letter_id,) in db.session.execute(text("SELECT id FROM letters WHERE search_text IS NULL")).all():
        reindex_letter(letter_id)
    db.session.commit()


def reindex_letter(letter_id):
    """Rebuild one letter's search text. Call it in the same transaction as the change."""
    db.session.execute(text("""
        UPDATE letters SET search_text = concat_ws(' ', filename, sender, recipient,
            (SELECT string_agg(name, ' ' ORDER BY id) FROM tags WHERE letter_id = letters.id),
            (SELECT string_agg(transcription, ' ' ORDER BY page_number) FROM pages WHERE letter_id = letters.id))
        WHERE id = :id
    """), {"id": letter_id})


def query_terms(raw_query):
    """The words of a search, as the user typed them (letters and digits only)."""
    terms = re.findall(r"\w+", raw_query or "")
    return [term[:MAX_TERM_LENGTH] for term in terms[:MAX_TERMS]]


def build_match_query(raw_query):
    """A tsquery string: every word matched as a prefix, and all of them required.
    Only letters and digits survive query_terms, so no tsquery syntax can get through.
    Returns None when there is nothing to search for."""
    terms = query_terms(raw_query)
    if not terms:
        return None
    return " & ".join(f"{term}:*" for term in terms)


def search_letters(owner_id, raw_query):
    """[(letter_id, snippet)] for this owner's matching letters, best match first.
    None when the query has no usable words (the caller then lists everything)."""
    match = build_match_query(raw_query)
    if match is None:
        return None
    # Rank 2 divides by the length of the text, so a short letter full of the word beats a long one with it once
    rows = db.session.execute(text("""
        SELECT letters.id, ts_headline('simple', translate(letters.search_text, '<>', :hide), query, :options) AS snippet
        FROM letters, to_tsquery('simple', :match) AS query
        WHERE letters.owner_id = :owner_id AND letters.search_vector @@ query
        ORDER BY ts_rank(letters.search_vector, query, 2) DESC, letters.id
    """), {"match": match, "owner_id": owner_id, "options": HEADLINE_OPTIONS, "hide": HIDE_ANGLES}).all()
    return [(letter_id, snippet.translate(str.maketrans(HIDE_ANGLES, "<>"))) for letter_id, snippet in rows]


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
