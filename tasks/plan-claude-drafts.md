# Implementation Plan: Claude drafts (v2.0)

Spec: `SPEC-claude-drafts.md`. Tasks: `tasks/todo-claude-drafts.md`. Existing `tasks/plan.md` and `tasks/todo.md` belong to earlier work and are not touched.

## Overview

Add a Generate draft button to each page on the details page. It posts the page id to a new `/draft` route, which checks ownership, reviewed status and empty text, sends the scan to Claude, saves the result into the page, and returns it. A note under the box says the text is a draft. The button is hidden when no API key is set. A separate script compares Haiku and Sonnet on five sample pages.

## Architecture Decisions

- **Rules live in the route, Claude calls live in `drafting.py`.** The route decides whether a draft is allowed. `drafting.py` only builds the request, calls the SDK and maps errors to `DraftError`. Tests replace one function (`drafting.call_claude`), so no test touches the network.
- **Conditional UPDATE for the save.** Closes the race where the user types while Claude is working. Zero rows changed means 409 and the typed text is kept.
- **Reuse the autosave save path:** write, `search.reindex_letter`, commit.
- **No schema change.** The draft note is front-end only (spec assumption 13).
- **Existing page-box markup constraint:** `static/autosave.js` writes "Saving..." into `textarea.nextElementSibling` (the empty `<p>`). The new button and note go after that `<p>`, and the button is `type="button"` so it doesn't submit the form.

## Dependency Graph

```
tests + fake client (T1)
   └── drafting.py + /draft route (T2)
          └── template flag + button + draft.js + note (T3)
                 └── real-key manual check (T4)
                        └── compare script (T5) ──► sample pages from user (T6)
                                                        └── README + wrap-up (T7)
```

T5 can be built and unit-tested before the sample pages exist. Only T6 waits on the user.

## Task List

### Phase 1: Server
- [ ] T1: Test harness and route-rule tests (failing first)
- [ ] T2: `drafting.py` and `/draft` route

### Checkpoint: Server
- [ ] Full suite passes, fake client never called on blocked paths, real DB untouched

### Phase 2: Interface
- [ ] T3: Button, draft note, no-key hiding
- [ ] T4: Real-key manual check (user's key)

### Checkpoint: Feature works
- [ ] One real draft in the browser, reload keeps it, search finds it, reviewed letter blocked

### Phase 3: Comparison and wrap-up
- [ ] T5: Compare script with CER/WER
- [ ] T6: Run on the five sample pages (needs user's files)
- [ ] T7: README and defaults

### Checkpoint: Complete
- [ ] Every spec success criterion ticked

## Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Model id or SDK call shape differs from what I expect | High | Check the installed `anthropic` SDK's docs and signature in T2 before writing the call, not from memory |
| Key accidentally committed or logged | High | Read the key only in `drafting.py`; `.env` already gitignored; test asserts no key text in error responses; grep `static/ templates/` in T3 |
| Existing code prints request data (`print` debugging) | Med | New code has no `print`; don't copy that habit |
| Autosave's `nextElementSibling` breaks if markup changes | Med | Insert after the `<p>`; browser-check "Saving..." still works in T3 |
| Handwriting transcriptions are poor on some scans | Med | That is what the comparison measures; failure is reported, not hidden |
| Real letters sent to API in manual check | Med | T4 uses a sample page, not a real letter |
| Sample pages arrive late | Low | T1 to T5 don't need them |

## Open Questions

None blocking.
