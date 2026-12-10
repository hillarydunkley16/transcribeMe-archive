# Spec: Phone upload via QR code

## Objective

Let a user photograph a letter with their phone and have it appear on the computer as a letter, without logging in on the phone. The upload page shows a QR code, the phone scans it and opens a camera page, and the desktop page jumps to the new letter when the photos arrive.

**User:** a logged-in Letter Archive user on a computer, with a phone on the same Wi-Fi.

**User story:** On the upload page I click "Upload from phone". A QR code appears. I scan it, take three photos of a letter, tap Send, and the desktop page opens the new three-page letter, where I can type the sender, recipient and date and start transcribing.

### Decisions (agreed)

| Topic | Decision |
|---|---|
| Phone reaches the app | Same Wi-Fi. The QR URL is built from the address the desktop page was opened at (`request.host_url`). No config setting |
| QR image | Python `segno`, rendered by the server as inline SVG. The pairing URL never goes to a third party |
| Metadata | The phone page has no sender/recipient/date fields. They are filled in on the desktop, on the letter's details page |
| Session scope | One pairing = one letter, then the token is spent. Any number of photos in one submit, same multi-image rules as desktop |

### Assumptions (please confirm or correct)

1. **The details page gets editable sender, recipient and date.** Today it only displays them. They become inputs inside the existing `/submit` form; `/submit` updates them only when the form sent them, the same rule it uses for transcriptions. This also fixes the same gap for desktop letters. Searching already covers these fields and `/submit` already reindexes.
2. **Phone uploads are images only** (PNG/JPG). A PDF sent to the phone route is rejected with the usual message. Phones don't produce PDFs from the camera input.
3. **A new `pairings` table.** `db.create_all()` adds it without touching existing tables, so there is no migration. Columns: `id`, `token_hash`, `user_id`, `expires_at`, `status` (`waiting` / `claimed` / `done`), `letter_id` (nullable). Only the **SHA-256 hash** of the token is stored, so a copy of the database can't be used to upload as someone.
4. **Token:** `secrets.token_urlsafe(32)` (256 bits). Expires after **10 minutes**. Not guessable, so no rate limiting.
5. **Spending the token is atomic:** a single `UPDATE ... SET status='claimed' WHERE token_hash=? AND status='waiting' AND expires_at > now`. Only the request that changes one row may continue. A second tab or a double tap gets "link already used". If the upload then fails validation, the token goes back to `waiting` so the phone can retry inside the 10 minutes. On success it becomes `done` with the new `letter_id`.
6. **Upload logic is shared, not copied.** The validation and saving in `upload()` moves into one helper used by both routes (`create_letter_from_uploads`). Desktop behaviour must not change, and the existing upload tests prove it.
7. **The phone page is minimal and leaks nothing.** It does not extend `layout.html` (which loads Bootstrap from a CDN, so the browser would send the CDN the `/m/<token>` URL as a Referer). It sends `Referrer-Policy: no-referrer` and `Cache-Control: no-store`, and loads no outside scripts or styles.
8. **Unknown, expired and used tokens all look the same** to the phone: one "This link has expired. Generate a new code on your computer." page (404), so a token can't be probed for state.
9. **The status endpoint needs login and ownership.** `GET /pair/<token>/status` returns the letter id only to the user who created the pairing. The phone never learns the letter id.
10. **Size limit:** the existing 25 MB request cap applies, so roughly 4 to 8 full-resolution phone photos per submit. The 413 handler must answer the phone page in the phone page's own words (it currently renders `upload.html`).
11. **Localhost warning:** if the desktop page was opened as `localhost` or `127.0.0.1`, the QR would point the phone at itself. The panel shows the URL as text plus a note: "Open this site by your computer's Wi-Fi address (for example 192.168.1.20:5000) so your phone can reach it."

## Tech Stack

- Python 3.13, Flask 3.1, Flask-SQLAlchemy, SQLite
- **New dependency:** `segno` (pure Python, no dependencies of its own), pinned in `requirements.txt`
- Plain JS (`fetch` + `setInterval`) on the desktop page; no JS needed on the phone page

## Commands

```
Activate:   source .venv/bin/activate
Install:    .venv/bin/pip install segno && .venv/bin/pip freeze | grep -i segno   # then pin it in requirements.txt
Dev (LAN):  flask --app app run --debug --host 0.0.0.0
Test:       .venv/bin/python -m pytest tests/ -v
```

## Project Structure

```
app.py                       → routes /pair, /m/<token>, /pair/<token>/status; upload() uses the shared helper; /submit takes sender, recipient, date
pairing.py                   → New: create_pairing, claim_pairing, release_pairing, finish_pairing, pairing_status, qr_svg
models.py                    → New Pairing model
templates/upload.html        → "Upload from phone" button and QR panel
templates/details.html       → sender, recipient, date become inputs
templates/phone_upload.html  → New: standalone camera page (no layout.html)
templates/phone_message.html → New: standalone "sent" and "expired" pages
static/pair.js               → New: request a pairing, show the QR, poll, redirect
tests/test_pairing.py        → New
tests/test_details_metadata.py → New
requirements.txt             → add segno
```

### Routes

| Route | Auth | Purpose |
|---|---|---|
| `POST /pair` | login | Create a pairing. Returns JSON `{url, svg, status_url, expires_in}`; the raw token appears only inside `url` and `status_url` |
| `GET /m/<token>` | token | Phone camera page (`<input type="file" accept="image/*" capture="environment" multiple>`) |
| `POST /m/<token>` | token | Claim the token, run the shared upload helper as the pairing's user, mark `done` |
| `GET /pair/<token>/status` | login + owner | JSON `{status: "waiting" \| "done" \| "expired", letter_id}` |

## Code Style

Match `app.py`: Flask routes, SQLAlchemy `text()` or `db.select(...)` with bound parameters, validation before any write, errors as a rendered template with a 4xx status, no new debug `print` calls.

```python
def claim_pairing(token):
    """Spend a waiting, unexpired token. Returns the pairing's user_id, or None if it can't be used."""
    result = db.session.execute(text("""
        UPDATE pairings SET status = 'claimed'
        WHERE token_hash = :hash AND status = 'waiting' AND expires_at > :now
    """), {"hash": hash_token(token), "now": utcnow()})
    if result.rowcount != 1:
        db.session.rollback()
        return None
    db.session.commit()
    return db.session.scalar(text("SELECT user_id FROM pairings WHERE token_hash = :hash"), {"hash": hash_token(token)})
```

- The raw token is never logged, never stored, and never put in an error message.
- Compare by hash lookup only; no string comparison of tokens in Python.

## Testing Strategy

- **Framework:** pytest + Flask test client, reusing `tests/conftest.py` (temp DB and uploads, real-data guard).
- **Levels:** route-level for the flow and the security cases; pure-function tests for the token and expiry helpers. Expiry is tested by editing the row's `expires_at`, not by sleeping.
- **Cases:**
  - `POST /pair` needs login; returns a URL on this host, an SVG, and stores only a hash (the raw token is not in the database)
  - the phone page loads without login and sends `Referrer-Policy: no-referrer` and `Cache-Control: no-store`
  - phone submit of 3 images → one letter, 3 pages in natural filename order, owned by the pairing's user; status becomes `done` with that `letter_id`; the new letter is searchable
  - the token is spent: a second submit and a reload both give the expired page; nothing extra is saved
  - two concurrent claims → exactly one wins (call `claim_pairing` twice)
  - expired token → expired page on GET and POST, nothing saved
  - unknown token and used token look identical (same status code and body)
  - a bad image in the batch → whole upload rejected, nothing saved, token usable again, message names the file
  - a PDF sent to the phone route → rejected, nothing saved
  - no files → "Please choose a file."
  - status endpoint: needs login; another user gets 404 for a token that isn't theirs; shows `waiting` → `done`; reports `expired` after expiry
  - the phone cannot read the letter: `GET /details` and `/upload/<path>` still need a login session
  - a 413 on the phone route renders the phone page, not `upload.html`
  - details page: sender, recipient and date can be edited via `/submit`, are saved, and are searchable; a missing field in the form leaves the old value alone; another user's letter still can't be edited
  - desktop upload behaviour is unchanged (existing `tests/test_upload.py` still passes untouched)

## Boundaries

- **Always:** store only the token hash; spend the token with one atomic UPDATE; validate every file before writing anything; run the tests before saying it's done
- **Ask first:** adding any dependency besides `segno`; changing existing table columns; changing the expiry or making a token reusable; letting the phone route accept PDFs
- **Never:** log or store a raw token; send a pairing URL to a third-party service; load external scripts, styles or fonts on the phone page; run tests against the real `transcribe.db` or `uploads/`; weaken the owner checks in `details()`, `view_file()`, `/submit`, `/autosave`, `/delete`; give the phone any access beyond one upload

## Build Order

Each step is testable on its own and ends with the full suite passing.

1. **Editable metadata on the details page** (assumption 1). Independent of everything below and useful by itself.
2. **Shared upload helper.** Move the validation and saving out of `upload()` with no behaviour change. The existing upload tests are the proof.
3. **Pairing core:** `Pairing` model, `pairing.py`, tests for token, expiry, atomic claim.
4. **Routes:** `/pair`, `/m/<token>` (GET and POST), `/pair/<token>/status`, with templates and the 413 handling.
5. **Desktop UI:** the button, QR panel, polling, redirect, localhost note (`static/pair.js`).
6. **Real-device check** by you: two devices on the same Wi-Fi.

## Success Criteria

- [x] Clicking "Upload from phone" shows a scannable QR code and the URL as text
- [x] Scanning it on a phone on the same Wi-Fi opens a page with a working camera input, with no login
- [x] Photos sent from the phone become one letter, pages in filename order, owned by the desktop user
- [x] The desktop page opens that letter by itself within a few seconds of the upload
- [x] The link works once; reusing it, an expired link and a made-up link all give the same "expired" page
- [x] Only the token's hash is in the database; the phone page sets no-referrer and no-store and loads nothing external
- [x] A bad image rejects the whole upload, saves nothing, and lets the phone retry
- [x] Sender, recipient and date are editable on the details page and are searchable
- [x] Desktop uploads behave exactly as before
- [x] `.venv/bin/python -m pytest tests/ -v` passes and leaves `transcribe.db` and `uploads/` unchanged

## Resolved Questions

All five approved: editable sender/recipient/date on the details page as part of this work; new `pairings` table; delete pairing rows older than a day when a new one is made; phone uploads are images only; a letter uploaded after the desktop tab closed simply shows up on the home page.

## Implementation notes

- A camera input with `capture` takes one shot at a time, so the phone page keeps each shot in a small inline script and sends them all with one Send.
- The phone route reads `request.files` before spending the token, so a too-large upload (413) doesn't burn the link.
