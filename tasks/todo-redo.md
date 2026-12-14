# My to-do: rebuild the three features myself

Order: A (editable details) → B (search) → C (QR phone upload).
For every step: write the test first, watch it fail, write the code, watch it pass.
Run tests with `.venv/bin/python -m pytest tests/ -v`.
Reference specs: `SPEC-search.md`, `SPEC-qr-upload.md`. Tests must never touch the real `transcribe.db` or `uploads/` (see `tests/conftest.py`).

---

## A. Editable letter details (sender, recipient, date)

- [x] A1. Read `/submit` in `app.py` and `details.html`. Note how `status`, the tags and the transcriptions are read from the form.
  - [ ] the status is read with request.form.get., tags read with request.form.getlist, and the transcriptions are iterated through pages and each page's transcription is assigned to that page. 
- [x] A2. Write a test: log in, create a letter, POST `/submit` with new sender, recipient and date. Assert the letter changed. (Make a new file, `tests/test_details_metadata.py`.)
- [x] A3. Write a test: a POST that does NOT send those fields leaves them unchanged. This is the same rule `/submit` already uses for transcriptions.
- [x] A4. Write a test: another user can't edit your letter (the owner check should already stop it).
- [x] A5. Add the three inputs to `details.html`. The input names must match what the route reads. Pre-fill them from the letter and handle empty values.
- [x] A6. Update `/submit` to save the fields only when they were sent. Trim whitespace.
- [x] A7. Run the whole suite. In the browser, edit a letter, submit, reopen it, and check the values stuck.

**Done when:** all A-tests pass and you can edit all three fields on a real letter.

---

## B. Full-text search

- [x] B1. Read `SPEC-search.md` (Assumptions 1–10). Decide whether you agree with each. Write down any changes.
- [x] B2. Look up SQLite FTS5 in the docs: `CREATE VIRTUAL TABLE`, `MATCH`, `bm25`, `snippet`. In a scratch script, create a table and try some queries before touching the app.
- [ ] B3. Write the index setup: create the virtual table if it doesn't exist, and fill it from existing letters the first time. Call it at app startup, after `db.create_all()`.
- [ ] B4. Write `reindex_letter(letter_id)`: delete the letter's row, re-insert it from the letter, its pages and its tags. Test it directly.
- [ ] B5. Call reindex after every change to searchable text: upload (`create_letter_from_uploads`), `/submit`, `/autosave`. Add `remove_letter` to `/delete`. Keep each call in the same transaction as the change. Write one test per route.
- [ ] B6. Write the query builder. Never pass raw user input to `MATCH`. Tests: empty input, punctuation only, quotes, `AND`/`-`/`:` in the text, very long input, many words.
- [ ] B7. Write the search function. Always filter by the logged-in user's id in the SQL. Test that user A never sees user B's letters.
- [ ] B8. Change the home page: the search box becomes a `GET /?q=` form. Show only matching letters, best first. Show a "no matches" message with a way to clear.
- [ ] B9. Check the date and tag filters still work together with search.
- [ ] B10. Highlighting (the XSS-sensitive part): escape the text first, then wrap matches in `<mark>`. Write a test where a transcription contains `<script>` and confirm it is not executed.
- [ ] B11. Show highlighted snippets in the results table. On the details page (with `?q=`), show a read-only preview of the matches above the textarea.
- [ ] B12. Run the whole suite. Try it by hand with odd searches (`"`, `*`, `'`, emoji).

**Done when:** the Success Criteria in `SPEC-search.md` all hold.

---

## C. QR phone upload

- [ ] C1. Read `SPEC-qr-upload.md` (Decisions, Assumptions 2–11, Routes). Decide whether you agree.
- [ ] C2. Look at `create_letter_from_uploads` in `app.py`. It already does the validation and saving for the normal upload. Decide how the phone route will reuse it: images only, plus a way to run something just before the commit.
- [ ] C3. Add a `Pairing` model in `models.py`: token hash, user id, expiry, status (waiting / claimed / done), letter id. Store only the hash, never the raw token.
- [ ] C4. Write the token logic in a new module, with tests for each:
  - [ ] create a token (random, URL-safe, long) and store its hash
  - [ ] the token expires after the time you choose
  - [ ] claiming is atomic: one UPDATE that only succeeds if the status is still waiting and not expired. Test that a second claim fails.
  - [ ] release it back to waiting if the upload fails validation
  - [ ] mark done with the letter id on success
- [ ] C5. Add the routes (see the Routes table in the spec):
  - [ ] `POST /pair` (login required) returns the URL, the QR image and the status URL
  - [ ] `GET /m/<token>` shows the phone page (no login: the token is the credential)
  - [ ] `POST /m/<token>` claims the token, runs the upload as the pairing's user, marks it done
  - [ ] `GET /pair/<token>/status` (login and owner only)
  - [ ] unknown, expired and used tokens must all look the same
- [ ] C6. Phone pages: write standalone templates that don't extend `layout.html` (it loads a CDN, which would leak the URL). Add `Referrer-Policy: no-referrer` and `Cache-Control: no-store`. Give the camera input `accept="image/*" capture="environment" multiple`.
- [ ] C7. Make the 25 MB "too large" error show the phone page on `/m/` URLs, not the desktop upload page.
- [ ] C8. Desktop UI: an "Upload from phone" button on the upload page, the QR panel, a script that requests a pairing and polls the status every couple of seconds, then goes to the new letter. Show the `localhost` warning.
- [ ] C9. Install the QR library (check the spec for which one), add it to `requirements.txt`, and render the code as inline SVG on the server.
- [ ] C10. Run the whole suite.
- [ ] C11. Real-device check: laptop and phone on the same Wi-Fi, open the site at the laptop's `192.168.x.x` address, scan the code, send two photos, and confirm the letter appears with pages in order. Also try the link a second time (should say expired).

**Done when:** the Success Criteria in `SPEC-qr-upload.md` all hold.

---

## Finish

- [ ] Update `README.md` to match what you built (it still describes the old version).
- [ ] Remove or rewrite `SPEC-*.md` and the AI-made `tasks/*.md` if your course requires it.
- [ ] Commit each feature separately with a clear message.
