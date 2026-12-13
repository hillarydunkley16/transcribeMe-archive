"""The home page lists each letter with the start of its transcription."""
from conftest import login
from test_search import found, make_letter


def test_page_text_is_shown_in_page_order_whatever_order_the_rows_were_saved_in(client, models):
    login(client, "alice")
    with models.app.app_context():
        user = models.User.query.filter_by(username="alice").first()
        letter = models.Letter(owner_id=user.id, filename="two_pages.png", sender="Ada", recipient="Charles")
        models.db.session.add(letter)
        models.db.session.flush()
        # Saved back to front, so only an explicit ORDER BY page_number puts them right
        models.db.session.add(models.Page(letter_id=letter.id, page_number=2, file_path="x/p2.png", transcription="second page"))
        models.db.session.add(models.Page(letter_id=letter.id, page_number=1, file_path="x/p1.png", transcription="first page"))
        models.db.session.commit()

    assert "first page second page" in found(client, "")


def test_a_letter_with_no_transcription_still_appears(client, models):
    login(client, "alice")
    make_letter(models, "alice", "", filename="blank.png")

    assert "blank.png" in found(client, "")
