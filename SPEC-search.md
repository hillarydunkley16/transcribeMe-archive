# Spec: Full-text search with highlighted matches

## Objective

Replace the home page's browser-side substring filter with server-side full-text search (SQLite FTS5) that matches whole words, ranks letters by relevance, and shows **highlighted matches** in the results and on the letter itself.

**User:** a logged-in Letter Archive user searching their own transcribed letters.

**User story:** I type `garden` in the search box on the home page and press Enter. The table shows only my letters that mention a word starting with "garden" (in a transcription, sender, recipient, tag or filename), best match first. Each row shows a snippet of the transcription with **garden** highlighted. I click the letter and its details page opens with every match highlighted.

### Decisions (agreed)

| Topic | Decision |
|---|---|
| Engine | SQLite FTS5, server-side (matches the README roadmap item) |
| Highlighting | Home page results and the details page |
| Fields searched | Transcription text (all pages), sender, recipient, tags, filename |
| Spec file | `SPEC-search.md`; `SPEC.md` (multi-image uploads, finished) is left alone |

### Assumptions (please confirm or correct)

1. **One FTS row per letter**, not per page. Columns: `filename`, `sender`, `recipient`, `tags`, `transcription` (all pages joined with a space, in page order). Results are letters, as the home table already lists letters. Search does not say *which page* matched.
2. **Plain `fts5` table with its own copy of the text**, not an external-content table. It is derived data, so `reindex_letter(letter_id)` simply deletes and re-inserts that letter's row. There is no trigger SQL to keep in step with SQLAlchemy.
3. **Reindex after every write that changes searchable text:** upload, `/submit`, `/autosave`, and `/delete`. A helper does this inside the same transaction as the change.
4. **Startup backfill:** `db.create_all()` can't create virtual tables, so a small `init_search_index()` runs `CREATE VIRTUAL TABLE IF NOT EXISTS`, and if the table was just created it indexes every existing letter. No change to `Letter`, `Page` or `Tag`, so no schema migration for existing data.
5. **Query handling:** user input is never passed to `MATCH` raw (FTS5 syntax errors on `"`, `-`, `AND`, `:` etc.). Split into words, wrap each in double quotes, AND them, and make **every word a prefix match** (`"gard"*`). (Changed from last-word-only: otherwise `garden roses` and `roses garden` matched different letters.) Empty or punctuation-only input = no search (show all letters).
6. **Ranking:** FTS5 `bm25`, best first. With no query, the home page keeps today's order.
7. **Home page flow:** the search box becomes a `GET /?q=...` form. Date and tag filters stay as client-side filters on the rows returned, and still combine with search. Typing no longer filters live; Enter or the search button submits. (Live search could come later via a JSON endpoint and is out of scope.)
8. **Highlight markup:** snippets come from FTS5's `snippet()` / `highlight()` using private marker characters, never raw `<mark>`. The server HTML-escapes the text first, then swaps the markers for `<mark>`. Transcriptions are user-written, so this is the XSS boundary.
9. **Details page highlighting:** a `<textarea>` can't contain markup. When the page is opened with `?q=...`, each page shows a read-only **"Matches" preview** (highlighted full transcription) above its textarea. With no `?q`, the page is unchanged. The textarea and autosave are not touched.
10. **Index page on empty archive** stays as it is ("Click upload to upload a letter"). A search with no results shows "No letters match 'x'" with a link to clear the search.

## Tech Stack

- Python 3.13, Flask 3.1, Flask-SQLAlchemy, SQLite 3.50 with FTS5 (verified available in `.venv`)
- No new dependencies. Plain JS only for small UI touches.

## Commands

```
Activate:   source .venv/bin/activate
Dev:        flask --app app run --debug
Test:       .venv/bin/python -m pytest tests/ -v
Try FTS5:   .venv/bin/python -c "import sqlite3; sqlite3.connect(':memory:').execute('create virtual table t using fts5(a)')"
```

## Project Structure

```
app.py                  → index() takes ?q; details() takes ?q; reindex calls in upload/submit/autosave/delete
search.py               → New: init_search_index, reindex_letter, build_match_query, search_letters, render_highlight
templates/index.html    → Search becomes a GET form; snippet column; "no results" state
templates/details.html  → "Matches" preview per page when ?q is present
static/index.js         → Drop the substring filter; keep date and tag filters
static/index.css        → mark styling
tests/test_search.py    → New
README.md               → Tick the roadmap item
```

`search.py` keeps the search code out of the already-long `app.py` and is testable on its own. It takes the `db` object from `extensions.py`, so it doesn't import `app.py` (no circular import).

## Code Style

Match `app.py`: Flask routes, SQLAlchemy `text()` with bound parameters, owner scoping in SQL, no new debug `print` calls.

```python
def search_letters(owner_id, raw_query):
    """Letters of this owner matching the query, best first, each with a highlighted snippet."""
    match = build_match_query(raw_query)
    if match is None:
        return None  # no usable query: caller lists everything
    rows = db.session.execute(
        text("""
            SELECT letter_id,
                   snippet(letters_fts, 4, :open, :close, '…', 12) AS snippet
            FROM letters_fts
            WHERE letters_fts MATCH :match AND owner_id = :owner_id
            ORDER BY bm25(letters_fts)
        """),
        {"match": match, "owner_id": owner_id, "open": MARK_OPEN, "close": MARK_CLOSE},
    ).mappings().all()
    return rows
```

- Every query is parameterised. The `MATCH` string is built from sanitized tokens only.
- `owner_id` is stored `UNINDEXED` in the FTS table and filtered in every query.
- Highlighting is a template filter (`|highlight`) that escapes first, then swaps markers for `<mark>`, and returns `Markup`.

## Testing Strategy

- **Framework:** pytest + Flask test client, reusing `tests/conftest.py` (temp DB and uploads; the real-data guard stays).
- **Level:** mostly route-level tests, plus pure-function tests for `build_match_query` and the highlight filter.
- **Cases:**
  - word in a transcription finds the letter; the row shows `<mark>` around it
  - sender, recipient, tag and filename matches each find the letter
  - prefix match: `gard` finds `garden`; case-insensitive
  - multiple words are ANDed; words on different pages of the same letter still match
  - an edit via `/autosave` is searchable immediately; so is `/submit` (including tag changes); a deleted letter disappears
  - **another user's letters never appear** (same word, two accounts)
  - hostile input doesn't raise: `"`, `*`, `-`, `AND`, `NEAR(`, `col:x`, a very long string, empty string, whitespace
  - **XSS:** a transcription containing `<script>alert(1)</script> garden` renders escaped; only our `<mark>` tags are real HTML (index snippet and details preview)
  - details page: `?q=` shows the "Matches" preview, no `?q` doesn't; a letter you don't own is still 404
  - startup backfill: letters that exist before the FTS table is created are indexed on first run
  - no results → friendly message, status 200

## Boundaries

- **Always:** scope every search to `session["user_id"]` in SQL; escape before inserting `<mark>`; reindex inside the same transaction as the text change; run the tests before saying it's done
- **Ask first:** changing `Letter` / `Page` / `Tag` columns; adding a dependency; adding a live-search JSON endpoint; matching at page level instead of letter level
- **Never:** pass user input to `MATCH` unsanitized; build SQL by string-formatting user input; run tests against the real `transcribe.db` or `uploads/`; weaken the owner checks in `details()`, `view_file()`, `/submit`, `/autosave`

## Success Criteria

- [x] Searching a word on the home page lists only the user's letters containing it, best match first
- [x] Matches in transcription, sender, recipient, tags and filename are all found; `gard` finds `garden`
- [x] Each result row shows a snippet with the matched words highlighted
- [x] Opening a result shows the matches highlighted on the details page
- [x] New and edited text is searchable straight away (upload, submit, autosave); deleted letters vanish from results
- [x] Existing letters are searchable after first start with no manual step
- [x] Special characters in the query never cause a 500
- [x] Transcription HTML is never executed in a snippet or preview
- [x] Date and tag filters still work together with search
- [x] `.venv/bin/python -m pytest tests/ -v` passes and leaves `transcribe.db` and `uploads/` unchanged

## Open Questions

All resolved:

1. Search on Enter is fine; live search is a possible follow-up.
2. A read-only "Matches" block above each textarea is fine.
3. `POST /delete/<id>` had no login or owner check. Fixed here: it now needs login, 404s for someone else's letter, and removes the letter's search row.
