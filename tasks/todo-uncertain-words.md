# Tasks: uncertain-words

See `tasks/plan-uncertain-words.md`. Part A needs `design-system` done. Part B needs `owner-ui-refresh`'s details task merged.

## Part A: parser and script (no template changes)

- [ ] T1: Python parser and `flagged` filter
  - Acceptance: `flags.find`, `count` and `render` follow the flag rule (guess and `[illegible]` forms); a guess renders as its bare word in `<span class="flag">`, `[illegible]` keeps its brackets; all other text is escaped; registered as the `flagged` Jinja filter; every case in `tests/fixtures/flag_cases.json` passes
  - Verify: `.venv/bin/python -m pytest tests/test_flags.py -v`; the safety test shows `<script>` inside and outside a flag comes out escaped and the only added tag is `<span class="flag">`
  - Files: `flags.py`, `app.py` (filter registration only), `tests/fixtures/flag_cases.json`, `tests/test_flags.py`

- [ ] T2: JavaScript logic
  - Acceptance: `static/flags.js` exports pure functions `findFlags`, `countFlags`, `markChecked(text, flag)` and `nextFlag(pages, current)`; they pass the same shared cases as T1; `markChecked` removes only that marker and refuses an `[illegible]` flag; `nextFlag` wraps from the last flag to the first and moves across pages; the list model returns the first 10 flags and the "Show all N" total
  - Verify: `node --test tests/js/`
  - Files: `static/flags.js`, `tests/js/flags.test.mjs`

### Checkpoint A
- [ ] Full suite and `node --test tests/js/` pass
- [ ] `share-links` can call `{{ page.transcription | flagged }}`
- [ ] No change to the database, `drafting.py`, `search.py` or any route

## Part B: owner's editor (after `owner-ui-refresh`)

- [ ] T3: Orientation line and mount points
  - Acceptance: the details page shows "N pages. M uncertain words." from the saved text, a **Next uncertain word** button when M > 0, and a mount point for the Words to check list; with no flags none of the count, button or list appears; setting the letter to Reviewed does not change M
  - Verify: `.venv/bin/python -m pytest tests/ -v` with route tests for two flags, none, and Reviewed
  - Files: `templates/details.html`, `app.py` (pass the count only), `tests/test_flags.py`

- [ ] T4: List and buttons in the browser
  - Acceptance: the Words to check list shows the first 10 flags, then "Show all N"; tapping a word focuses the textarea and selects that marker and scrolls to it; **Mark checked** removes the brackets, autosave saves it, the count drops and the status says "Word checked. N uncertain words left."; no Mark checked on `[illegible]`; **Next uncertain word** moves across pages and wraps; all targets are 44px
  - Verify: in Chrome at 375px and 1280px, check a letter with 12 flags; reload and confirm checked words stay checked; `node --test tests/js/`; `.venv/bin/python -m pytest tests/ -v`
  - Files: `static/flags.js`, `templates/details.html`

### Checkpoint B: module done
- [ ] All seven success criteria in `SPEC-uncertain-words.md` checked off
- [ ] Owner reviews on a phone-width window before `share-links` shows flags to relatives
