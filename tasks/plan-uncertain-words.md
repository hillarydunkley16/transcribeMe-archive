# Plan: uncertain-words

Implements `SPEC-uncertain-words.md`. Four tasks in two parts, tracked in `tasks/todo-uncertain-words.md`. Module of `SPEC-letter-archive.md`.

## Architecture decisions

- **Flags are text, not data.** A flag is a `[word?]` or `[illegible]` marker already inside the transcription. Nothing is stored, so there is no migration and no new route.
- **One rule, two parsers, shared cases.** `flags.py` and `static/flags.js` read the same `tests/fixtures/flag_cases.json`, so they cannot drift.
- **Logic before DOM.** The JS keeps pure functions (find, count, mark checked, next) apart from the code that touches the page. The pure part is tested with `node --test`. The DOM part is checked in a browser.
- **Mark checked reuses autosave.** It edits the textarea and fires `input`. No new request, so no new CSRF surface.
- **Part B waits for `owner-ui-refresh`.** It edits `details.html`, which that module rewrites. Part A touches no template.

## Dependency graph

```
(design-system done)
  T1 flags.py + filter + shared cases
  T2 flags.js pure logic + shared cases      (T1 and T2 are independent)
       ── Checkpoint A: parser agrees in Python and JS
(owner-ui-refresh details task done)
  T3 details.html: orientation line, count, list mount, script tag   (needs T1, T2)
    └─ T4 list, select-in-textarea, Mark checked, Next across pages   ── Checkpoint B: done
```

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Python and JS rules drift | High | Shared fixture file run by both test suites. |
| A transcription shows markup injected through a flagged word | High | Escape first, then wrap. Safety tests with `<script>` inside and outside flags. |
| Selecting text in a `<textarea>` does not scroll on some phones | Med | T4 manual check on a phone-width window, and a small scroll fallback if needed. |
| A genuinely unreadable word stays flagged forever | Low | Accepted by the owner. The count says how many remain. |
| `details.html` changes under us | Med | Part B starts only after `owner-ui-refresh`'s details task is merged. |

## Verification stance

Every task runs `.venv/bin/python -m pytest tests/ -v` and `node --test tests/js/`. T4 is also checked in a browser at 375px and 1280px. Nothing here deploys or touches data.
