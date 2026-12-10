# Tasks: Multi-image letters

- [x] T1: Add requirements.txt and install pytest
  - Acceptance: `requirements.txt` pins Flask 3.1.3, Flask-Session 0.8.0, Flask-SQLAlchemy 3.1.1, pypdf 7.2.0, python-dotenv 1.2.4 and pytest (version installed); pytest runs
  - Verify: `.venv/bin/pip install pytest` then `.venv/bin/python -m pytest --version`
  - Files: `requirements.txt`

- [x] T2: Make paths configurable and add baseline tests
  - Acceptance: DB path, upload folder and session folder come from env vars with today's defaults; all upload paths built from `app.config["UPLOAD_FOLDER"]`; fixtures use `tmp_path`; baseline tests pass for: single PDF, single image, no file, wrong type, other user gets 404; real `transcribe.db` and `uploads/` unchanged by the test run
  - Verify: `.venv/bin/python -m pytest tests/ -v`; compare letter count and `ls uploads | wc -l` before and after; run the app and open an old letter
  - Files: `app.py`, `tests/conftest.py`, `tests/test_upload.py`

- [x] T3: Multi-image upload
  - Acceptance: write the new tests first (they fail), then implement: `getlist`, no-mixing and one-PDF rules, natural sort, one page per image in order, all-or-nothing with the failing filename in the message, `multiple` on the file input; all tests pass
  - Verify: `.venv/bin/python -m pytest tests/ -v`
  - Files: `app.py`, `templates/upload.html`, `tests/test_upload.py`

- [x] T4: Browser check and README
  - Acceptance: you upload 3 images as one letter in the browser and see 3 ordered pages on the upload and details pages; README mentions multi-image letters
  - Verify: manual, by you
  - Files: `README.md`
