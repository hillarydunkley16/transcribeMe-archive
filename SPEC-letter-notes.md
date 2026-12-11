# Spec: letter-notes

Module of `SPEC-letter-archive.md`. Depends on `share-links` and `csrf-and-limits`. It is the last module.

Screens, states and copy: `JOURNEY.md` screen 10 and flows F2, F3 and F4. Look: `DESIGN.md` (note, form fields, inline confirm, status line).

## Objective

Let relatives add notes to a shared letter without an account, and let the owner read, add and remove notes. Notes are visible to everyone with the link.

**Users:** relatives (add a note under a typed name), the owner (posts under their username, removes any note).

### Decisions and assumptions (correct me now)

| # | Decision |
|---|---|
| 1 | **New table:** `Note(id, letter_id FK, author_name, text, created_at)`. `created_at` is epoch seconds, like `Pairing`. `Letter.notes` is a relationship with `cascade="all, delete-orphan"`, so **deleting a letter deletes its notes**. Turning a link off keeps them. |
| 2 | **Routes:** `POST /s/<token>/notes` (public), `POST /details/<int:letter_id>/notes` (owner), `POST /notes/<int:note_id>/delete` (owner). The owner routes need login and a CSRF token and return 404 for another owner's letter or note. There is no edit route anywhere. |
| 3 | **The public post is exempt from CSRF** (a relative has no session, so there is nothing for another site to ride on) and **rate-limited** with `ratelimit.allow`: default 5 notes per minute per visitor and 20 per hour per link. Over the limit returns 429 with the typed text kept. |
| 4 | **Limits:** note 1 to 1,000 characters after trimming, counted in characters and not bytes. Name 1 to 80 characters. A letter holds at most 200 notes, after which new posts say so plainly. Line breaks in a note are kept. |
| 5 | **Names are unverified**, and both screens say so. A relative can type any name, including the owner's. The owner's own posts use their username, stored like any other name. |
| 6 | **Bad token at post time:** the response is the bad-link page (404) with the typed name and note shown in a read-only copyable block, escaped plain text, **not stored** (`JOURNEY.md` screen 12). The echo only reflects the person's own request, so it reveals nothing about any letter. |
| 7 | **Success is a redirect back to `#notes`** (303), so a refresh cannot post twice. Validation failures re-render the page with inline messages, keep the typed text and set focus on the first bad field. A valid link with a database failure shows "Not saved" and keeps the text. |
| 8 | **Name memory is in the browser**, in `localStorage` under one key. "Posting as {name}. Not you?" replaces the name field when a name exists. Without JavaScript the name field simply always shows. The server never stores or sets a cookie for it. |
| 9 | **One partial for two views.** `templates/_notes.html` takes a variant: relative (on the shared page) or owner (on details, with Remove and "Posting as {username}"). It is placed after the last page on both. "Jump to notes" is added to the owner orientation line and the shared page. |
| 10 | **Text is always escaped** and shown with `white-space: pre-wrap`, with no HTML, no links made clickable and no markdown. Dates read "Dec 12, 2026", in UTC. |
| 11 | Delete confirm copy for a letter changes to "Delete this letter, its pages and its notes? It can't be undone." (the `owner-ui-refresh` fallback copy is replaced now that notes exist). |
| 12 | No notification, email, search or export of notes. Not in scope. |

## Tech Stack

Flask, Flask-SQLAlchemy, Postgres, `ratelimit.py` and CSRF from `csrf-and-limits`, vanilla JS for name memory and the remove confirm. No new dependencies.

## Commands

```
Test all:  .venv/bin/python -m pytest tests/ -v
Test one:  .venv/bin/python -m pytest tests/test_notes.py -v
JS tests:  node --test tests/js/
Schema:    .venv/bin/python scripts/init_db.py      # creates notes; test database only unless approved
Run app:   .venv/bin/flask --app app run --debug
```

## Project Structure

```
models.py                  → add Note; Letter.notes relationship with cascade
notes.py                   → validate(name, text) -> (clean values, errors), add_note, remove_note, list_notes, format_date reuse
app.py                     → the three routes; csrf.exempt on the public post (one commented line); 429 handling
templates/_notes.html      → the notes section, both variants
templates/shared_letter.html, details.html → include the partial and "Jump to notes"
templates/bad_link.html    → echo block for a note post
static/notes.js            → name memory and the character counter from 900
scripts/init_db.py         → picks up the new table
tests/test_notes.py, tests/js/notes.test.mjs → new
```

## Code Style

```python
def validate(name, text):
    """Trim and check a note. Returns (name, text, errors); errors maps a field to its message."""
    name = (name or "").strip()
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
```

## Testing Strategy

- **Validation unit tests:** empty and whitespace-only name and note; exactly 1,000 and 1,001 characters; multi-byte characters counted as characters; name at 80 and 81; line breaks kept; messages match `JOURNEY.md` word for word.
- **Public post:** valid post saves and redirects 303 to `#notes`; the note shows at the end (oldest first); invalid post re-renders with messages and keeps the typed text; no login and no CSRF token needed.
- **Bad token:** unknown and turned-off tokens return the identical bad-link 404, nothing is saved, and the echo block shows the typed name and note escaped. Hostile text (`<script>`, quotes, a very long string) comes out as plain text.
- **Limits:** the 6th post in a minute from one visitor gets 429 with text kept, and a different visitor does not; the 201st note on a letter is refused with the plain message.
- **Owner:** posting needs a login and a token and uses the username; another owner's letter is 404; remove needs a login and a token, removes only that note, and 404s for someone else's note; no edit route exists (a test asserts there is none).
- **Cascade and off:** deleting a letter deletes its notes and its link; turning the link off keeps the notes and they still show on details.
- **JS tests (node):** name memory reads and clears the stored name through an injected storage object; Not you? clears it; the counter appears at 900 and shows over-limit; storage that throws (private mode) falls back to showing the name field.
- **Manual, in Chrome DevTools at 375px and 1280px:** post from a private window; the name is remembered on the second visit and "Not you?" clears it; the keyboard does not hide the note box on a phone-width window; remove a note from details with the inline confirm and focus lands on the Notes heading; Lighthouse accessibility audit has no failing items.

## Boundaries

- **Always:** escape note and name text; validate on the server whatever the browser says; keep typed text on every error path; check ownership on every owner route.
- **Ask first:** changing any limit; adding an edit feature; adding notifications or email; storing names or anything else in a cookie or on the server; running `init_db.py` against production.
- **Never:** store the echoed text from a bad-link post; render note text as HTML or turn links clickable; let a relative remove or edit a note; reveal whether a letter exists through any notes response; log note text or visitor addresses beyond the rate-limit row.

## Success Criteria

1. A relative with a good link adds a note, with no account, and sees it at the end of the list for everyone with the link.
2. The owner can add a note under their username and remove any note, with the inline confirm and no edit control.
3. A bad or turned-off link at post time gives the bad-link page with the typed text shown in a copyable block, and saves nothing.
4. Limits hold: 1,000 characters, 80-character names, 5 per minute, 200 per letter (all tested).
5. Deleting a letter deletes its notes; turning off a link keeps them.
6. Hostile text is shown as plain text everywhere.
7. Name memory works in the browser and degrades without JavaScript.
8. The full suite passes and the Lighthouse accessibility audit has no failing items on the shared page and details.

## Open Questions

1. **Defaults to confirm:** name up to 80 characters, 5 notes per minute per visitor, 20 per hour per link, 200 notes per letter. Any you want changed?
2. **Date display** is in UTC, so a note posted late in the evening may show tomorrow's date. Fine, or should the shared page show the letter owner's time zone?
