# Tasks: owner-ui-refresh

See `tasks/plan-owner-ui-refresh.md`. Copy for every state is in `JOURNEY.md`; look is in `DESIGN.md`.

- [ ] T1: Owner layout, nav and POST logout
  - Acceptance: `templates/owner.html` loads the design-system CSS (not Bootstrap), has a one-row nav that never collapses with 44px links, a flash line that is absent when empty, and no footer; Log Out is a POST button with the CSRF token; `GET /logout` returns 405; `POST /logout` without a token returns 400
  - Verify: `.venv/bin/python -m pytest tests/test_owner_pages.py -v`; open the nav at 375px and 1280px
  - Files: `templates/owner.html`, `templates/_nav.html`, `templates/_flash.html`, `app.py`, `tests/test_owner_pages.py`

- [ ] T2: Apology page and Go back
  - Acceptance: apology shows the message as escaped text with a "Go back" link; no image and no request to another site; `back_target()` uses the referrer only when its host is this site, otherwise the index; the memegen code in `apology()` is removed
  - Verify: tests for same-host, foreign-host, missing and malformed referrers; `.venv/bin/python -m pytest tests/ -v`
  - Files: `templates/apology.html`, `app.py`, `tests/test_owner_pages.py`

- [ ] T3: Login and register
  - Acceptance: visible labels, correct `autocomplete` values, a Register link on login and a Log in link on register, on `owner.html`; behavior and field names unchanged
  - Verify: existing auth tests pass; render tests for labels and links; Lighthouse accessibility audit
  - Files: `templates/login.html`, `templates/register.html`, `tests/test_owner_pages.py`

- [ ] T4: Index and inline delete confirm
  - Acceptance: stacked entries on phone and a table from 768px; the "no letters" and "search finds nothing" states with Upload button and Clear the search; "Not transcribed yet" snippet; Delete uses the inline confirm with the copy "Delete this letter and its pages? It can't be undone." and no browser `confirm()`; delete is a POST with the CSRF token; the `Shared` marker slot is left for `share-links`
  - Verify: `.venv/bin/python -m pytest tests/ -v`; search, tag filter and delete still work in the browser; no horizontal scroll at 375px
  - Files: `templates/index.html`, `static/owner.js`, `tests/test_owner_pages.py`

- [ ] T5: Details
  - Acceptance: "All letters" link; "N pages." orientation line; "Page n of N" labels; image above text on phone and side by side from 768px; PDF pages as "Open page n (PDF)" on phone; laptop advisory line on phone; status line beside Update details; autosave shows "Saving", "Saved" and "Not saved" with the next step; no-pages and no-transcription states; autosave endpoint and payload unchanged; hooks (plain containers with ids) left for the uncertain-word count, "Jump to notes", "Shared" marker and notes section
  - Verify: `.venv/bin/python -m pytest tests/ -v`; autosave test; check a PDF letter and a 6-page letter at 375px and 1280px; keyboard does not hide the focused box
  - Files: `templates/details.html`, `static/autosave.js`, `static/owner.js`, `tests/test_owner_pages.py`

### Checkpoint A: details ready
- [ ] Tell `uncertain-words` Part B, `share-links` and `letter-notes` which hook ids exist on details
- [ ] Owner reviews details on a phone-width window

- [ ] T6: Upload
  - Acceptance: labelled fields; "Uploading" state with the keep-open line; "Choose at least one file"; errors keep the entered sender, recipient and date; real tag choices instead of Apple and Banana; the phone panel states from `JOURNEY.md` screen 3; upload behavior unchanged
  - Verify: existing upload and pairing tests pass; manual PDF, image and phone-panel run
  - Files: `templates/upload.html`, `static/pair.js`, `static/tags.js`, `static/owner.js`, `tests/test_owner_pages.py`

- [ ] T7: Phone capture and message pages
  - Acceptance: both pages extend the bare shell with the `.capture` variant; file button is keyboard-focusable; the expired-link text tells the owner how to get a new code; no margin track, legend lines or nav; same routes and tokens
  - Verify: existing pairing tests pass; run the QR flow on a preview from a real phone (**ASK FIRST** before deploying)
  - Files: `templates/phone_upload.html`, `templates/phone_message.html`, `app.py` (message text only), `tests/test_pairing.py`

- [ ] T8: Remove Bootstrap and the old layout
  - Acceptance: `layout.html` (old), the Bootstrap links, `index.css` and the validator footer are gone; `owner.html` is renamed `layout.html` and every template extends it; a grep test finds no Bootstrap class or CDN link in `templates/` or `static/`
  - Verify: `.venv/bin/python -m pytest tests/ -v`; Lighthouse accessibility audit on every owner page at 375px with no failing items
  - Files: `templates/`, `static/index.css`, `tests/test_owner_pages.py`

### Checkpoint B: module done
- [ ] All nine success criteria in `SPEC-owner-ui-refresh.md` checked off
- [ ] Owner confirms before `share-links` starts
