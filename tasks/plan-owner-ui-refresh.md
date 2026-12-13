# Plan: owner-ui-refresh

Implements `SPEC-owner-ui-refresh.md`. Eight tasks, tracked in `tasks/todo-owner-ui-refresh.md`. Module of `SPEC-letter-archive.md`.

## Precondition

`design-system` is done, `csrf-and-limits` is done, and deployment T11 is merged, so the upload templates and JS are in their final shape. Stop and say so if not.

## Architecture decisions

- **Two layouts side by side until the end.** New `owner.html` uses the design system. Old `layout.html` keeps Bootstrap. A page moves over only when its task is done. The last task deletes the old layout and Bootstrap. The app works after every task.
- **Small pages first.** Layout, apology, login and register prove the new layout on low-risk pages before the index, details and upload pages.
- **Details before upload.** Details is the page later modules edit most (`uncertain-words` Part B, `share-links`, `letter-notes`), so finish it early and tell those plans.
- **Behavior is frozen.** No route, form field name or JSON shape changes except `/logout`. The existing tests are the safety net.

## Dependency graph

```
T1 owner.html + nav + POST logout
  ├─ T2 apology + go-back helper
  ├─ T3 login + register
  ├─ T4 index + inline delete confirm
  ├─ T5 details              ── Checkpoint A: hooks ready for uncertain-words Part B and later modules
  ├─ T6 upload
  └─ T7 phone capture + message (on the shell)
        T8 remove Bootstrap and old layout   (needs T2 to T7)   ── Checkpoint B: done
```

T2 to T7 each need only T1.

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| A migrated page still uses a Bootstrap class and looks broken | Med | Per-page test fails on any Bootstrap class name. |
| A JS file depends on a Bootstrap class or markup | Med | Each task greps its page's JS for the old classes and fixes them. `tags.js` and `autosave.js` get the closest look. |
| Autosave status wording or markup changes break the autosave JS | Med | T5 keeps the endpoint and payload unchanged and tests it. |
| Go back becomes an open redirect | High | Same-host check and a test for each foreign and malformed referrer. |
| Phone pages regress on a real phone | Med | T7 is checked at 375px and once on a real phone through a preview. |

## Verification stance

Every task runs `.venv/bin/python -m pytest tests/ -v` and `node --test tests/js/`, then a Chrome DevTools check of that page at 375px and 1280px with the Lighthouse accessibility audit. Anything that deploys is **ASK FIRST**.
