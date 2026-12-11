# Plan: Deployment on Vercel

Implements `SPEC-deployment.md`. Fourteen tasks in four phases, each verified before the next. Tasks are tracked in `tasks/todo-deployment.md`.

(`tasks/plan.md` and `tasks/todo.md` belong to the finished multi-image work, so this plan has its own files, like `plan-qr-upload.md`.)

## Architecture decisions

- **Postgres first, deploy early.** The Postgres port touches the most code and has the most hidden SQLite assumptions, so it goes first. A first preview deploy comes right after the config work (T7), before the Blob work, so Vercel surprises show up while the app is still small.
- **One storage interface.** `storage.py` has a local-disk backend (tests, offline dev) and a Blob backend (production). Routes never branch on environment. Local-disk behavior is moved behind the interface first with no change in behavior (T5), so the existing tests prove the refactor.
- **Upload flow with Blob.** The browser (laptop) or phone uploads the original files straight to a temporary Blob path, then posts only the pathnames to Flask. Flask fetches the bytes, runs the existing validation (signature check, PDF split with pypdf, natural sort), stores the final page files, deletes the temporary blobs, and creates the rows in one transaction. The validation rules stay where they are, so the existing upload tests keep meaning the same thing.
- **Phone path uses the pairing token as the credential.** `api/blob-token.ts` (TypeScript, because the Python SDK cannot mint client tokens) issues an upload token to a phone only if the pairing token is still `waiting`, and to a laptop only with a valid signed session cookie. Both are scoped to a temporary pathname prefix.
- **Serving scans.** `/upload/<path>` keeps its owner check, then streams the bytes through Flask. This keeps Blob objects private and avoids handing out long-lived URLs. Fine at this scale.
- **Schema is created by a script, not at import.** On serverless, `create_all()` at import would run on every cold start. `scripts/init_db.py` does it once.
- **Search.** `letters_fts` becomes a `search_text` `tsvector` column on `letters` with a GIN index. `reindex_letter` updates that column. The public functions in `search.py` keep their signatures.

## T1 findings (Blob docs check, 2026-12-11)

- **Private stores:** generally available on all plans (changelog dated 2026-06-30). The access mode is chosen when the store is created and cannot change, so create it as `--access private`. Private blobs have no public URL: a function authenticates the request, reads the blob and streams it. This matches the "stream through Flask" decision.
- **Python SDK:** supports server-side put, get and delete only. Vercel's migration guides list client uploads and signed URLs as unsupported in Python.
- **Client uploads:** the token is minted by `handleUpload` in the JavaScript SDK (`@vercel/blob`), which needs the static `BLOB_READ_WRITE_TOKEN` (OIDC alone is not enough). The docs say to authenticate and authorize the user before generating the token.
- **Decision (user, 2026-12-11):** add one small TypeScript function, `api/blob-token.ts`, beside Flask. It issues client-upload tokens only after checking the caller:
  - Laptop: verify Flask's signed session cookie with the shared `SECRET_KEY` and read `user_id`.
  - Phone: look up the pairing token's hash in Postgres and require status `waiting` and not expired.
  - Both: restrict the token to a temporary pathname prefix, a size cap and image/PDF content types.
- Flask stays the only place that creates letters and pages. The TypeScript function never writes rows.

Sources: Vercel docs on [private storage](https://vercel.com/docs/vercel-blob/private-storage), [client uploads](https://vercel.com/docs/vercel-blob/client-upload), the [JS SDK](https://vercel.com/docs/vercel-blob/using-blob-sdk), and the [private Blob GA changelog](https://vercel.com/changelog/vercel-private-blob-is-now-generally-available). Python-SDK gap from Vercel's Blob migration guides.

## T3 findings (search port, 2026-12-11)

- **Design as built:** `letters.search_text` (plain text: filename, sender, recipient, tags, transcriptions) is rebuilt by `search.reindex_letter`. `letters.search_vector` is a `tsvector` that Postgres computes from it (`to_tsvector('simple', ...)`, stored) with a GIN index, both defined in `models.py`. `simple` means no stemming and no stop words, like FTS5. Deleting a letter deletes its search data, so `search.remove_letter` is gone.
- **Query:** `to_tsquery('simple', 'dear:* & garden:*')`. Only letters and digits survive `query_terms`, so no tsquery syntax gets through. Ranking is `ts_rank(..., 2)` (length-normalised), snippets come from `ts_headline` using the same control-character markers as before.
- **`<` and `>`:** `ts_headline` drops anything that looks like an HTML tag, so angle brackets are swapped for control characters while it runs and restored afterwards.
- **Known differences from FTS5:** (1) a filename like `christmas_card.png` is one token, so searching `christmas` finds it but `card` does not; (2) snippets have no `…` at the cut ends; (3) rows are ordered by rank, then letter id.
- **Moved up from T4:** the home page's `GROUP_CONCAT` query ran on every request, so no search test could pass until it became `string_agg(... ORDER BY page_number)`. It is fixed here. The `/draft` trim check and `pairing.py` already work on Postgres (their tests pass), so T4 is now a confirmation pass.
- **Tests:** each test session now starts by dropping and recreating the test database's `public` schema (guarded by the "test" in the name), because `create_all` never alters a table that already exists and there are no migrations.

## Dependency graph

```
T1 Blob docs check (decides T9-T11 shape)
T2 Postgres config + test harness
  └─ T3 search.py on Postgres
       └─ T4 SQL dialect fixes (index query, /draft trim, pairing)  ── Checkpoint A: full suite on Postgres
            └─ T5 init_db.py, no create_all at import
                 └─ T6 storage.py local backend (no behavior change)
                      └─ T7 signed sessions, SECRET_KEY, ProxyFix, cookie flags, /healthz
                           └─ T8 vercel.json + first preview deploy ── Checkpoint B: app boots and logs in on Vercel
                                └─ T9 Blob backend + serving
                                     ├─ T10 laptop client-side upload
                                     └─ T11 phone client-side upload   ── Checkpoint C: 10 MB PDF + phone photo on preview
                                          └─ T12 draft reads from storage, maxDuration
                                               └─ T13 seed import (eval/pages images)
                                                    └─ T14 README + final manual check ── Checkpoint D: done
```

T10 and T11 both need T9 but not each other.

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Private Blob stores or client upload tokens are not on Hobby | Med (shapes T9-T11) | T1: private stores are GA on all plans. T9 confirms on a real preview. |
| Two runtimes (Python and TypeScript) must agree on the session cookie format and the pairing lookup | High | T10 includes a cross-check test with a cookie signed by Flask and read by the TS function. The TS function only reads, never writes. |
| Test suite wipes the wrong database (`drop_all` per test) | High | T2 makes tests refuse to run unless `TEST_DATABASE_URL` is set and differs from `DATABASE_URL`. |
| Postgres test runs are slower than SQLite and flaky over the network | Med | Use a Neon dev branch in the same region. Keep per-test cleanup to `TRUNCATE`, not `drop_all`, if a run exceeds a few minutes (decide in T2). |
| Cold-start time (pypdf, anthropic, psycopg imports) | Low | Measure in T8. Only act if the first request is slow enough to hurt. |
| Blob free-tier operation caps | Low | Few users. Temporary blobs are deleted after registration so storage stays small. |
| No CSRF protection on a public site | Med | Out of scope per the spec. Raised again at the end of T14. |

## Verification stance

Every task runs `.venv/bin/python -m pytest` before it counts as done. Tasks that change behavior on Vercel are also checked on a preview URL. Anything that creates cloud resources, costs money or touches production is marked **ASK FIRST** in the task list.
