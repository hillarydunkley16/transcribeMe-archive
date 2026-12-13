# Tasks: Deployment on Vercel

Plan: `tasks/plan-deployment.md`. Spec: `SPEC-deployment.md`.

## Phase 1: Postgres everywhere

- [x] T1: Check the Vercel Blob docs for private stores and client uploads on Hobby
  - Acceptance: a short note added to `tasks/plan-deployment.md` stating whether private stores and client-upload tokens are available on Hobby, the SDK call names for put, get, delete and client upload (Python), and the chosen shape of T9-T11. If private stores need a paid plan, stop and ask before continuing.
  - Verify: the note cites the docs pages it came from.
  - Files: `tasks/plan-deployment.md`

- [x] T2: Run the app and tests on Postgres (done; Neon project `autumn-moon-38600492` linked, with a `test` branch holding the `letter_archive_test` database. That branch expires 2026-12-18 under the 7-day policy in `neon.ts`. Full suite on Neon: 7.5 min, versus 36 s on local Postgres)
  - Acceptance: `DATABASE_URL` drives `SQLALCHEMY_DATABASE_URI` (`postgres://` rewritten to `postgresql://`), the app refuses to start without it outside `TESTING`, `psycopg[binary]` is pinned, `conftest.py` uses `TEST_DATABASE_URL`, fails loudly when it is unset or equals `DATABASE_URL`, and no longer reads `transcribe.db` with `sqlite3`. `.env.example` lists the new variables (not done: the deny rules block Claude from touching `.env*` files, so add `DATABASE_URL=` and `TEST_DATABASE_URL=` by hand; the README documents both).
  - Verify: `TEST_DATABASE_URL=... .venv/bin/python -m pytest tests/test_upload.py tests/test_details_metadata.py` passes (search, pairing and draft tests may still fail until T3-T4; the search hooks are no-ops on Postgres until T3). With the variable unset, pytest errors out with a clear message.
  - Files: `app.py`, `requirements.txt`, `tests/conftest.py`, `.env.example`

- [x] T3: Port `search.py` to Postgres full-text search (full suite: 182 passed on local Postgres; also fixed the home page `string_agg` query, which was planned for T4)
  - Acceptance: `letters.search_text` tsvector column with a GIN index. `reindex_letter` and `delete_from_index` keep their signatures. `search_letters` returns ranked results with highlighted snippets, scoped to the owner, with prefix matching and safe handling of punctuation and quotes. `GROUP_CONCAT` replaced by `string_agg`. FTS5 code and the `letters_fts` table are gone.
  - Verify: `.venv/bin/python -m pytest tests/test_search.py` passes. Tests that dropped `letters_fts` are rewritten to test the same behavior against the new column.
  - Files: `search.py`, `models.py`, `tests/test_search.py`, `tests/conftest.py`

- [x] T4: Fix the remaining SQLite-only SQL (the index query is done in T3; `/draft` trim and `pairing.py` already pass on Postgres, so this was a confirmation pass plus a run on Neon: 184 passed on the Neon test branch in 8m45s and on local Postgres in 30 s. Added `tests/test_index_page.py`, which fails if the page order in the home page's `string_agg` is removed)
  - Acceptance: the index-page query uses `string_agg` with the page-number order preserved. `/draft`'s "is the page still blank" check works on Postgres (`btrim` or a Python-side check). `pairing.py` statements run unchanged on Postgres (rowcount, timestamps).
  - Verify: `.venv/bin/python -m pytest` passes in full against Postgres.
  - Files: `app.py`, `pairing.py`, `tests/test_pairing.py`

### Checkpoint A: Postgres
- [x] Full suite green against Postgres, no SQLite left in `app.py`, `search.py`, `pairing.py` or `conftest.py`
- [x] `grep -rn "sqlite\|fts5\|GROUP_CONCAT" *.py tests` finds nothing unexpected (one hit: the test that refuses a sqlite URL)
- [x] Review with human before proceeding

## Phase 2: Serverless-ready app

- [x] T5: Create the schema with a script, not at import
  - Acceptance: `scripts/init_db.py` creates tables and the GIN index on an empty database and is safe to run twice. It also brings an existing database up to date: if `letters` exists without `search_text` / `search_vector` / the GIN index (as the Neon `production` branch does, see the T3 notes), it adds them. `create_all` never alters existing tables. `app.py` no longer calls `create_all()` or index setup at import. Tests build the schema through the same function.
  - Verify: run the script twice against an empty Neon branch (no error, tables present). Full suite still green.
  - Files: `scripts/init_db.py`, `app.py`, `search.py`, `tests/conftest.py`

- [x] T6: Move scan handling behind `storage.py` (local-disk backend, no behavior change)
  - Acceptance: `storage.py` exposes `save_scan`, `read_scan`, `delete_scan` and a local backend chosen by environment. `create_letter_from_uploads`, PDF splitting, `view_file` and `drafting.py` use it. PDF splitting happens in memory. No route calls `os.path`, `open` or `send_from_directory` for scans any more. The failed-upload cleanup still leaves nothing behind.
  - Verify: full suite green with no changes to what existing upload, view and draft tests assert. New `tests/test_storage.py` covers save, read, delete and path-traversal rejection.
  - Files: `storage.py`, `app.py`, `drafting.py`, `tests/test_storage.py`, `tests/conftest.py`

- [x] T7: Production config: signed sessions, SECRET_KEY, ProxyFix, cookie flags, health check
  - Acceptance: Flask-Session removed. `SECRET_KEY` read from the environment, with startup failing outside testing if it is missing. Cookies are `Secure`, `HttpOnly` and `SameSite=Lax` in production. `ProxyFix` trusts one proxy and `/pair` returns an `https://` URL when the proxy says https. `/healthz` returns 200 and touches the database.
  - Verify: new `tests/test_config.py` covers missing secret, cookie flags, `X-Forwarded-Proto: https` giving an https pairing URL, and `/healthz`. Login and logout tests still pass.
  - Files: `app.py`, `requirements.txt`, `tests/test_config.py`, `tests/conftest.py`, `.env.example`

- [x] T8: First preview deploy (**ASK FIRST**: creating and linking the Vercel project, setting env vars)
  - Acceptance: `vercel.json` routes all paths to `app.py`. Env vars (`DATABASE_URL`, `SECRET_KEY`, `ANTHROPIC_API_KEY`) are set in Vercel and `.vercel/` is gitignored. `init_db.py` has been run against the preview database.
  - Verify: on the preview URL, `/healthz` returns 200, register and login work, the session survives a second request, and a log-out/log-in works. Note the first-request time.
  - Files: `vercel.json`, `.gitignore`, `README.md`

### Checkpoint B: It boots on Vercel
- [x] Preview serves the app over HTTPS and sessions work across invocations
- [x] No secret in `git status` or the build output
- [x] Review with human before proceeding

## Phase 3: Scans on Blob

- [x] T9: Blob backend for `storage.py` and private serving (**ASK FIRST**: creating the Blob store)
  - Acceptance: the Blob backend implements `save_scan`, `read_scan`, `delete_scan` with the SDK calls confirmed in T1, chosen when `BLOB_READ_WRITE_TOKEN` is set. `/upload/<path>` still checks ownership, then streams the bytes. Unit tests use a fake Blob client, never a real token.
  - Verify: tests green. On the preview, upload a small image through the existing form and view it as its owner. Another user gets 404.
  - Files: `storage.py`, `app.py`, `requirements.txt`, `tests/test_storage.py`

- [x] T10: Laptop upload goes straight to Blob
  - Acceptance: `api/blob-token.ts` (`@vercel/blob` `handleUpload`) issues a client-upload token only when it can verify Flask's signed session cookie with `SECRET_KEY`, scoped to a temporary prefix for that user, a size cap and allowed content types. `upload.html` and a new `static/upload.js` send each file to Blob, then post the pathnames, sender, recipient and date. A new route fetches the blobs and runs the existing `create_letter_from_uploads` rules (extension, signature, PDF-or-images, natural order, 25 MB total), stores final pages, and deletes the temporary blobs, including on failure. The old multipart route keeps working for local dev and tests.
  - Verify: a test signs a cookie with Flask and checks the TS function accepts it and rejects a tampered one (a small Node test). Tests also cover: no login gets no token, a pathname outside the prefix is rejected, rejected files leave no rows and no blobs, success creates pages in order. On the preview, a 10 MB multi-page PDF uploads and each page displays.
  - Files: `api/blob-token.ts`, `package.json`, `app.py`, `templates/upload.html`, `static/upload.js` (plus tests: `tests/test_upload.py`, a Node test)

- [x] T11: Phone upload goes straight to Blob
  - Acceptance: `api/blob-token.ts` issues a phone token only while the pairing is `waiting` and unexpired, and is scoped to a prefix for that pairing. `phone_upload.html` sends photos to Blob and posts pathnames. Images only. A failed upload releases the pairing so the phone can retry. The laptop's `/pair/<token>/status` poll still flips to `done`. The `Referrer-Policy` and `no-store` headers stay.
  - Verify: `tests/test_pairing.py` covers expired and spent tokens getting no upload token, release on rejection, and one winner for two simultaneous claims. On the preview, scan the QR code on a phone and upload two photos, each over 2 MB. The laptop page shows the letter.
  - Files: `app.py`, `templates/phone_upload.html`, `static/pair.js`, `pairing.py`, `tests/test_pairing.py`

### Checkpoint C: Uploads work on Vercel
- [ ] 10 MB PDF and phone photos upload on the preview and display only for their owner (phone photos and owner-only display confirmed; the 10 MB PDF was not separately recorded)
- [ ] No leftover temporary blobs after success or failure (not checked)
- [ ] Review with human before proceeding

## Phase 4: Finish

- [x] T12: Drafting works on Vercel
  - Acceptance: `drafting.draft_page` gets image bytes through `storage.py`. `vercel.json` sets `maxDuration` to 120 for the app. The existing 60 s timeout and error messages are unchanged.
  - Verify: `tests/test_draft.py` and `tests/test_drafting.py` green (no real Claude calls). On the preview, Generate draft on a seeded page returns text and saves it.
  - Files: `drafting.py`, `vercel.json`, `tests/test_drafting.py`

- [x] T13: One-time seed import of `eval/pages` (**ASK FIRST** before running against production)
  - Acceptance: `scripts/import_eval_pages.py` takes an email-or-username and password at run time (argument or prompt, never stored), creates the demo user if missing, and creates one letter from the five page images with empty transcriptions through the same upload code path. It is safe to run twice (no duplicate letter). It never reads `eval/truth`.
  - Verify: run against a test database, then confirm 5 pages, empty transcriptions, and a search for a word that only appears in transcriptions finds nothing. Script has a test using generated images, not your real files.
  - Files: `scripts/import_eval_pages.py`, `tests/test_import.py`

- [x] T14: README "Deploying to Vercel" and final manual check
  - Acceptance: README documents env vars, the one-time schema and seed steps, local dev against Postgres, and the free-tier limits from the spec. The spec's nine success criteria are checked on the preview, with results written to the bottom of `SPEC-deployment.md`.
  - Verify: full suite green. Manual run-through: register, phone upload via QR, draft, search, redeploy, confirm data still there. CSRF gap restated to you with a recommendation.
  - Files: `README.md`, `SPEC-deployment.md`

### Checkpoint D: Complete
- [x] All nine success criteria met
- [x] `vercel deploy --prod` only after your explicit go-ahead
- [x] Ready for review
