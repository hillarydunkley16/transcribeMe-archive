# Spec: Deployment on Vercel

(Replaces the earlier Render spec. A copy is at `/private/tmp/claude-501/s/772724635032/scratchpad/SPEC-deployment.render.md`. That folder may be cleared, so move the copy if you want to keep it.)

## Objective

Put Letter Archive on a public HTTPS URL on Vercel so it works from a laptop and a phone without `flask run`.

Why: the phone QR upload needs a URL the phone can reach. It also makes the CS50 demo easier.

Who: me, plus a few invited users. It is a private archive of personal letters, not a public service.

Success: I open the URL, register, upload a letter from my phone via the QR code, generate a Claude draft, search for it, redeploy, and everything is still there.

## Why this is more than "add a config file"

Vercel runs Flask as serverless functions. The filesystem is read-only apart from an ephemeral `/tmp`, nothing is shared between invocations, and request bodies are capped at about 4.5 MB. Three things the app relies on do not survive that, so each one is replaced:

| Today | On Vercel |
|---|---|
| SQLite file `transcribe.db`, FTS5 virtual table | Hosted Postgres, Postgres full-text search |
| Scans written to `uploads/` | Vercel Blob (private store), client-side upload |
| Filesystem sessions in `flask_session/` | Signed cookie sessions |

## Decisions already made

1. Database: hosted Postgres on Neon (free plan).
2. Uploads: Vercel Blob. The browser or phone uploads directly to Blob, so the 4.5 MB limit does not apply to scans. The Python SDK cannot mint client-upload tokens, so one small TypeScript function (`api/blob-token.ts`) does that, after checking the user's session or the phone's pairing token. Flask does everything else.
3. Sessions: Flask's built-in signed cookies. Drop Flask-Session.
4. This file replaces the Render spec.
5. Postgres everywhere, local dev included. Neon free plan, with no payment needed (see Research). Supabase is not used.
6. The hosted app is seeded once from `eval/pages` (the 5 handwritten letter pages). Your resume and personal photos in the local `uploads/` are not imported.

## Assumptions (correct me before I build)

1. Postgres everywhere. Local dev and tests use a Neon dev branch (or a local Postgres) through `DATABASE_URL`. The SQLite and FTS5 code is deleted rather than kept as a second backend. Scans still have two backends behind `storage.py`: local disk for tests and offline dev, Blob in production.
2. No custom domain at first. The `*.vercel.app` URL is enough.
3. The hosted app starts with only the `eval/pages` letters, loaded by a one-time import script. Your real `transcribe.db` and `uploads/` stay on the laptop and are never imported.
4. Vercel Hobby and Neon Free are enough, and neither needs a card for these limits (see Research).
5. Scans are private. Blob objects are stored private, and Flask serves them only to their owner, as `/uploads/<path>` does today.
6. Secrets (`SECRET_KEY`, `ANTHROPIC_API_KEY`, `DATABASE_URL`, `BLOB_READ_WRITE_TOKEN`) live in Vercel project settings, never in git.

## Findings from the code that shape the work

- `app.py` configures `SESSION_TYPE=filesystem` and sets no `SECRET_KEY`. Move to signed cookies, and read `SECRET_KEY` from the environment. Fail loudly if it is missing in production.
- `SQLALCHEMY_DATABASE_URI` is hard-coded to `sqlite:///`. Make it read `DATABASE_URL`, and normalize the `postgres://` prefix to `postgresql://`.
- `search.py` is SQLite FTS5 (`CREATE VIRTUAL TABLE ... USING fts5`, `MATCH`, `snippet()`, `bm25()`, `sqlite_master`). None of that exists in Postgres. It needs a Postgres path: a `tsvector` column with a GIN index, `websearch_to_tsquery` or prefix `to_tsquery`, `ts_headline` for snippets and `ts_rank` for ordering. The public functions (`search_letters`, the index and delete hooks) keep their signatures.
- `pairing.py` uses raw SQL through `text()`. Check each statement for SQLite-only syntax (placeholders, `INSERT OR ...`, date handling) and fix any that break on Postgres.
- Scans are written with `file.save()` to `uploads/<id>/...` (`app.py` around lines 279-354). PDF splitting with pypdf also writes page files to disk. Both need to work in memory and go to Blob. `Page.file_path` becomes a Blob pathname or URL.
- `/uploads/<path>` uses `send_from_directory`. In production it must check ownership, then stream or redirect to a short-lived Blob download URL.
- `drafting.draft_page` reads the image from a local path. In production it must fetch the bytes from Blob first.
- `url_for("phone_upload", _external=True)` in `/pair` builds the QR link. Behind Vercel's proxy it must come out as `https://`. Add `ProxyFix` (trust one proxy) and set `PREFERRED_URL_SCHEME=https`.
- Cookie flags: set `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_HTTPONLY` and `SESSION_COOKIE_SAMESITE=Lax` in production.
- There is no CSRF protection. Over the public internet this matters. It is out of scope here (see Boundaries), but I will flag it again at review.
- Tables are created at startup somewhere. On serverless that runs on every cold start, so it must be idempotent, and on Postgres it should be replaced by a one-time schema step. There are no migrations today.
- `MAX_CONTENT_LENGTH` is 25 MB. That no longer matters for scans (they bypass Flask), but the route that registers an uploaded blob must take only small JSON.
- `.env`, `*.db` and `uploads/` are gitignored. Add `.vercel/` to `.gitignore`.

## Tech Stack

- Python 3, Flask 3.1.3, Flask-SQLAlchemy 3.1.1, Postgres (Neon)
- New: Node/TypeScript for `api/blob-token.ts` only (`@vercel/blob`), `psycopg[binary]` (Postgres driver), `vercel` Blob SDK or direct HTTP calls to the Blob API (verify against current Vercel docs before choosing), pinned in `requirements.txt`
- Removed: `Flask-Session`
- Host: Vercel Python runtime, entrypoint `app.py` exposing `app`, config in `vercel.json`

## Commands

```
Install:        pip install -r requirements.txt
Test:           .venv/bin/python -m pytest
Local dev:      .venv/bin/flask --app app run --debug        (dev Postgres, local-disk scans)
Vercel local:   vercel dev                                    (needs `vercel link` + `vercel env pull .env.local`)
Preview deploy: vercel deploy
Prod deploy:    vercel deploy --prod                          (ask first, see Boundaries)
Schema init:    .venv/bin/python scripts/init_db.py           (run once against DATABASE_URL)
Seed import:    .venv/bin/python scripts/import_eval_pages.py (one time, from eval/pages)
```

## Project Structure (additions and changes)

```
vercel.json          → Python runtime, route all paths to app, maxDuration for /draft
requirements.txt     → add psycopg, Blob SDK; remove Flask-Session
app.py               → env-driven config, signed sessions, ProxyFix, cookie flags, /healthz,
                       Blob-aware upload and file-serving routes
storage.py           → NEW: one interface (save, open, delete, signed URL) with a local-disk
                       backend and a Blob backend, chosen by environment
search.py            → add a Postgres full-text backend next to the FTS5 one
pairing.py           → Postgres-safe SQL
drafting.py          → read page bytes through storage.py
static/ + templates/ → client-side direct-to-Blob upload on the upload page and phone page
scripts/init_db.py   → NEW: create tables and the search index on an empty Postgres
scripts/import_eval_pages.py → NEW: one-time seed of the eval/pages images for a demo user (no transcriptions)
tests/               → backend-parametrized tests (see Testing Strategy)
README.md            → "Deploying to Vercel" section
SPEC-deployment.md   → this file
```

## Code Style

Match the existing code: plain functions, small modules, raw `text()` SQL where it is already used, and short comments that explain why. A new backend sits behind one narrow interface so callers never branch on environment:

```python
# storage.py
def save_scan(letter_dir: str, name: str, data: bytes, content_type: str) -> str:
    """Store one scan and return the path to keep in Page.file_path."""

def read_scan(path: str) -> bytes: ...
def delete_scan(path: str) -> None: ...
```

## Testing Strategy

pytest, in `tests/`, as today.

- The existing suites (`test_upload`, `test_search`, `test_pairing`, `test_draft`, ...) must keep passing against Postgres and local-disk scans, unchanged in meaning (SQLite-specific fixtures get ported).
- All tests run against Postgres through `TEST_DATABASE_URL` (a Neon dev branch or local Postgres). Tests fail loudly, not skip, when it is unset.
- `storage.py` gets unit tests for the local backend. The Blob backend gets a fake client in tests. No real Blob token in CI.
- Config tests: production mode refuses to start without `SECRET_KEY`. Cookie flags are set in production. `/pair` returns an `https://` URL when a proxy header says https.
- Manual check on a preview deployment: register, upload a multi-page PDF and a phone photo through the QR code, draft with Claude, search, log out and in, redeploy, confirm the data is still there.
- Claude is never called in automated tests (same as today).

## Boundaries

- **Always:** run `pytest` before each commit. Keep local dev working with a dev Postgres and local-disk scans. Check Vercel and Blob docs for the current API before writing code against them. Check ownership before serving any scan.
- **Ask first:** `vercel deploy --prod`. Running the seed import against the production database. Creating or linking the Vercel project, the database or the Blob store. Anything that costs money. Adding any dependency beyond `psycopg` and the Blob client. Importing real letters into the hosted database.
- **Never:** commit `.env`, tokens or database URLs. Make Blob objects public. Disable or delete failing tests to get green. Log letter text or API keys.

## Success Criteria

1. A preview URL serves the app over HTTPS and `/healthz` returns 200.
2. Registering and logging in works, and the session survives across serverless invocations.
3. Uploading a 10 MB multi-page PDF succeeds (it bypasses the 4.5 MB body limit) and each page is viewable by its owner only.
4. The QR code shows an `https://` link, and a phone can upload a photo through it. The laptop then sees it appear.
5. A Claude draft completes inside the function time limit and is saved to the page.
6. Search returns ranked results with highlighted snippets, scoped to the current user.
7. After a redeploy, users, letters, scans and search results are unchanged.
8. The full test suite passes against Postgres.
9. No secret appears in git history or in the built output.

## Research (checked 2026-12-11)

- **Vercel function duration:** Hobby defaults to 300 s and tops out at 300 s, including Python, set with `maxDuration` under `functions` in `vercel.json`. A draft call had a 60 s timeout with 2 retries in `drafting.py` (worst case about 3 minutes), which would outlast the limit, so T12 lowered it to 50 s with 1 retry (worst case 100 s). The eval measured 2-9 s per page. `maxDuration` is 120.
- **Neon Free:** 1 GB storage per project, 100 compute-hours a month, no overage billing. Writes fail past 1 GB instead of charging. Text-only data for a handful of letters is far below that.
- **Vercel Blob Hobby:** 1 GB storage, 10 GB transfer, 10,000 simple and 2,000 advanced operations a month. Going over blocks access for up to 30 days rather than billing. The 5 eval pages are about 15 MB, so you have room for a few hundred pages like them. Each upload and view costs operations, so don't open the app on a script loop.
- **Blob (checked in T1):** private stores are generally available on all plans. Client-upload tokens come only from the JavaScript SDK, hence the TypeScript token function. Details in `tasks/plan-deployment.md`.

Sources: Vercel [duration docs](https://vercel.com/docs/functions/configuring-functions/duration) and [limits](https://vercel.com/docs/functions/limitations), [Blob pricing](https://vercel.com/docs/vercel-blob/usage-and-pricing), Neon [free plan limits](https://neon.com/faqs/free-plan-limits-and-quotas).

## Resolved Questions

1. The seed import loads page images only from `eval/pages`, with no transcriptions, so the Claude draft button can run on them. `eval/truth` stays out.
2. The import creates a demo user. The email and password are supplied at run time (arguments or prompt), never stored in the repo.

## Open Questions

None. Approved by the user, pending implementation checks noted under Research (private Blob stores and client-side upload tokens on Hobby).

## Results (2026-12-13, production at letter-archive-six.vercel.app)

| # | Criterion | Result |
|---|---|---|
| 1 | HTTPS and `/healthz` 200 | Pass. `/healthz` returns `{"status":"ok"}` on production. |
| 2 | Register, log in, session survives | Pass. `demo` and `check2` registered and logged in. |
| 3 | 10 MB multi-page PDF, owner-only pages | Pass on the preview (direct upload of a 6 MB file, T10). `check2` uploaded a file on production and sees only their own letters. A 10 MB PDF on production was not separately timed. |
| 4 | QR link is https, phone upload appears on the laptop | Pass on the preview (T11). Reported working on production. |
| 5 | Claude draft inside the time limit, saved | Pass. 1.5 s on the preview, and Generate draft works on production. Worst case is 100 s against the 120 s limit. |
| 6 | Ranked, highlighted, per-user search | Pass. Covered by tests, and reported working on production. |
| 7 | Data unchanged after a redeploy | Pass. After redeploying production, `demo`'s letter and `check2`'s upload were both still there. |
| 8 | Full suite on Postgres | Pass. 275 passed against the Neon `test` branch. |
| 9 | No secrets in git history or output | Pass. The only matches are fake `...-test-...` fixtures. No env file was ever committed. |

Seed: one letter of five pages, no transcriptions, for the `demo` user, put in by `scripts/import_eval_pages.py`.

Isolation: `check2` saw an empty list and never saw `demo`'s letter.

Known limits, restated: there is no CSRF protection on the forms (recommend adding it before real users rely on the app), and the layout loads Bootstrap from a CDN that some browsers block (Brave Shields did here).
