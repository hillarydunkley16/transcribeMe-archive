# Plan: csrf-and-limits

Implements `SPEC-csrf-and-limits.md`. Six tasks in three phases, tracked in `tasks/todo-csrf-and-limits.md`. Module of `SPEC-letter-archive.md`.

## Precondition (not a task)

Start only after deployment task T11 (laptop and phone upload on Blob) is merged into the branch this work is based on. That gives this module Postgres, signed cookie sessions, `ProxyFix`, `SECRET_KEY`, `scripts/init_db.py` and the final upload code. If those are not there yet, stop and say so. Do not rebuild them here.

## Architecture decisions

- **CSRF first, limiter second.** CSRF protects the owner's existing pages and has no data changes. The limiter adds a table and is only needed by `share-links` and `letter-notes`, so it comes after.
- **Tests keep CSRF off by default.** The existing suite stays untouched. A `csrf_client` fixture turns it on for `tests/test_csrf.py`.
- **Forms before fetch.** Hidden-input forms are mechanical. The `fetch` calls need the meta tag, the header and the phone exemptions together, so they are one slice.
- **One error shape.** A single helper decides HTML or JSON for both 400 (CSRF) and 429 (limit), based on whether the request wants JSON.

## Dependency graph

```
(precondition) deployment T11
   T1 Flask-WTF wired in, error handler, fixtures
     ├─ T2 hidden token in HTML forms
     └─ T3 header token in fetch calls + phone exemptions   ── Checkpoint A: CSRF on a preview
   T4 RateHit model + ratelimit.allow + init_db
     └─ T5 429 handler + too_many_requests()
          └─ T6 preview check: separate limits per visitor    ── Checkpoint B: done
```

T2 and T3 both need T1 but not each other. T4 needs only the precondition, so it can run beside T1 to T3.

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| A form or fetch call is missed and starts failing with 400 | High | T2 and T3 each list every route. Tests post without a token to each one. Checkpoint A clicks through the real pages. |
| `ProxyFix` missing, so all visitors share one limit | Med | T6 checks two visitors on a preview. Fail loudly there. |
| Token expiry breaks long editing sessions | Med | `WTF_CSRF_TIME_LIMIT = None`, asserted in a test. |
| `rate_hits` grows without bound | Low | `allow` prunes old rows for its own bucket and key on every call. |
| Concurrent requests both pass the limit | Low | Accepted. It is a soft limit (spec decision 10). |

## Verification stance

Every task runs `.venv/bin/python -m pytest tests/ -v` before it counts as done. T3 and T6 are also checked on a Vercel preview. Anything that deploys, creates cloud resources or touches the production database is marked **ASK FIRST**.
