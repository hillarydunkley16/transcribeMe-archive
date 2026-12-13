# Plan: share-links

Implements `SPEC-share-links.md`. Six tasks, tracked in `tasks/todo-share-links.md`. Module of `SPEC-letter-archive.md`.

## Precondition

`design-system`, `csrf-and-limits`, `uncertain-words` Part A (the `flagged` filter) and `owner-ui-refresh` are done, and `SECRET_KEY` is set. Stop and say so if not.

## Architecture decisions

- **Signed token, nothing secret stored.** The token is `<letter_id>-<generation>-<mac>`, recomputed from `SECRET_KEY`. The table holds only a generation number and an on/off flag. Tested so no token or `mac` is ever written.
- **Core before pages.** The token logic and its tests come first, because every page depends on it and its security rules are the riskiest part.
- **Bad link before shared view.** The single bad-link answer and the headers exist before any page that can return them, so no page can forget them.
- **Read path before write path.** The relative's view (T3) is built and checked before the owner's controls (T4), then the owner's pages are linked to it (T5).
- **Notes placeholder.** The shared page includes an empty, clearly marked slot for `letter-notes`.

## Dependency graph

```
T1 ShareLink table + sharing.py + token tests
  └─ T2 bad-link page, shared headers, bad-link rate limit
       └─ T3 shared view + scan route
            └─ T4 owner share page: create, copy, share, turn off
                 └─ T5 Shared marker, Share link, delete copy and cascade
                      └─ T6 end-to-end check + README   ── Checkpoint: done
```

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| The unknown and off cases can be told apart by body, headers or timing | High | One function builds the answer. A test compares bodies and headers byte for byte, and the `mac` is always computed. |
| A relative reaches another letter's scan | High | The scan route checks the page belongs to the token's letter, and a cross-letter test. |
| `SECRET_KEY` missing or rotated | Med | App refuses to make or check links without it. README states that rotating it turns off every link and logs everyone out. |
| Storage interface differs from what this plan assumes | Med | T3 starts by reading `storage.py` and adapts. Scans never come from a path in the URL. |
| Shared page leaks through caches or referrers | Med | `no-store`, `no-referrer`, `noindex` tested on every shared response. |

## Verification stance

Every task runs `.venv/bin/python -m pytest tests/ -v` and, where it adds JS, `node --test tests/js/`. T3 to T6 also use Chrome DevTools at 375px and 1280px. Running `init_db.py` against production and deploying a preview are **ASK FIRST**.
