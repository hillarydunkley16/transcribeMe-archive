# Plan: letter-notes

Implements `SPEC-letter-notes.md`. Five tasks, tracked in `tasks/todo-letter-notes.md`. Module of `SPEC-letter-archive.md`.

## Precondition

`share-links` is done (the shared page has its notes slot, bad-link page and token lookup), `csrf-and-limits` is done, and `owner-ui-refresh`'s details hooks exist. Stop and say so if not.

## Architecture decisions

- **Owner side first.** The owner routes are protected by login and CSRF, so they are the safer place to get the model, validation and partial right before the public post exists.
- **Validation is one function.** `notes.validate` is used by both post routes, so limits and messages cannot differ.
- **One partial, two variants.** `_notes.html` serves details and the shared page, so the two views cannot drift.
- **Public post last on the server.** It is the one route open to the world, so it comes after the rest is tested, with the rate limit built in from the first line.

## Dependency graph

```
T1 Note table + notes.py + cascade + tests
  └─ T2 owner: partial, post, remove with confirm, Jump to notes, delete copy
       └─ T3 public post route: limits, redirect, re-render, bad-link echo
            └─ T4 shared page: partial, name memory, counter (notes.js)
                 └─ T5 manual and accessibility check   ── Checkpoint: done
```

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Stored script or markup runs in a viewer's browser | High | Escape on output everywhere, `pre-wrap` for line breaks, a hostile-text test on every place notes or the echo render. |
| Spam through the public post | Med | Rate limits per visitor and per link, 1,000-character cap, 200 notes per letter. All tested. |
| Echoed text stored by accident | Med | A test asserts nothing is saved on a bad-token post. |
| Name memory breaks without JavaScript or with blocked storage | Low | Name field shows by default. JS tests cover storage that throws. |
| Remove route lets one owner delete another's note | High | Ownership check through `note.letter.owner_id`, tested. |

## Verification stance

Every task runs `.venv/bin/python -m pytest tests/ -v` and `node --test tests/js/`. T3 to T5 also use Chrome DevTools at 375px and 1280px with the Lighthouse accessibility audit. Running `init_db.py` against production is **ASK FIRST**.
