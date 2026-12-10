# Spec: Multi-image letters

## Objective

Let a user upload several PNG/JPG scans in one go and have them saved as **one letter**, one page per image, in a predictable order. Today each image becomes its own one-page letter, so a two-page letter scanned as two photos can't be kept together.

**User:** a logged-in Letter Archive user with a letter scanned as separate image files.

**User story:** As a user, I select `scan_1.jpg`, `scan_2.jpg` and `scan_3.jpg` on the upload page and get one letter with three pages, each shown beside its own transcription box, in that order.

### Decisions (agreed)

| Topic | Decision |
|---|---|
| Page order | Sort by filename using a natural sort (`scan_2` before `scan_10`), case-insensitive, on the `secure_filename` result |
| Mixing types | Not allowed. One upload is either exactly one PDF, or one or more PNG/JPG images |
| Invalid file in a batch | Reject the whole upload. Nothing is saved (no folder, no `Letter`, no `Page` rows). The message names the file that failed |
| Testing | Add pytest with Flask's test client, against a temporary database and upload folder |

### Assumptions

1. Images come from one upload with a `multiple` file input. Adding pages to an existing letter later is out of scope.
2. Each image is stored as `uploads/<uuid>/page_<n><ext>` with one `Page` row each. No database schema change.
3. The existing 25 MB `MAX_CONTENT_LENGTH` applies to the whole request (all images together). No separate image-count limit.
4. Single-PDF uploads behave exactly as today. A single image becomes a one-page letter, as today (it's the n=1 case of the new code).
5. `Letter.filename` for a multi-image letter stores the first image's sanitized name (after sorting). It is display-only.

## Tech Stack

- Python 3.13, Flask, Flask-Session, Flask-SQLAlchemy, SQLite, pypdf (existing, in `.venv`)
- No image library: images are validated by file signature (`IMAGE_SIGNATURES` in `app.py`)
- New dev dependency: `pytest`

## Commands

```
Activate:   source .venv/bin/activate
Dev:        flask --app app run --debug
Install:    .venv/bin/pip install pytest
Test:       .venv/bin/python -m pytest tests/ -v
```

## Project Structure

```
app.py                 → Routes and upload logic (changed: upload(), image helper)
models.py              → Letter, Page, User (unchanged)
templates/upload.html  → Upload form (changed: `multiple` on the file input)
templates/details.html → Letter view (unchanged; already loops over pages)
tests/conftest.py      → New: app + client fixtures with temp DB and temp upload folder
tests/test_upload.py   → New: upload tests
requirements.txt       → New: direct dependencies + pytest, pinned
SPEC.md                → This file
```

### Testability change (needed for pytest)

`app.py` currently hardcodes the database path and builds upload paths from the literal `'uploads/...'`. To let tests use a temp database and folder without touching real data:

- Read the database path and upload folder from environment variables, defaulting to today's values (`transcribe.db` and `uploads` next to `app.py`), so normal runs behave the same.
- Build every upload path from `app.config["UPLOAD_FOLDER"]` (as an absolute path) instead of the literal `'uploads/'`.

## Code Style

Match the existing code: Flask routes in `app.py`, SQLAlchemy `db.select(...).filter_by(...)`, validation before any disk or database write, a single `try/except` that rolls back and removes the folder.

```python
if extension not in ALLOWED_EXTENSIONS:
    return render_template("upload.html", error_message="Only PDF, PNG and JPG files are allowed."), 400
```

- Errors go back to `upload.html` via `error_message` with a 4xx status
- snake_case names, small helper functions next to `split_pdf_to_individual_files`
- No new debug `print` calls

## Behaviour

1. `request.files.getlist("file")`, ignoring entries with an empty filename. None left → "Please choose a file." (400)
2. Every file's sanitized extension must be in `ALLOWED_EXTENSIONS`, else the existing type message (400)
3. If any file is a PDF: it must be the only file, else "Upload one PDF, or one or more images, not both." (400)
4. Images are sorted by natural filename order
5. Only after 1 to 4 pass: create the uuid folder, save each image, check its signature, rename to `page_<n><ext>`, add a `Page` row with `page_number = n`
6. Any failure in step 5 → rollback, delete the folder, "`<filename>` could not be read. Check that it is a valid PDF, PNG or JPG." (400)

## Testing Strategy

- **Framework:** pytest + Flask test client
- **Location:** `tests/`; fixtures in `tests/conftest.py` use pytest's `tmp_path` for the database and upload folder
- **Test data:** generated in the tests (minimal valid PNG/JPG bytes, a PDF built with `pypdf`), no files from `uploads/`
- **Cases:**
  - three images → one letter, three pages, `page_number` 1 to 3 matching natural filename order (`b_10`, `b_2`, `a_1` → `a_1`, `b_2`, `b_10`)
  - single image and single PDF still work
  - PDF + image → rejected, nothing created
  - two PDFs → rejected
  - one fake image in a batch → rejected, no folder, no rows, message names that file
  - no files → "Please choose a file."
  - another user can't fetch any page of the letter (404)

## Boundaries

- **Always:** validate every file before writing anything; keep the all-or-nothing cleanup; run the tests before saying it's done
- **Ask first:** database schema changes; any dependency besides pytest; changing how single-PDF uploads work
- **Never:** run tests against the real `transcribe.db` or `uploads/`; delete or move existing files in `uploads/`; weaken the owner checks in `view_file()` or `details()`

## Success Criteria

- [x] Selecting several PNG/JPG files creates one letter with one page per image, in natural filename order
- [x] Each page shows its image beside its own transcription box on the upload page and on the details page
- [x] Single PDF and single image uploads behave as before
- [x] Mixed PDF and image uploads, and multiple PDFs, are rejected with nothing saved
- [x] One invalid image rejects the whole upload, leaves no folder or rows, and the message names the file
- [x] `.venv/bin/python -m pytest tests/ -v` passes, and running it leaves `transcribe.db` and `uploads/` unchanged

## Resolved Questions

1. **Letter name:** confirmed. A multi-image letter's `Letter.filename` is the first image's sanitized filename after sorting.
2. **requirements.txt:** add one, listing the app's direct dependencies (Flask, Flask-Session, Flask-SQLAlchemy, pypdf, python-dotenv if used) and pytest, pinned to the versions installed in `.venv`.
