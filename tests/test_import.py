"""scripts/import_eval_pages.py: the one-time seed of the demo user's letter from a folder of page images.
Uses generated images, never the real eval/pages files."""
import os
import sys

import pytest

from conftest import JPG_BYTES

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))


@pytest.fixture
def pages_folder(tmp_path):
    folder = tmp_path / "pages"
    folder.mkdir()
    for number in range(1, 6):
        (folder / f"page_{number}.jpg").write_bytes(JPG_BYTES)
    (folder / "notes.txt").write_text("not an image")
    return folder


@pytest.fixture
def importer(app):
    import import_eval_pages
    return import_eval_pages


def counts(models):
    return (models.User.query.count(), models.Letter.query.count(), models.Page.query.count())


def test_dry_run_reports_the_plan_and_writes_nothing(importer, models, pages_folder):
    with models.app.app_context():
        report = importer.import_pages("demo", "pw", pages_folder, dry_run=True)
        assert counts(models) == (0, 0, 0)
    assert report.files == [f"page_{n}.jpg" for n in range(1, 6)]
    assert report.user_exists is False and report.letter_exists is False
    assert os.listdir(models.app.config["UPLOAD_FOLDER"]) == []


def test_import_creates_user_and_one_letter_with_five_empty_pages(importer, models, pages_folder):
    with models.app.app_context():
        importer.import_pages("demo", "pw", pages_folder)
        letter = models.Letter.query.one()
        pages = models.Page.query.order_by(models.Page.page_number).all()
        assert counts(models) == (1, 1, 5)
        assert letter.owner.username == "demo"
        assert [p.page_number for p in pages] == [1, 2, 3, 4, 5]
        assert all(p.transcription == "" for p in pages)


def test_password_is_hashed_and_can_log_in(importer, models, client, pages_folder):
    with models.app.app_context():
        importer.import_pages("demo", "s3cret", pages_folder)
        assert models.User.query.one().hash != "s3cret"
    response = client.post("/login", data={"username": "demo", "password": "s3cret"})
    assert response.status_code == 302


def test_running_twice_does_not_duplicate_the_letter(importer, models, pages_folder):
    with models.app.app_context():
        importer.import_pages("demo", "pw", pages_folder)
        second = importer.import_pages("demo", "pw", pages_folder)
        assert counts(models) == (1, 1, 5)
    assert second.letter_exists is True and second.created_letter is False


def test_existing_user_is_reused_and_password_is_not_changed(importer, models, pages_folder):
    with models.app.app_context():
        importer.import_pages("demo", "first", pages_folder)
        before = models.User.query.one().hash
        models.Page.query.delete()
        models.Letter.query.delete()
        models.db.session.commit()
        importer.import_pages("demo", "other", pages_folder)
        assert models.User.query.one().hash == before
        assert models.Letter.query.count() == 1


def test_search_finds_nothing_because_there_is_no_transcription(importer, models, pages_folder):
    import search
    with models.app.app_context():
        importer.import_pages("demo", "pw", pages_folder)
        owner = models.User.query.one().id
        assert search.search_letters(owner, "weather") == []


def test_a_folder_with_no_images_is_refused(importer, models, tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    with models.app.app_context():
        with pytest.raises(importer.NothingToImport):
            importer.import_pages("demo", "pw", empty)
        assert counts(models) == (0, 0, 0)


def test_the_script_never_mentions_the_truth_folder():
    source = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               "scripts", "import_eval_pages.py")).read()
    assert "truth" not in source.replace("never reads eval/truth", "")
