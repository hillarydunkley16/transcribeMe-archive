import io

import pytest
from markupsafe import Markup

from conftest import PNG_BYTES, login


# ---- helpers ----

def make_letter(models, username, transcription="", sender="Ada", recipient="Charles",
                filename="scan.png", tags=(), pages=None):
    """Create a letter (with its pages and tags) for username and index it. Returns the letter id."""
    import search
    with models.app.app_context():
        user = models.User.query.filter_by(username=username).first()
        letter = models.Letter(owner_id=user.id, sender=sender, recipient=recipient, filename=filename,
                               letter_date="1843-07-01")
        models.db.session.add(letter)
        models.db.session.flush()
        for number, body in enumerate(pages or [transcription], start=1):
            models.db.session.add(models.Page(letter_id=letter.id, page_number=number,
                                              file_path=f"x/page_{number}.png", transcription=body))
        for name in tags:
            models.db.session.add(models.Tag(letter_id=letter.id, name=name))
        models.db.session.flush()
        search.reindex_letter(letter.id)
        models.db.session.commit()
        return letter.id


def page_ids(models, letter_id):
    with models.app.app_context():
        return [p.id for p in models.Page.query.filter_by(letter_id=letter_id).order_by(models.Page.page_number)]


def found(client, query):
    """The home page body for a search."""
    response = client.get("/", query_string={"q": query})
    assert response.status_code == 200
    return response.get_data(as_text=True)


@pytest.fixture
def alice(client):
    login(client, "alice")
    return client


# ---- pure functions ----

def test_build_match_query_makes_each_word_a_prefix_and_requires_all():
    import search
    assert search.build_match_query("dear garden") == "dear:* & garden:*"


def test_build_match_query_keeps_only_letters_and_digits_so_no_query_syntax_gets_through():
    import search
    assert search.build_match_query("dear!&|() garden:* <-> 'x'") == "dear:* & garden:* & x:*"


@pytest.mark.parametrize("raw", ["", "   ", None, '"', "*", "-", "()", ":::"])
def test_build_match_query_returns_none_without_words(raw):
    import search
    assert search.build_match_query(raw) is None


def test_highlight_terms_marks_words_starting_with_each_term():
    import search
    html = search.highlight_terms("Dear garden, the gardens bloom. Gardening is fun. Bathe.", "the gard")
    assert html == Markup(
        "Dear <mark>garden</mark>, <mark>the</mark> <mark>gardens</mark> bloom. "
        "<mark>Gardening</mark> is fun. Bathe."
    )


def test_highlight_terms_escapes_html():
    import search
    html = search.highlight_terms("<script>alert(1)</script> garden", "garden")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "<mark>garden</mark>" in html


def test_highlight_terms_returns_none_when_nothing_matches():
    import search
    assert search.highlight_terms("nothing here", "garden") is None


def test_highlight_markup_escapes_before_marking():
    import search
    snippet = f"<b>x</b> {search.MARK_OPEN}garden{search.MARK_CLOSE}"
    assert search.highlight_markup(snippet) == Markup("&lt;b&gt;x&lt;/b&gt; <mark>garden</mark>")


# ---- searching ----

def test_transcription_word_finds_letter_and_highlights_it(alice, models):
    make_letter(models, "alice", "I walked in the garden today", filename="hit.png")
    make_letter(models, "alice", "Nothing relevant", filename="miss.png")
    body = found(alice, "garden")
    assert "hit.png" in body
    assert "miss.png" not in body
    assert "<mark>garden</mark>" in body


def test_search_is_case_insensitive_and_matches_prefixes(alice, models):
    make_letter(models, "alice", "The Garden is lovely", filename="hit.png")
    assert "hit.png" in found(alice, "GARD")


@pytest.mark.parametrize("field,value,query", [
    ("sender", "Winifred", "winif"),
    ("recipient", "Bartholomew", "bartholomew"),
    ("filename", "christmas_card.png", "christmas"),
])
def test_other_fields_are_searched(alice, models, field, value, query):
    make_letter(models, "alice", "plain text", **{"filename": "other.png", field: value})
    make_letter(models, "alice", "plain text", filename="unrelated.png", sender="Zed", recipient="Yan")
    body = found(alice, query)
    assert value in body
    assert "unrelated.png" not in body


def test_tags_are_searched(alice, models):
    make_letter(models, "alice", "plain text", filename="tagged.png", tags=["grandmother"])
    make_letter(models, "alice", "plain text", filename="untagged.png")
    body = found(alice, "grandmother")
    assert "tagged.png" in body
    assert "untagged.png" not in body


def test_all_words_must_match_even_across_pages(alice, models):
    make_letter(models, "alice", pages=["first page about gardens", "second page about roses"], filename="both.png")
    make_letter(models, "alice", "only roses here", filename="one.png")
    body = found(alice, "garden roses")
    assert "both.png" in body
    assert "one.png" not in body


def test_best_match_comes_first(alice, models):
    make_letter(models, "alice", "garden " + "filler " * 200, filename="weak.png")
    make_letter(models, "alice", "garden garden garden", filename="strong.png")
    body = found(alice, "garden")
    assert body.index("strong.png") < body.index("weak.png")


def test_other_users_letters_never_appear(client, models):
    login(client, "alice")
    login(client, "bob")
    make_letter(models, "alice", "secret garden", filename="alices.png")
    make_letter(models, "bob", "public garden", filename="bobs.png")
    body = found(client, "garden")  # logged in as bob
    assert "bobs.png" in body
    assert "alices.png" not in body


@pytest.mark.parametrize("hostile", [
    '"', "'", "*", "-", "AND", "OR", "NOT", "NEAR(", "NEAR(a b)", "col:x", "transcription:garden",
    "garden OR", "(", ")", "^garden", "a" * 5000, "\x02\x03", "; DROP TABLE letters; --",
])
def test_hostile_queries_do_not_error(alice, models, hostile):
    make_letter(models, "alice", "garden")
    assert alice.get("/", query_string={"q": hostile}).status_code == 200


def test_blank_query_lists_everything(alice, models):
    make_letter(models, "alice", "one", filename="a.png")
    make_letter(models, "alice", "two", filename="b.png")
    body = found(alice, "   ")
    assert "a.png" in body and "b.png" in body


def test_no_results_shows_a_message(alice, models):
    make_letter(models, "alice", "garden")
    body = found(alice, "zebra")
    assert "No letters match" in body
    assert "zebra" in body


def test_search_box_still_shown_when_there_are_no_results(alice, models):
    make_letter(models, "alice", "garden")
    assert 'name="q"' in found(alice, "zebra")


def test_snippet_does_not_execute_transcription_html(alice, models):
    make_letter(models, "alice", "<script>alert(1)</script> garden", filename="xss.png")
    body = found(alice, "garden")
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body
    assert "<mark>garden</mark>" in body


def test_query_text_is_escaped_in_the_page(alice, models):
    make_letter(models, "alice", "garden")
    body = found(alice, "<img src=x onerror=alert(1)>")
    assert "<img src=x" not in body


# ---- the index stays in step with edits ----

def test_autosave_makes_new_text_searchable(alice, models):
    letter_id = make_letter(models, "alice", "", filename="edit.png")
    page_id = page_ids(models, letter_id)[0]
    assert "edit.png" not in found(alice, "lighthouse")
    response = alice.post("/autosave", json={"page": page_id, "transcription": "a lighthouse on the cliff"})
    assert response.status_code == 200
    assert "edit.png" in found(alice, "lighthouse")
    alice.post("/autosave", json={"page": page_id, "transcription": "just a cliff"})
    assert "edit.png" not in found(alice, "lighthouse")


def test_submit_reindexes_text_and_tags(alice, models):
    letter_id = make_letter(models, "alice", "", filename="sub.png")
    page_id = page_ids(models, letter_id)[0]
    response = alice.post("/submit", data={"id": letter_id, "status": "draft", str(page_id): "a lighthouse",
                                           "tag": ["wartime"]})
    assert response.status_code == 302
    assert "sub.png" in found(alice, "lighthouse")
    assert "sub.png" in found(alice, "wartime")
    alice.post("/submit", data={"id": letter_id, "status": "draft", str(page_id): "a lighthouse"})
    assert "sub.png" not in found(alice, "wartime")


def test_upload_makes_letter_searchable_by_sender_and_filename(alice):
    data = {"file": [(io.BytesIO(PNG_BYTES), "postcard.png")], "sender": "Winifred", "recipient": "Sam",
            "date": "1900-01-01"}
    assert alice.post("/upload", data=data, content_type="multipart/form-data").status_code == 302
    assert "postcard.png" in found(alice, "winifred")
    assert "postcard.png" in found(alice, "postcard")


def test_deleted_letter_disappears_from_results(alice, models):
    letter_id = make_letter(models, "alice", "garden", filename="gone.png")
    assert "gone.png" in found(alice, "garden")
    assert alice.post(f"/delete/{letter_id}").status_code == 302
    assert "gone.png" not in found(alice, "garden")


def test_existing_letters_are_indexed_on_first_start(alice, models):
    """Letters saved before search existed (no search text yet) get indexed by init_search_index."""
    import search
    from sqlalchemy import text
    make_letter(models, "alice", "garden", filename="old.png")
    with models.app.app_context():
        models.db.session.execute(text("UPDATE letters SET search_text = NULL"))
        models.db.session.commit()
        search.init_search_index()
    assert "old.png" in found(alice, "garden")


# ---- details page ----

def test_details_shows_highlighted_matches_when_searched(alice, models):
    letter_id = make_letter(models, "alice", pages=["first garden page", "second page"])
    body = alice.get("/details", query_string={"id": letter_id, "q": "garden"}).get_data(as_text=True)
    assert "<mark>garden</mark>" in body
    assert body.count('class="matches"') == 1  # only the page with a match gets a preview


def test_details_without_query_has_no_matches_block(alice, models):
    letter_id = make_letter(models, "alice", "garden")
    body = alice.get("/details", query_string={"id": letter_id}).get_data(as_text=True)
    assert 'class="matches"' not in body
    assert "<mark>" not in body


def test_details_preview_escapes_html(alice, models):
    letter_id = make_letter(models, "alice", "<script>alert(1)</script> garden")
    body = alice.get("/details", query_string={"id": letter_id, "q": "garden"}).get_data(as_text=True)
    assert "<script>alert(1)</script>" not in body.split('class="matches"')[1]


def test_details_of_someone_elses_letter_is_404_even_with_query(client, models):
    login(client, "alice")
    login(client, "bob")
    letter_id = make_letter(models, "alice", "garden")
    assert client.get("/details", query_string={"id": letter_id, "q": "garden"}).status_code == 404


# ---- delete owner check (pre-existing bug) ----

def test_cannot_delete_someone_elses_letter(client, models):
    login(client, "alice")
    login(client, "bob")
    letter_id = make_letter(models, "alice", "garden", filename="alices.png")
    assert client.post(f"/delete/{letter_id}").status_code == 404
    with models.app.app_context():
        assert models.db.session.get(models.Letter, letter_id) is not None
    login(client, "alice")
    assert "alices.png" in found(client, "garden")


def test_delete_requires_login(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "garden")
    client.post("/logout")
    response = client.post(f"/delete/{letter_id}")
    assert response.status_code == 302 and "/login" in response.headers["Location"]
    with models.app.app_context():
        assert models.db.session.get(models.Letter, letter_id) is not None
