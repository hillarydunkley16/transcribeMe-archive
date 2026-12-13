# Tasks: csrf-and-limits

Precondition: deployment T11 merged into the base branch. See `tasks/plan-csrf-and-limits.md`.

## Phase 1: CSRF

- [x] T1: Wire in Flask-WTF, error handler and test fixtures
  - Acceptance: `Flask-WTF` pinned in `requirements.txt`; `csrf = CSRFProtect()` in `extensions.py` and `csrf.init_app(app)`; `WTF_CSRF_TIME_LIMIT = None`; a CSRF failure returns 400 with the apology page for HTML and `{"error": ...}` for JSON; default test client has CSRF off; `csrf_client` fixture has it on; the existing suite still passes
  - Verify: `.venv/bin/python -m pytest tests/ -v`; new test that a POST without a token to a protected route returns 400 under `csrf_client` and a test that `WTF_CSRF_TIME_LIMIT is None`
  - Files: `requirements.txt`, `extensions.py`, `app.py`, `tests/conftest.py`, `tests/test_csrf.py`

- [x] T2: Put the token in every HTML form
  - Acceptance: hidden `csrf_token` input in the forms for `/submit` (details and upload), `/upload`, `/delete/<id>`, `/login` and `/register`; each route returns 400 without a token and works with one under `csrf_client`
  - Verify: `.venv/bin/python -m pytest tests/test_csrf.py -v`; run the app, log in, register a second user, upload a letter, save details, delete it
  - Files: `templates/details.html`, `templates/index.html`, `templates/login.html`, `templates/register.html`, `templates/upload.html`, `tests/test_csrf.py`

- [x] T3: Put the token in every fetch call and exempt the phone routes
  - Acceptance: `layout.html` has `<meta name="csrf-token">`; `autosave.js`, `draft.js`, `pair.js` and the laptop upload JS send `X-CSRFToken`; the phone routes (`/m/<token>` and the upload-token and register-upload routes the deployment plan adds) are `csrf.exempt` with one comment line each saying why; a failing `/autosave` shows JSON `error`; tests confirm 400 without a token on `/autosave`, `/draft`, `/pair` and the laptop upload routes, and success without a token on each phone route
  - Verify: `.venv/bin/python -m pytest tests/ -v`; in the browser, type in a transcription box and see "Saved!", click Draft, click Phone upload and finish a phone upload
  - Files: `templates/layout.html`, `static/autosave.js`, `static/draft.js`, `static/pair.js`, the laptop upload JS, `app.py`, `tests/test_csrf.py`

### Checkpoint A: CSRF done
- [x] Full suite passes
- [x] **ASK FIRST:** deploy a preview (`vercel deploy`) and click through autosave, draft, delete, laptop upload and the phone QR flow with CSRF on (2026-12-13: all five worked on the preview)
- [x] Review with the owner before Phase 2

## Phase 2: Limiter

- [x] T4: Add the `rate_hits` table and `ratelimit.allow`
  - Acceptance: `RateHit` model (`bucket`, `key`, `created_at`); `scripts/init_db.py` creates it; `allow` allows up to `limit`, refuses the next, allows again after the window, keeps buckets and keys separate, does not record refused hits, and prunes old rows for its own bucket and key
  - Verify: `.venv/bin/python -m pytest tests/test_ratelimit.py -v` (tests pass `now` explicitly); `.venv/bin/python scripts/init_db.py` against the **test** database only
  - Files: `models.py`, `ratelimit.py`, `scripts/init_db.py`, `tests/test_ratelimit.py`

- [x] T5: Add the 429 response
  - Acceptance: `too_many_requests()` in `app.py` returns 429 with a `Retry-After` header and the plain-message apology page, or JSON `{"error": ...}` when the request wants JSON; a throwaway test route uses it with `ratelimit.allow`
  - Verify: `.venv/bin/python -m pytest tests/ -v`; tests cover HTML and JSON forms and the header
  - Files: `app.py`, `tests/test_ratelimit.py`

## Phase 3: Prove it

- [x] T6: Check separate limits per visitor on a preview (2026-12-13: laptop got 429 after 3 hits to a temporary route, phone on another address still got ok; route removed)
  - Acceptance: on a Vercel preview, one visitor is limited by a temporary limited route and a different visitor (different network or device) is not, which shows `ProxyFix` gives real addresses; the temporary route is removed afterwards
  - Verify: manual, using two devices or networks; note the result in the task
  - Files: `app.py` (temporary route, removed in the same task)
  - **ASK FIRST:** deploying the preview, and running `scripts/init_db.py` anywhere but the test database

### Checkpoint B: module done
- [x] Full suite passes (329 on the autosave-status merge; 628 Python and 56 JS on main at ba2b5be per the later build)
- [x] All eight success criteria in `SPEC-csrf-and-limits.md` checked off (see Results in the spec)
- [x] `letter-notes` and `share-links` can import `ratelimit.allow` and `too_many_requests`
- [x] Owner confirms before `design-system` and `owner-ui-refresh` start
