# Tasks: share-links

See `tasks/plan-share-links.md`. Copy: `JOURNEY.md` screens 9, 11 and 12 and flow F1.

- [x] T1: ShareLink table, token logic and helpers
  - Acceptance: `ShareLink` model and `Letter.share` relationship with delete cascade; `sharing.make_token`, `create_link`, `turn_off`, `link_for`, `find_letter_by_token`, `heading_for`, `status_for`, `format_date`; create then off then create gives a different token and the old one finds nothing; no token or `mac` is stored; a different `SECRET_KEY`, a changed character, or a swapped id or generation finds nothing; heading drops missing parts and falls back to "A shared letter"; dates read "Dec 12, 2026" and tolerate bad stored values; `scripts/init_db.py` creates the table
  - Verify: `.venv/bin/python -m pytest tests/test_share.py -v`; `scripts/init_db.py` against the test database only
  - Files: `models.py`, `sharing.py`, `scripts/init_db.py`, `tests/test_share.py`

- [x] T2: Bad-link page, shared headers and limit
  - Acceptance: `bad_link_response()` returns the one 404 page for every bad case; shared responses carry `noindex`, `no-referrer` and `no-store`; bad-link requests are limited per visitor (default 30 a minute, then 429)
  - Verify: tests compare unknown, off, replaced and malformed tokens byte for byte (body and headers); the 31st request gets 429 and a different visitor does not
  - Files: `app.py`, `templates/bad_link.html`, `tests/test_share.py`

- [x] T3: Shared view and scan route
  - Acceptance: `GET /s/<token>` renders heading, explanatory line, status line, "N pages" and Jump to notes (2 or more pages), the flag key only when flags exist, each page with its label and scan beside the transcription through the `flagged` filter, and an empty notes slot; `GET /s/<token>/page/<id>` serves only a page of that letter, through `storage`, with the right content type and `nosniff`; PDF pages are "Open page n (PDF)"; scans open full size in a new tab with `rel="noopener noreferrer"`; hostile letter text is escaped
  - Verify: `.venv/bin/python -m pytest tests/ -v`; open a link in a private window at 375px and 1280px; no horizontal scroll; no request to another site
  - Files: `app.py`, `templates/shared_letter.html`, `tests/test_share.py`

- [x] T4: Owner share page
  - Acceptance: `GET /share/<id>`, `POST /share/<id>/create` and `/off` need login and a CSRF token and return 404 for another owner's letter; states as in screen 11 (not shared, no pages, creating, shared, copied, copy failed, turn-off confirm, turned off, error); the shown state is always reloaded from the database; `share.js` copies, shares where supported and otherwise selects the link
  - Verify: `.venv/bin/python -m pytest tests/ -v`; `node --test tests/js/`; try Copy and the turn-off confirm in Chrome
  - Files: `app.py`, `templates/share.html`, `static/share.js`, `tests/js/share.test.mjs`, `tests/test_share.py`

- [x] T5: Shared marker, Share link, delete copy
  - Acceptance: index and details show "Shared" or "Not shared"; details has a Share link; the delete confirm for a shared letter appends "Its link will stop working."; deleting a letter deletes its `ShareLink` row
  - Verify: `.venv/bin/python -m pytest tests/ -v` with a delete-cascade test
  - Files: `templates/index.html`, `templates/details.html`, `app.py`, `tests/test_share.py`

- [x] T6: End-to-end check and README
  - Acceptance: from details, create, copy, open in a private window, turn off, reload and see the bad-link page, create a new link and confirm the old one stays dead; README says changing `SECRET_KEY` turns off every link and logs everyone out
  - Verify: manual run in Chrome; **ASK FIRST** before checking on a Vercel preview or running `init_db.py` against production
  - Files: `README.md`
  - Done: whole journey covered by `test_whole_journey_create_open_turn_off_new_link` (owner and a cookie-less visitor) and the README note. Not done: a check on a Vercel preview and `init_db.py` against production (both ASK FIRST), and a manual run in a real private window and on a real phone.

### Checkpoint: module done
- [ ] All nine success criteria in `SPEC-share-links.md` checked off
- [ ] Full suite passes
- [ ] Owner confirms before `letter-notes` starts
