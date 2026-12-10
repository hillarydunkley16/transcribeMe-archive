# Plan: Multi-image letters

Implements `SPEC.md`. Four tasks, done in order, each verified before the next.

## Components and dependencies

```
T1 requirements.txt + pytest
        │
T2 testable app config + test harness + baseline tests (current behaviour)
        │
T3 multi-image upload (backend + form), test-first
        │
T4 manual browser check + README update
```

T2 must come before T3 so the new behaviour is built against tests, and so the baseline tests prove single-PDF and single-image uploads are unchanged.

## Key design points

- **Config from environment, read at import.** `app.py` creates tables and configures Flask-Session at import time, so tests must set environment variables *before* importing `app`. Three variables, each defaulting to today's value:
  - database path (default `transcribe.db` next to `app.py`)
  - upload folder (default `uploads` next to `app.py`, made absolute)
  - Flask-Session file directory (default `flask_session`, as now)
- **One image path for 1..n images.** `save_image_as_page` becomes a function that takes the sorted list of files and returns the pages, so a single image is the n=1 case.
- **Validate everything first.** Names, extensions, the no-mixing rule and the PDF-count rule are checked before the folder is created. Signature checks need the bytes, so they run during saving, inside the existing all-or-nothing `try`.

## Risks

| Risk | Mitigation |
|---|---|
| Tests write to the real `transcribe.db`, `uploads/` or `flask_session/` | Env vars point all three at `tmp_path`; a test asserts the real DB's letter count and `uploads/` listing are unchanged |
| Absolute upload path changes where files are saved when run from another directory | Default is the same `uploads/` next to `app.py`; old letters' `file_path` values are relative to it, so they keep working. Checked in T2 by opening an old letter |
| Natural sort edge cases (no digits, equal names) | Unit-test the sort key directly |

## Checkpoints

- After T2: `pytest` green on baseline tests; app still runs; an old letter still displays
- After T3: all tests green; spec success criteria 1 to 6 checked
- After T4: browser check done by you
