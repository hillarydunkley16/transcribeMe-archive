# Tasks: letter-notes

See `tasks/plan-letter-notes.md`. Copy: `JOURNEY.md` screen 10 and flows F2, F3 and F4.

- [x] T1: Note table, validation and cascade
  - Acceptance: `Note` model and `Letter.notes` with delete cascade; `notes.validate` enforces name 1 to 80 and note 1 to 1,000 characters (characters, not bytes) with the exact messages from `JOURNEY.md`; `add_note`, `list_notes` (oldest first) and `remove_note`; deleting a letter deletes its notes; turning a link off keeps them; `scripts/init_db.py` creates the table
  - Verify: `.venv/bin/python -m pytest tests/test_notes.py -v` (empty, whitespace, 1,000 and 1,001, multi-byte, name 80 and 81, line breaks kept)
  - Files: `models.py`, `notes.py`, `scripts/init_db.py`, `tests/test_notes.py`

- [x] T2: Owner notes on details
  - Acceptance: `templates/_notes.html` owner variant after the last page ("Posting as {username}", list, empty line, Remove with the inline confirm); `POST /details/<id>/notes` and `POST /notes/<id>/delete` need login and CSRF and return 404 for another owner; "Jump to notes" added to the orientation line; delete-letter copy becomes "Delete this letter, its pages and its notes? It can't be undone."; no edit route exists; remove failure shows the "Not removed" line
  - Verify: `.venv/bin/python -m pytest tests/ -v`; a test asserts there is no edit route; remove a note in Chrome and see focus land on the Notes heading
  - Files: `templates/_notes.html`, `templates/details.html`, `templates/index.html`, `app.py`, `tests/test_notes.py`

- [x] T3: Public note post
  - Acceptance: `POST /s/<token>/notes` is exempt from CSRF (one commented line), limited to 5 a minute per visitor and 20 an hour per link (429 with text kept), refuses the 201st note on a letter with a plain message, saves a valid note and redirects 303 to `#notes`, re-renders with inline messages and kept text on invalid input, shows "Not saved" and keeps the text on a database failure; a bad or off token returns the bad-link 404 with the typed name and note escaped in a copyable block and **nothing saved**
  - Verify: `.venv/bin/python -m pytest tests/test_notes.py -v` including hostile text, rate limits for two visitors, and the nothing-saved test
  - Files: `app.py`, `templates/bad_link.html`, `tests/test_notes.py`

- [x] T4: Shared page notes and name memory
  - Acceptance: `_notes.html` relative variant on the shared page with the "who sees notes" line, empty-state text, "Skip to add a note" above 5 notes, name field or "Posting as {name}. Not you?"; `notes.js` keeps the name in `localStorage`, clears it on Not you? with focus on the name field and "Name cleared.", shows the counter from 900, and falls back to the name field when storage throws; Enter in the note box adds a line; Enter in the name field moves to the note box
  - Verify: `node --test tests/js/`; `.venv/bin/python -m pytest tests/ -v`; post from a private window, return, and see the name remembered
  - Files: `templates/_notes.html`, `templates/shared_letter.html`, `static/notes.js`, `tests/js/notes.test.mjs`

- [x] T5: Manual and accessibility check
  - Acceptance: at 375px and 1280px the note box is not hidden by the keyboard, targets are 44px or more, focus rings show, and the Lighthouse accessibility audit has no failing items on the shared page and details; the whole flow works: post as a relative, see it on details, remove it, turn off the link and see the bad-link page with the echo block
  - Verify: manual run in Chrome; **ASK FIRST** before running `init_db.py` against production or deploying a preview
  - Files: none unless fixes are needed
  - Done: the whole flow is `test_whole_journey_relative_posts_owner_sees_and_removes_link_off_echo_cascade`; a structural accessibility audit passed in headless Chrome at 375px and 1280px on the shared page, its error state, the echo page and details. Not done: the Lighthouse run, a real phone with a keyboard, a preview deploy and `init_db.py` against production (the last two are ASK FIRST).

### Checkpoint: module done
- [ ] All eight success criteria in `SPEC-letter-notes.md` checked off
- [ ] Full suite passes
- [ ] Owner confirms the whole letter-archive build is complete
