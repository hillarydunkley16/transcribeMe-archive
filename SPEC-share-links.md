# Spec: share-links

Module of `SPEC-letter-archive.md`. Depends on `design-system`, `csrf-and-limits`, and `uncertain-words` (display only). `letter-notes` depends on this module.

Screens, states and copy: `JOURNEY.md` screens 9, 11 and 12 and flow F1. Look: `DESIGN.md` (shell, share-link controls, status line). This spec covers storage, routes, security rules and tests.

## Objective

Let the owner make one private link per letter, send it to family, and let anyone with the link read the letter without an account. The owner can turn the link off and make a new one.

**Users:** the owner (creates, copies, shares, turns off) and relatives (read on a phone or laptop).

Notes are **not** in this module. The shared page leaves a place for the notes section, and `letter-notes` fills it.

### Decisions and assumptions (correct me now)

| # | Decision |
|---|---|
| 1 | **New table, no change to `letters`.** `ShareLink(id, letter_id unique FK, generation, active, created_at, turned_off_at nullable)`. A new table is made by `scripts/init_db.py`. Adding a column to an existing production table would need a hand-run `ALTER TABLE`, which is riskier. **No token is stored.** |
| 2 | **The token is signed, not stored.** `token = "<letter_id>-<generation>-<mac>"`, where `mac` is the URL-safe base64 of `HMAC-SHA256(SECRET_KEY, "share-link:<letter_id>:<generation>")` (43 characters, 256 bits). Create: `generation` becomes 1 (first time) or goes up by one, and `active` is true. Turn off: `active` is false. Create again: `generation` goes up by one, so every earlier link stays dead. |
| 3 | **A database leak alone exposes no live link.** Someone with only the database cannot compute a valid `mac`. The owner can still see and copy the link later, because the app recomputes it. Someone who has both the database and `SECRET_KEY` could. The letter id inside the token is not secret and only helps the lookup. **Changing `SECRET_KEY` turns off every link and logs everyone out.** The README must say so. Needs `SECRET_KEY` set (deployment T7). |
| 4 | **Unknown, turned-off and malformed tokens are indistinguishable.** A token that does not parse, names no letter, is off, has an old generation or has a wrong `mac` all return the same bad-link page (screen 12), the same wording, status 404 and headers. The code always computes and compares a `mac` with `hmac.compare_digest`, even when the letter does not exist, so response time does not tell the cases apart. |
| 5 | **Routes:** `GET /s/<token>` (shared view), `GET /s/<token>/page/<int:page_id>` (a page scan), `GET /share/<int:letter_id>` (owner controls), `POST /share/<int:letter_id>/create` and `POST /share/<int:letter_id>/off` (owner, login and CSRF token). Owner routes return 404 for someone else's letter. |
| 6 | **Token-scoped scan route.** The page must belong to the letter that the token opens. Anything else gets the bad-link page. Bytes come through the `storage` interface from the deployment work (local disk in tests, Blob in production), never from a path in the URL. The response has the right content type and `X-Content-Type-Options: nosniff`. |
| 7 | **Headers on every shared response:** `X-Robots-Tag: noindex, nofollow`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store` (so turning off takes effect at once), plus the `noindex` meta in the shell. |
| 8 | **Abuse limit on bad links.** Bad-link responses are limited per visitor with `ratelimit.allow("bad-link", ...)`, default 30 per minute, then 429. This slows token guessing, though a 256-bit token cannot be guessed anyway. |
| 9 | The shared view always shows the relative's view, even to the owner. There is no special case. |
| 10 | Transcription text goes through the `flagged` filter from `uncertain-words`, so flags show as underlined words, with the one-line key when any exist. No counts or banners. |
| 11 | Status line wording: Draft is "Transcribed by software; not yet checked", Reviewed is "Checked by the owner", no text at all is "Not transcribed yet". |
| 12 | Dates read "Dec 12, 2026". A helper tolerates empty and badly formed stored dates (the column is free text). The heading drops missing parts with their joining word, and falls back to "A shared letter". |
| 13 | Owner pages gain the "Shared" or "Not shared" marker on the index and details, and a Share link on details. Delete copy for a shared letter appends "Its link will stop working." Deleting a letter deletes its `ShareLink` row (relationship cascade). |
| 14 | The relative's page has no magnifier. Tapping a scan opens it full size in a new tab with `rel="noopener noreferrer"`. PDFs show "Open page n (PDF)". |
| 15 | Copy and Share controls need JavaScript. Without it the link field is still visible and selectable. |

## Tech Stack

Flask, Flask-SQLAlchemy, Postgres (SQLite in tests until the deployment work lands), the `storage` interface, the design-system shell, vanilla JS. No new dependencies.

## Commands

```
Test all:  .venv/bin/python -m pytest tests/ -v
Test one:  .venv/bin/python -m pytest tests/test_share.py -v
JS tests:  node --test tests/js/
Schema:    .venv/bin/python scripts/init_db.py      # creates share_links; test database only unless approved
Run app:   .venv/bin/flask --app app run --debug
```

## Project Structure

```
models.py                    → add ShareLink; Letter.share = relationship(..., uselist=False, cascade="all, delete-orphan")
sharing.py                   → make_token, create_link, turn_off, link_for (the owner's current link), find_letter_by_token, heading_for, status_for, format_date
app.py                       → the five routes above, bad_link_response(), shared-response headers
templates/shared_letter.html → extends shell.html; heading, status, key, pages, notes placeholder
templates/bad_link.html      → screen 12, one text for every case
templates/share.html         → screen 11, extends the owner layout
static/share.js              → Copy link and Share; falls back to selecting the field
scripts/init_db.py           → picks up the new table
tests/test_share.py, tests/js/share.test.mjs → new
```

## Code Style

```python
TOKEN = re.compile(r"^(\d+)-(\d+)-([A-Za-z0-9_-]{43})$")


def make_token(letter_id, generation):
    """The link's token. It is recomputed each time, so nothing secret is stored."""
    key = current_app.config["SECRET_KEY"].encode()
    digest = hmac.new(key, f"share-link:{letter_id}:{generation}".encode(), hashlib.sha256).digest()
    return f"{letter_id}-{generation}-{base64.urlsafe_b64encode(digest).decode().rstrip('=')}"


def find_letter_by_token(token):
    """The letter this token opens, or None. Off, replaced, made-up and malformed tokens all give None."""
    match = TOKEN.match(token or "")
    letter_id, generation = (int(match[1]), int(match[2])) if match else (0, 0)
    link = db.session.execute(db.select(ShareLink).filter_by(letter_id=letter_id)).scalars().first()
    expected = make_token(letter_id, generation)  # always computed, so timing does not reveal which case failed
    good = bool(match) and hmac.compare_digest(expected, token) and link is not None \
        and link.active and link.generation == generation
    return link.letter if good else None
```

## Testing Strategy

- **Model and helpers:** create, turn off, create again gives a different token and the old one finds nothing; one row per letter; deleting a letter deletes its link; the owner's current link is recomputed identically each time; **no token or `mac` is written to any table** (a test reads the row and finds neither); a token made with a different `SECRET_KEY` finds nothing; tampering with any one character, or swapping the letter id or generation, finds nothing.
- **Bad link, indistinguishable:** unknown token, turned-off token, replaced token and a very long or odd token all return byte-identical 404 bodies and the same headers.
- **Shared view:** heading rule with all, some and no parts; each status line; flags underlined with the key shown only when flags exist; a letter with no pages; a page with no transcription; escaped output for hostile sender, recipient and transcription text.
- **Scan route:** serves a page of this letter; a page of a different letter returns the bad-link page; a turned-off token returns the bad-link page; bytes come from the storage interface; `nosniff` and content type set.
- **Headers:** `noindex`, no-referrer and no-store on shared pages and scans.
- **Owner routes:** create, turn off and create-new need a login and a CSRF token; someone else's letter is 404; Shared marker on index and details; a letter with no pages cannot create (message "Add at least one page before sharing.").
- **Rate limit:** the 31st bad-link request in a minute from one visitor gets 429 and a different visitor does not.
- **JS test:** Copy falls back to selecting the field when the clipboard call fails; Share is hidden when the device cannot share.
- **Manual, in Chrome DevTools at 375px and 1280px:** open a link in a private window with no login; copy works; the phone share sheet opens (on a real phone, once); turn off, then reload the link in the other window and see the bad-link page.

## Boundaries

- **Always:** answer every bad token the same way; escape all letter data; check ownership on every owner route; send the shared headers.
- **Ask first:** running `init_db.py` against production; changing the table to add columns to `letters`; changing how tokens are made; changing the copy in `JOURNEY.md`; adding any outside link or script to the shared page.
- **Never:** reveal whether a letter exists; store a token or its `mac`; log tokens; put a token in a log line, a flash message or an error page; serve a file by a path from the URL; let a relative change a transcription; add analytics or outside requests to the shared page.

## Success Criteria

1. The owner can create, copy, share, turn off and re-create a link, and the state shown is always the true state.
2. A relative opens the link on a phone and a laptop with no login and sees the letter as `JOURNEY.md` screen 9 describes.
3. A turned-off, replaced, unknown and malformed link are indistinguishable (tested byte for byte).
4. A relative cannot reach any page scan that does not belong to their letter.
5. The shared pages are `noindex`, no-referrer and no-store.
6. Flags show as underlined words with the one-line key, and not at all when there are none.
7. Deleting a letter deletes its link; the index and details show "Shared" correctly.
8. Bad-link floods return 429 per visitor (tested).
9. The full suite passes.

## Open Questions

1. **Rate limit default:** 30 bad-link requests per minute per visitor. Fine, or different?
2. **Changing `SECRET_KEY` turns off every link** (decision 3). Fine? The alternative is showing the link only once at creation and storing a hash, so a lost link needs "Create a new link".
3. **`Cache-Control: no-store`** means every visit re-fetches the scans. Fine at this scale?
