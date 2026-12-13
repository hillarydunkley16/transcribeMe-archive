# Spec: csrf-and-limits

Module of `SPEC-letter-archive.md`. Depends on no other module. `owner-ui-refresh`, `share-links` and `letter-notes` depend on it.

**Hosting assumption:** the app is deployed on Vercel as serverless functions (`SPEC-deployment.md`, `tasks/plan-deployment.md`). That shapes the limiter (see decision 6) and the order of work (see "Order of work").

## Objective

Close two gaps before public pages exist:

1. **CSRF.** Today any other website can make a logged-in owner's browser POST to `/delete/<id>`, `/submit`, `/upload`, `/draft`, `/pair` or `/autosave`. After this module, every POST that relies on the login session must carry a valid token.
2. **Abuse limits.** Give later modules one small, tested way to say "no more than N of these in W seconds", so public note posts and bad-link guesses can be limited.

**Users:** the owner (sees nothing new except a clearer message if a page was open too long) and later modules (call the limiter).

### Decisions and assumptions (correct me now)

| # | Decision |
|---|---|
| 1 | Use **Flask-WTF `CSRFProtect`**, not hand-rolled code (approved). Adds `Flask-WTF` to `requirements.txt`. |
| 2 | The token is kept in the session. After the deployment work the session is a signed cookie, so no server-side session storage is needed. `WTF_CSRF_TIME_LIMIT = None`, so a token lasts as long as the login session. The default of 1 hour would break autosave on a long editing session. Needs `SECRET_KEY` set (the deployment plan does this in T7). |
| 3 | HTML forms send the token in a hidden field. `fetch` calls send it in an `X-CSRFToken` header, read from a `<meta name="csrf-token">` tag in `layout.html`. This covers `/autosave`, `/draft`, `/pair`, and the laptop's upload-token and register-upload requests that the deployment plan adds. |
| 4 | **Exempt, one named and commented line each:** the phone routes, because the phone has no login session and the pairing token is its credential. Today that is `POST /m/<token>`. After deployment it also includes the phone's upload-token route and its register-upload route. Public note posts in `letter-notes` are exempt too, because CSRF only matters when the browser sends an ambient credential. They are covered by the rate limiter instead. |
| 5 | `/login` and `/register` are protected (blocks login CSRF). |
| 6 | The rate limiter keeps its counts in **Postgres**, in a small `rate_hits` table (`bucket`, `key`, `created_at`). An in-memory counter does not work on Vercel, because requests land on different short-lived instances that share nothing. Each limited request does one count and one insert. That is fine, since only public posts and bad-link hits are limited. No new dependency. |
| 7 | Client key is `request.remote_addr`. On Vercel this is only correct after `ProxyFix` (trust one proxy) from deployment T7. Without it every visitor looks like Vercel's proxy and shares one limit. |
| 8 | A failed CSRF check returns **400** with a plain message. HTML requests get the apology page. JSON requests get `{"error": ...}` so the existing JS shows it. A limited request returns **429** with a `Retry-After` header and the same split. |
| 9 | `/logout` stays a GET here. Making it a POST is left to `owner-ui-refresh`, so the nav is edited once. (The risk is only that another site can log you out.) |
| 10 | The limit is soft: two requests at the same instant can both pass. That is acceptable for abuse control at this scale. |

## Order of work

Both the deployment plan and this module rewrite `tests/conftest.py`, the upload templates and the upload JS. To avoid redoing work, build `csrf-and-limits` **after deployment task T11** (laptop and phone upload on Blob), on a branch that already has Postgres and signed sessions. The rate limiter needs Postgres, and the CSRF header must go into the new upload code once, not twice. If the CS50 deadline forces an earlier order, the CSRF half can ship first on the current SQLite and filesystem sessions, and the limiter half waits for Postgres.

## Tech Stack

Python 3, Flask 3.1.3, Flask-SQLAlchemy 3.1.1, Postgres (Neon), pytest 9.2.0 (existing or from the deployment work). New: `Flask-WTF`, used only for `CSRFProtect` and `generate_csrf` (pin the current release when installing).

## Commands

```
Install:  .venv/bin/pip install Flask-WTF && .venv/bin/pip freeze | grep -i flask-wtf   # then pin it in requirements.txt
Test all: .venv/bin/python -m pytest tests/ -v
Test one: .venv/bin/python -m pytest tests/test_csrf.py tests/test_ratelimit.py -v
Run app:  .venv/bin/flask --app app run --debug
Schema:   .venv/bin/python scripts/init_db.py      # creates the rate_hits table (script comes from deployment T5)
```

## Project Structure

```
extensions.py        → add `csrf = CSRFProtect()` next to `db`
models.py            → add `RateHit` (bucket, key, created_at)
ratelimit.py         → new: the limiter (uses db and RateHit)
app.py               → csrf.init_app(app); WTF_CSRF_TIME_LIMIT; errorhandlers for CSRFError and 429; csrf.exempt on the phone routes
templates/layout.html→ <meta name="csrf-token" content="{{ csrf_token() }}">
templates/*.html     → hidden csrf_token input in every session-bound POST form (details, index delete, login, register, upload)
static/autosave.js, draft.js, pair.js, and the upload JS → add X-CSRFToken header to fetch
tests/conftest.py    → keep CSRF off in the default client; add `csrf_client` fixture with it on
tests/test_csrf.py, tests/test_ratelimit.py → new
```

Phone pages (`phone_upload.html`, `phone_message.html`) get no token.

## Code Style

Match the existing files: plain functions, docstrings that say why, small modules, `snake_case`. The limiter's shape:

```python
"""A small rate limiter that keeps its counts in the database, so it works across serverless instances."""
import time

from sqlalchemy import delete, func, select

from extensions import db
from models import RateHit


def allow(bucket, key, limit, window_seconds, now=None):
    """Record one hit and say whether it is within `limit` hits per `window_seconds`.

    A refused hit is not recorded, so waiting out the window always works.
    """
    now = int(time.time()) if now is None else now
    cutoff = now - window_seconds
    match = (RateHit.bucket == bucket) & (RateHit.key == key)
    db.session.execute(delete(RateHit).where(match & (RateHit.created_at <= cutoff)))
    recent = db.session.scalar(select(func.count()).select_from(RateHit).where(match))
    if recent >= limit:
        db.session.commit()
        return False
    db.session.add(RateHit(bucket=bucket, key=key, created_at=now))
    db.session.commit()
    return True
```

A route uses it like this (`letter-notes` will write the real one):

```python
if not ratelimit.allow("note-post", request.remote_addr, limit=5, window_seconds=60):
    return too_many_requests()
```

`too_many_requests()` is defined in `app.py` here: 429, `Retry-After`, apology page or JSON.

## Testing Strategy

pytest with Flask's test client, against the same test database setup as the rest of the suite (Postgres once the deployment work lands).

- **Default `client` stays CSRF-off** (`WTF_CSRF_ENABLED = False` in the `app` fixture), so the existing tests keep testing what they test.
- **`csrf_client`** fixture turns CSRF on. `tests/test_csrf.py` covers each protected route: POST with no token → 400; wrong token → 400; right token (read from the page's meta tag) → normal result. Each phone route works with no token.
- **JSON paths:** a failing `/autosave` returns JSON with `error`, not HTML.
- **Long session:** `WTF_CSRF_TIME_LIMIT is None`, so a token still works after more than an hour.
- **Limiter tests** pass `now` explicitly: allows up to the limit, refuses the next, allows again after the window, keeps buckets and keys separate, refused hits are not recorded, old rows are pruned.
- **429 handler:** a route over its limit returns 429 with `Retry-After`, in HTML or JSON form as appropriate.
- **On a Vercel preview (once):** edit a letter and autosave still says "Saved!"; delete from the index works; the phone QR upload works; hitting a limited route past its limit gives 429 for one visitor and not for a different one (proves `ProxyFix` is giving real addresses).

Coverage target: every route in the protected list has a no-token test. No percentage number.

## Boundaries

- **Always:** run the full test suite before each commit. Keep each `csrf.exempt` to one line with a comment saying why. Use the same plain message wording for every CSRF failure.
- **Ask first:** adding any dependency other than Flask-WTF. Exempting any further route. Changing session type or lifetime. Running `init_db.py` against the production database.
- **Never:** put the token in a URL or GET parameter. Disable CSRF in production config. Log token values or visitor addresses beyond the `rate_hits` row. Weaken existing tests to make them pass. Point tests at the production database (the deployment plan's `TEST_DATABASE_URL` guard stays).

## Success Criteria

1. Every session-bound POST route (`/submit`, `/upload`, `/delete/<id>`, `/autosave`, `/draft`, `/pair`, `/login`, `/register`, plus the laptop's upload-token and register-upload routes) returns 400 without a valid token and works with one.
2. The phone routes work with no token and are the only exempt routes in this module.
3. Autosave, drafting, laptop upload and phone pairing work on a Vercel preview with CSRF on.
4. A token still works after more than an hour in the same session.
5. `ratelimit.allow` meets all the limiter tests above, and a route can return 429 with `Retry-After` using `too_many_requests()`.
6. Two different visitors do not share a limit on the preview (`ProxyFix` check).
7. The existing test suite passes unchanged, plus the new tests.
8. `requirements.txt` pins Flask-WTF, and `init_db.py` creates `rate_hits`.

## Open Questions

1. **Order.** Build this after deployment T11, as recommended above, or sooner (CSRF half first on the current stack)?
2. `/logout` stays a GET until `owner-ui-refresh`. Is that fine?

## Results (2026-12-13)

| # | Criterion | Result |
|---|---|---|
| 1 | Session-bound POST routes return 400 without a token and work with one | Pass: `tests/test_csrf.py`, including `/autosave-status` and the direct-upload routes |
| 2 | Phone routes work without a token and are the only exempt routes | Pass: `/m/<token>` and `/m/<token>/direct` are exempt, tested |
| 3 | Autosave, drafting, laptop upload and phone pairing work on a preview with CSRF on | Pass: owner clicked through all five on a preview, including delete |
| 4 | A token works after more than an hour | Pass: `WTF_CSRF_TIME_LIMIT = None`, tested |
| 5 | `ratelimit.allow` meets the limiter tests; `too_many_requests()` returns 429 with `Retry-After` | Pass: `tests/test_ratelimit.py`; the limiter is now used by the bad-link and notes routes |
| 6 | Two visitors do not share a limit on the preview | Pass: laptop got 429 after 3 hits, phone on another address still got 200 |
| 7 | Existing tests pass unchanged, plus new tests | Pass with one change: `test_upload_details_and_delete_work_with_tokens` was updated for the redirect after upload |
| 8 | `requirements.txt` pins Flask-WTF; `init_db.py` creates `rate_hits` | Pass: `Flask-WTF==1.2.2`; `create_all` covers the model. `init_db.py` was run on dev and production. I did not run a separate table check on production. |

Found along the way: the status dropdown's autosave fetch needed the token header (fixed in `feature/autosave-status`, with a test that counts POST calls against token headers in each script).
