"""Share links (SPEC-share-links.md): the signed token, the table and the display helpers."""
import re

import pytest

from conftest import login
from test_search import make_letter


@pytest.fixture
def sharing(app):
    import sharing as module
    return module


def letter_obj(models, letter_id):
    return models.db.session.get(models.Letter, letter_id)


def made(models, **kwargs):
    login_user = kwargs.pop("owner", "alice")
    return make_letter(models, login_user, **kwargs)


@pytest.fixture
def two_letters(client, models):
    login(client)
    return made(models, filename="a.png"), made(models, filename="b.png")


# ---------- tokens and the table ----------

def test_create_then_off_then_create_gives_a_different_token_and_the_old_one_finds_nothing(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        letter = letter_obj(models, lid)
        first = sharing.create_link(letter)
        assert sharing.find_letter_by_token(first).id == lid
        sharing.turn_off(letter)
        assert sharing.find_letter_by_token(first) is None
        second = sharing.create_link(letter)
        assert second != first
        assert sharing.find_letter_by_token(first) is None
        assert sharing.find_letter_by_token(second).id == lid


def test_there_is_one_row_per_letter_however_often_it_is_made_again(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        letter = letter_obj(models, lid)
        for _ in range(3):
            sharing.create_link(letter)
        sharing.turn_off(letter)
        assert models.ShareLink.query.filter_by(letter_id=lid).count() == 1
        assert models.ShareLink.query.count() == 1


def test_making_a_link_again_while_it_is_on_replaces_it(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        letter = letter_obj(models, lid)
        first = sharing.create_link(letter)
        second = sharing.create_link(letter)
        assert first != second
        assert sharing.find_letter_by_token(first) is None
        assert sharing.find_letter_by_token(second).id == lid


def test_link_for_gives_the_same_link_each_time_and_none_when_off_or_never_made(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        letter = letter_obj(models, lid)
        assert sharing.link_for(letter) is None
        token = sharing.create_link(letter)
        assert sharing.link_for(letter) == token == sharing.link_for(letter)
        sharing.turn_off(letter)
        assert sharing.link_for(letter) is None


def test_turning_off_a_letter_that_was_never_shared_does_nothing(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        sharing.turn_off(letter_obj(models, lid))
        assert models.ShareLink.query.count() == 0


def test_no_token_or_mac_is_stored_anywhere(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        token = sharing.create_link(letter_obj(models, lid))
        mac = token.split("-", 2)[2]
        columns = {c.name for c in models.ShareLink.__table__.columns}
        assert not {"token", "mac"} & columns
        row = models.ShareLink.query.one()
        stored = " ".join(str(getattr(row, name)) for name in columns)
        assert mac not in stored and token not in stored


def test_a_different_secret_key_finds_nothing(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        token = sharing.create_link(letter_obj(models, lid))
        original = models.app.config["SECRET_KEY"]
        models.app.config["SECRET_KEY"] = original + "-rotated"
        try:
            assert sharing.find_letter_by_token(token) is None
        finally:
            models.app.config["SECRET_KEY"] = original
        assert sharing.find_letter_by_token(token).id == lid


def test_changing_any_one_character_finds_nothing(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        token = sharing.create_link(letter_obj(models, lid))
        for i, char in enumerate(token):
            other = "A" if char != "A" else "B"
            assert sharing.find_letter_by_token(token[:i] + other + token[i + 1:]) is None, i


def test_swapping_the_letter_id_or_the_generation_finds_nothing(two_letters, models, sharing):
    one, two = two_letters
    with models.app.app_context():
        a = sharing.create_link(letter_obj(models, one))
        b = sharing.create_link(letter_obj(models, two))
        a_id, a_gen, a_mac = a.split("-", 2)
        b_id, b_gen, b_mac = b.split("-", 2)
        assert sharing.find_letter_by_token(f"{b_id}-{a_gen}-{a_mac}") is None   # letter 2 with letter 1's mac
        assert sharing.find_letter_by_token(f"{a_id}-{int(a_gen) + 1}-{a_mac}") is None   # a newer generation, old mac
        assert sharing.find_letter_by_token(f"{a_id}-{a_gen}-{b_mac}") is None


@pytest.mark.parametrize("token", [
    "", None, "abc", "1-1", "1-1-", "-1-1-x", "1--" + "A" * 43, "1-1-" + "A" * 42, "1-1-" + "A" * 44,
    "99999999999999999999999-1-" + "A" * 43, "1-99999999999999999999999-" + "A" * 43,
    "1-1-" + "é" * 43, "x" * 10000, "../../etc/passwd", "1-1-" + "A" * 43 + "\n",
])
def test_malformed_tokens_find_nothing_and_do_not_raise(client, models, sharing, token):
    login(client)
    made(models, filename="a.png")
    with models.app.app_context():
        assert sharing.find_letter_by_token(token) is None


def test_a_token_for_a_letter_that_does_not_exist_finds_nothing(app, sharing):
    with app.app_context():
        assert sharing.find_letter_by_token(sharing.make_token(424242, 1)) is None


def test_deleting_a_letter_deletes_its_link_row(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        sharing.create_link(letter_obj(models, lid))
        letter = letter_obj(models, lid)
        for page in list(letter.pages):
            models.db.session.delete(page)
        models.db.session.delete(letter)
        models.db.session.commit()
        assert models.ShareLink.query.count() == 0


def test_init_db_creates_the_share_links_table(app, models):
    from sqlalchemy import inspect
    import schema
    with app.app_context():
        models.db.session.commit()
        models.db.metadata.tables["share_links"].drop(models.db.engine)
        schema.init_db()
        assert "share_links" in inspect(models.db.engine).get_table_names()


# ---------- heading, status, date ----------

@pytest.mark.parametrize("sender,recipient,date,expected", [
    ("Ada", "Bo", "2026-12-12", "Ada to Bo, Dec 12, 2026"),
    ("Ada", "Bo", "", "Ada to Bo"),
    ("Ada", "", "2026-12-12", "Ada, Dec 12, 2026"),
    ("", "Bo", "2026-12-12", "To Bo, Dec 12, 2026"),
    ("Ada", "", "", "Ada"),
    ("", "Bo", "", "To Bo"),
    ("", "", "2026-12-12", "Dec 12, 2026"),
    ("", "", "", "A shared letter"),
    (None, None, None, "A shared letter"),
    ("  ", " ", " ", "A shared letter"),
    ("Ada", "Bo", "not a date", "Ada to Bo, not a date"),
])
def test_heading_drops_missing_parts_with_their_joining_word(sharing, sender, recipient, date, expected):
    class L:
        pass
    letter = L()
    letter.sender, letter.recipient, letter.letter_date = sender, recipient, date
    assert sharing.heading_for(letter) == expected


@pytest.mark.parametrize("value,expected", [
    ("2026-12-12", "Dec 12, 2026"), ("2026-01-05", "Jan 5, 2026"), ("1944-05-01", "May 1, 1944"),
    ("", ""), (None, ""), ("  ", ""),
    ("2026-13-45", "2026-13-45"), ("12/12/2026", "12/12/2026"), ("sometime in the spring", "sometime in the spring"),
])
def test_format_date_reads_like_dec_12_2026_and_tolerates_bad_stored_values(sharing, value, expected):
    assert sharing.format_date(value) == expected


def test_status_line_wording(client, models, sharing):
    login(client)
    draft = made(models, transcription="some words", filename="d.png")
    blank = made(models, transcription="", filename="e.png")
    spaces = made(models, pages=["", "   "], filename="f.png")
    nopages = made(models, pages=[], filename="g.png")
    reviewed = made(models, transcription="some words", filename="r.png")
    with models.app.app_context():
        models.db.session.get(models.Letter, reviewed).status = "reviewed"
        models.db.session.commit()
        assert sharing.status_for(letter_obj(models, draft)) == "Transcribed by software; not yet checked"
        assert sharing.status_for(letter_obj(models, reviewed)) == "Checked by the owner"
        for lid in (blank, spaces, nopages):
            assert sharing.status_for(letter_obj(models, lid)) == "Not transcribed yet"


# ---------- T2: the bad-link page, shared headers and the limit ----------

BAD_TEXT = "It may have been typed wrong, or it may have been turned off. Ask the person who sent it to you for a new link."
STABLE_HEADERS = ("Content-Type", "Content-Length", "X-Robots-Tag", "Referrer-Policy", "Cache-Control")


def get_as(client, path, visitor="10.0.0.1"):
    return client.get(path, environ_overrides={"REMOTE_ADDR": visitor})


def shape(response):
    """Everything about a response that could tell two bad links apart (the Date header changes by itself)."""
    return (response.status_code, response.get_data(), {h: response.headers.get(h) for h in STABLE_HEADERS},
            sorted(name for name in response.headers.keys() if name not in STABLE_HEADERS and name != "Date"),
            response.headers.getlist("Set-Cookie"))


def test_every_kind_of_bad_link_gets_the_same_404_byte_for_byte(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        letter = letter_obj(models, lid)
        replaced = sharing.create_link(letter)
        live = sharing.create_link(letter)
        sharing.turn_off(letter)
        off = live
        other = sharing.make_token(lid, 99)
        unknown = sharing.make_token(424242, 1)
    cases = {
        "unknown": unknown, "off": off, "replaced": replaced, "other generation": other,
        "malformed": "not-a-token", "very long": "x" * 5000, "odd": "%20%00..%2f", "empty-ish": "-",
        "with slashes": "a/b/c", "page route of a bad token": "nope/page/1",
    }
    shapes = {name: shape(get_as(client, f"/s/{token}", visitor=f"v{i}")) for i, (name, token) in enumerate(cases.items())}
    first = next(iter(shapes.values()))
    for name, got in shapes.items():
        assert got == first, name
    status, body, headers, _, cookies = first
    assert status == 404 and cookies == []
    assert BAD_TEXT.encode() in body and b"This link isn" in body


def test_bad_link_page_has_the_screen_12_text_and_nothing_that_identifies_a_letter(client):
    token = "1-1-" + "A" * 43
    html = get_as(client, f"/s/{token}").get_data(as_text=True)
    assert "<title>Link not working</title>" in html
    assert "<h1>This link isn&#39;t working</h1>" in html or "<h1>This link isn't working</h1>" in html
    assert BAD_TEXT in html
    assert token not in html and "/s/" not in html
    assert re.findall(r'href="([^"]*)"', html).count("#main") == 1 and html.count("href=") == 3   # skip link and the two stylesheets
    assert "login" not in html.lower() and "Log In" not in html


def test_bad_link_page_is_not_the_owner_page(client):
    html = get_as(client, "/s/nope").get_data(as_text=True)
    assert "css/tokens.css" in html and "bootstrap" not in html.lower()
    assert "Upload" not in html and "Register" not in html and 'name="csrf-token"' not in html


def test_shared_responses_are_noindex_no_referrer_and_no_store(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        token = sharing.create_link(letter_obj(models, lid))
    for path in (f"/s/{token}", "/s/not-a-token"):
        response = get_as(client, path)
        assert response.headers["X-Robots-Tag"] == "noindex, nofollow", path
        assert response.headers["Referrer-Policy"] == "no-referrer", path
        assert response.headers["Cache-Control"] == "no-store", path
        assert 'name="robots" content="noindex"' in response.get_data(as_text=True) or response.status_code == 200


def test_the_limit_on_bad_links_is_per_visitor(client, models):
    models.app.config["BAD_LINK_LIMIT"] = 30
    for i in range(30):
        assert get_as(client, f"/s/bad{i}", visitor="203.0.113.5").status_code == 404, i
    blocked = get_as(client, "/s/bad31", visitor="203.0.113.5")
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == "60"
    assert blocked.headers["Cache-Control"] == "no-store" and blocked.headers["Referrer-Policy"] == "no-referrer"
    assert "Log In" not in blocked.get_data(as_text=True) and "Register" not in blocked.get_data(as_text=True)
    assert get_as(client, "/s/bad", visitor="203.0.113.6").status_code == 404   # someone else is not affected


def test_good_links_do_not_count_toward_the_limit(client, models, sharing):
    login(client)
    lid = made(models, filename="a.png")
    with models.app.app_context():
        token = sharing.create_link(letter_obj(models, lid))
    models.app.config["BAD_LINK_LIMIT"] = 2
    try:
        for _ in range(10):
            assert get_as(client, f"/s/{token}", visitor="198.51.100.9").status_code == 200
    finally:
        models.app.config["BAD_LINK_LIMIT"] = 30


def test_visitor_addresses_are_not_stored_as_written(client, models):
    get_as(client, "/s/nope", visitor="203.0.113.77")
    with models.app.app_context():
        keys = [hit.key for hit in models.RateHit.query.filter_by(bucket="bad-link")]
    assert keys and all("203.0.113.77" not in key for key in keys)


# ---------- T3: the shared view and the scan route ----------

from conftest import PNG_BYTES  # noqa: E402


def shared_link(models, sharing, lid):
    with models.app.app_context():
        return sharing.create_link(letter_obj(models, lid))


def page_ids_of(models, lid):
    with models.app.app_context():
        return [p.id for p in models.Page.query.filter_by(letter_id=lid).order_by(models.Page.page_number)]


def shared_html(client, token):
    response = get_as(client, f"/s/{token}")
    assert response.status_code == 200
    return response.get_data(as_text=True)


def test_shared_view_shows_heading_line_status_pages_and_notes_slot(client, models, sharing):
    login(client)
    lid = made(models, pages=["Dear Martha,", "Love, Ada"], sender="Ada", recipient="Martha", filename="secret-name.png")
    html = shared_html(client, shared_link(models, sharing, lid))
    assert "<title>Ada to Martha, Jul 1, 1843</title>" in html
    assert "<h1>Ada to Martha, Jul 1, 1843</h1>" in html
    assert "Someone shared this letter with you. You can read it and add a note." in html
    assert "Transcribed by software; not yet checked" in html
    assert "2 pages" in html and 'href="#notes"' in html and ">Jump to notes<" in html
    assert "Page 1 of 2" in html and "Page 2 of 2" in html
    assert "Dear Martha," in html and "Love, Ada" in html
    assert 'id="notes"' in html


def test_shared_view_is_bare_and_never_shows_owner_details(client, models, sharing):
    login(client)
    lid = made(models, transcription="hello", filename="secret-name.png")
    html = shared_html(client, shared_link(models, sharing, lid))
    for hidden in ("secret-name", "alice", "Log Out", "Upload", "Log In", "csrf", f"letter?id={lid}", "/details"):
        assert hidden not in html, hidden
    assert 'name="robots" content="noindex"' in html
    assert not re.search(r'(?:src|href)="https?://', html)
    assert "bootstrap" not in html.lower()


def test_one_page_letters_have_no_page_count_or_jump_link(client, models, sharing):
    login(client)
    lid = made(models, transcription="just one")
    html = shared_html(client, shared_link(models, sharing, lid))
    assert "Jump to notes" not in html and " pages" not in html
    assert "Page 1 of 1" in html


def test_flags_are_underlined_without_brackets_and_the_key_shows_only_when_there_are_flags(client, models, sharing):
    login(client)
    flagged = made(models, pages=["Dear [Martha?], the [illegible] farm"], filename="f.png")
    plain = made(models, pages=["Dear Martha"], filename="p.png")
    html = shared_html(client, shared_link(models, sharing, flagged))
    assert '<span class="flag">Martha</span>' in html and '<span class="flag">[illegible]</span>' in html
    assert "[Martha?]" not in html
    assert "Underlined words are ones the software wasn't sure of." in html or "wasn&#39;t sure of" in html
    html = shared_html(client, shared_link(models, sharing, plain))
    assert 'class="flag"' not in html and "Underlined words" not in html


def test_no_counts_or_banners_about_flags_for_relatives(client, models, sharing):
    login(client)
    lid = made(models, pages=["[a?] [b?] [c?]"])
    html = shared_html(client, shared_link(models, sharing, lid))
    assert "uncertain word" not in html and "3 " not in html.split("</h1>")[1].split("Page 1")[0].replace("1843", "")


def test_status_line_for_reviewed_and_untranscribed_letters(client, models, sharing):
    login(client)
    reviewed = made(models, transcription="words", filename="r.png")
    blank = made(models, transcription="", filename="b.png")
    with models.app.app_context():
        models.db.session.get(models.Letter, reviewed).status = "reviewed"
        models.db.session.commit()
    assert "Checked by the owner" in shared_html(client, shared_link(models, sharing, reviewed))
    html = shared_html(client, shared_link(models, sharing, blank))
    assert "Not transcribed yet" in html and "No transcription yet for this page." in html


def test_a_letter_with_no_pages_says_so(client, models, sharing):
    login(client)
    lid = made(models, transcription="x")
    with models.app.app_context():
        for page in models.Page.query.filter_by(letter_id=lid):
            models.db.session.delete(page)
        models.db.session.commit()
    html = shared_html(client, shared_link(models, sharing, lid))
    assert "This letter has no pages yet." in html and "Not transcribed yet" in html
    assert "Jump to notes" not in html and "Page 1" not in html and 'id="notes"' in html


def test_scans_link_to_the_token_scoped_route_and_open_in_a_new_tab(client, models, sharing):
    login(client)
    lid = made(models, pages=["one", "two"])
    token = shared_link(models, sharing, lid)
    first, second = page_ids_of(models, lid)
    html = shared_html(client, token)
    assert f'href="/s/{token}/page/{first}"' in html and f'src="/s/{token}/page/{second}"' in html
    assert 'target="_blank"' in html and 'rel="noopener noreferrer"' in html
    assert 'alt="Page 1 of 2, opens full size in a new tab"' in html
    assert "/upload/" not in html   # never the owner's file route


def test_pdf_pages_are_a_link_not_an_embedded_frame(client, models, sharing):
    login(client)
    lid = made(models, pages=["one", "two"])
    with models.app.app_context():
        models.Page.query.filter_by(letter_id=lid, page_number=2).one().file_path = "x/scan.pdf"
        models.db.session.commit()
    html = shared_html(client, shared_link(models, sharing, lid))
    assert "Open page 2 (PDF)" in html and "<iframe" not in html


def test_hostile_letter_text_is_escaped_everywhere(client, models, sharing):
    login(client)
    lid = made(models, pages=["<script>alert(1)</script> [<img src=x onerror=1>?]"],
               sender="<b>Ada</b>", recipient='"><svg onload=1>')
    html = shared_html(client, shared_link(models, sharing, lid))
    for raw in ("<script>alert", "<b>Ada", "<svg", "<img src=x"):
        assert raw not in html, raw
    assert "&lt;script&gt;" in html and "&lt;b&gt;Ada" in html
    assert set(re.findall(r'<span class="flag">', html)) == {'<span class="flag">'}


def test_shared_page_has_the_shared_headers(client, models, sharing):
    login(client)
    lid = made(models, transcription="x")
    response = get_as(client, f"/s/{shared_link(models, sharing, lid)}")
    assert response.headers["X-Robots-Tag"] == "noindex, nofollow"
    assert response.headers["Referrer-Policy"] == "no-referrer" and response.headers["Cache-Control"] == "no-store"


def test_the_scan_route_serves_a_page_of_this_letter_with_the_right_type(client, models, sharing, monkeypatch):
    import storage
    login(client)
    lid = made(models, transcription="x")
    token = shared_link(models, sharing, lid)
    (pid,) = page_ids_of(models, lid)
    seen = []
    monkeypatch.setattr(storage, "read_scan", lambda key: seen.append(key) or PNG_BYTES)
    response = get_as(client, f"/s/{token}/page/{pid}")
    assert response.status_code == 200 and response.data == PNG_BYTES
    assert response.headers["Content-Type"] == "image/png"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Cache-Control"] == "no-store" and response.headers["Referrer-Policy"] == "no-referrer"
    assert response.headers["X-Robots-Tag"] == "noindex, nofollow"
    assert seen == ["x/page_1.png"]   # the key comes from the database, never from the URL


def test_the_scan_route_content_types(client, models, sharing, monkeypatch):
    import storage
    login(client)
    lid = made(models, pages=["a", "b"])
    token = shared_link(models, sharing, lid)
    jpg, pdf = page_ids_of(models, lid)
    with models.app.app_context():
        models.db.session.get(models.Page, jpg).file_path = "x/p.JPG"
        models.db.session.get(models.Page, pdf).file_path = "x/p.pdf"
        models.db.session.commit()
    monkeypatch.setattr(storage, "read_scan", lambda key: b"data")
    assert get_as(client, f"/s/{token}/page/{jpg}").headers["Content-Type"] == "image/jpeg"
    assert get_as(client, f"/s/{token}/page/{pdf}").headers["Content-Type"] == "application/pdf"


def test_a_page_of_another_letter_gets_the_bad_link_page(client, models, sharing, monkeypatch):
    import storage
    login(client)
    mine = made(models, transcription="x", filename="a.png")
    theirs = made(models, transcription="y", filename="b.png")
    token = shared_link(models, sharing, mine)
    (their_page,) = page_ids_of(models, theirs)
    monkeypatch.setattr(storage, "read_scan", lambda key: PNG_BYTES)
    wrong = get_as(client, f"/s/{token}/page/{their_page}", visitor="v1")
    missing = get_as(client, f"/s/{token}/page/987654", visitor="v2")
    unknown = get_as(client, "/s/nope/page/1", visitor="v3")
    assert shape(wrong) == shape(missing) == shape(unknown)
    assert wrong.status_code == 404 and BAD_TEXT.encode() in wrong.data


def test_a_turned_off_link_serves_no_scan_and_no_page(client, models, sharing, monkeypatch):
    import storage
    login(client)
    lid = made(models, transcription="x")
    token = shared_link(models, sharing, lid)
    (pid,) = page_ids_of(models, lid)
    with models.app.app_context():
        sharing.turn_off(letter_obj(models, lid))
    monkeypatch.setattr(storage, "read_scan", lambda key: PNG_BYTES)
    for path in (f"/s/{token}", f"/s/{token}/page/{pid}"):
        response = get_as(client, path)
        assert response.status_code == 404 and BAD_TEXT.encode() in response.data


def test_a_missing_scan_file_looks_like_any_other_bad_link(client, models, sharing):
    login(client)
    lid = made(models, transcription="x")
    token = shared_link(models, sharing, lid)
    (pid,) = page_ids_of(models, lid)
    response = get_as(client, f"/s/{token}/page/{pid}")   # no file was ever saved for it
    assert response.status_code == 404 and BAD_TEXT.encode() in response.data


def test_an_unusual_file_type_is_not_served(client, models, sharing, monkeypatch):
    import storage
    login(client)
    lid = made(models, transcription="x")
    token = shared_link(models, sharing, lid)
    (pid,) = page_ids_of(models, lid)
    with models.app.app_context():
        models.db.session.get(models.Page, pid).file_path = "x/evil.html"
        models.db.session.commit()
    monkeypatch.setattr(storage, "read_scan", lambda key: b"<script>1</script>")
    response = get_as(client, f"/s/{token}/page/{pid}")
    assert response.status_code == 404 and b"<script>" not in response.data


def test_a_page_with_a_failed_image_has_a_readable_fallback(client, models, sharing):
    login(client)
    lid = made(models, transcription="the words")
    html = shared_html(client, shared_link(models, sharing, lid))
    assert "Page image unavailable. This link may have been turned off. Ask the person who sent it for a new link." in html
    assert "shared.js" in html


# ---------- T4: the owner's share page ----------

from sqlalchemy.exc import SQLAlchemyError  # noqa: E402


def share_page(client, lid):
    response = client.get(f"/share/{lid}")
    assert response.status_code == 200
    return response.get_data(as_text=True)


def link_in(html):
    found = re.search(r'<input[^>]*id="share-link"[^>]*value="([^"]+)"', html) or \
        re.search(r'<input[^>]*value="([^"]+)"[^>]*id="share-link"', html)
    return found.group(1) if found else None


def csrf_token_in(html):
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def test_owner_routes_need_a_login(client, models):
    login(client)
    lid = made(models, transcription="x")
    client.post("/logout")
    assert client.get(f"/share/{lid}").status_code == 302
    for action in ("create", "off"):
        assert client.post(f"/share/{lid}/{action}").status_code == 302
    with models.app.app_context():
        assert models.ShareLink.query.count() == 0


def test_someone_elses_letter_is_a_404_for_every_owner_route(client, models, sharing):
    login(client, "alice")
    lid = made(models, transcription="x")
    client.post("/logout")
    login(client, "bob")
    assert client.get(f"/share/{lid}").status_code == 404
    assert client.post(f"/share/{lid}/create").status_code == 404
    assert client.post(f"/share/{lid}/off").status_code == 404
    assert client.get("/share/999999").status_code == 404
    with models.app.app_context():
        assert models.ShareLink.query.count() == 0


def test_create_and_off_need_a_csrf_token(csrf_client, models, sharing):
    csrf_client.get("/register")
    login_page = csrf_client.get("/register").get_data(as_text=True)
    token = csrf_token_in(login_page)
    csrf_client.post("/register", data={"username": "alice", "password": "pw", "confirmation": "pw", "csrf_token": token})
    token = csrf_token_in(csrf_client.get("/login").get_data(as_text=True))
    csrf_client.post("/login", data={"username": "alice", "password": "pw", "csrf_token": token})
    lid = made(models, transcription="x")
    assert csrf_client.post(f"/share/{lid}/create").status_code == 400
    assert csrf_client.post(f"/share/{lid}/off").status_code == 400
    html = csrf_client.get(f"/share/{lid}").get_data(as_text=True)
    assert csrf_client.post(f"/share/{lid}/create", data={"csrf_token": csrf_token_in(html)}).status_code == 302
    html = csrf_client.get(f"/share/{lid}").get_data(as_text=True)
    assert link_in(html)
    assert csrf_client.post(f"/share/{lid}/off", data={"csrf_token": csrf_token_in(html)}).status_code == 302


def test_not_shared_state(client, models):
    login(client)
    lid = made(models, transcription="words")
    html = share_page(client, lid)
    assert "<title>Share this letter</title>" in html and "<h1>Share this letter</h1>" in html
    assert f'href="/details?id={lid}"' in html and "Back to letter" in html
    assert "Anyone with the link can read this letter and its notes, and can add notes. They can&#39;t change anything." in html \
        or "Anyone with the link can read this letter and its notes, and can add notes. They can't change anything." in html
    assert "Anyone you send the link to can also pass it on. You can turn the link off whenever you like." in html
    assert "This letter isn't shared." in html or "This letter isn&#39;t shared." in html
    assert re.search(r'<button[^>]*type="submit"[^>]*>Create link</button>', html)
    assert "share-link" not in html and "Copy link" not in html and "Turn off link" not in html
    assert "No notes yet." in html


def test_notice_matches_what_relatives_will_see(client, models, sharing):
    login(client)
    draft = made(models, transcription="words", filename="d.png")
    blank = made(models, transcription="", filename="b.png")
    reviewed = made(models, transcription="words", filename="r.png")
    with models.app.app_context():
        models.db.session.get(models.Letter, reviewed).status = "reviewed"
        models.db.session.commit()
    assert "They&#39;ll see: transcribed by software; not yet checked." in share_page(client, draft) \
        or "They'll see: transcribed by software; not yet checked." in share_page(client, draft)
    html = share_page(client, blank)
    assert "page images only" in html and "transcribed by software" not in html
    html = share_page(client, reviewed)
    assert "transcribed by software" not in html and "page images only" not in html


def test_a_letter_with_no_pages_cannot_be_shared(client, models):
    login(client)
    lid = made(models, transcription="x")
    with models.app.app_context():
        for page in models.Page.query.filter_by(letter_id=lid):
            models.db.session.delete(page)
        models.db.session.commit()
    html = share_page(client, lid)
    assert "Add at least one page before sharing." in html
    assert re.search(r'<button[^>]*disabled[^>]*>Create link</button>', html)
    response = client.post(f"/share/{lid}/create", follow_redirects=True)
    assert "Add at least one page before sharing." in response.get_data(as_text=True)
    with models.app.app_context():
        assert models.ShareLink.query.count() == 0


def test_creating_a_link_shows_it_and_it_opens_the_letter(client, models, sharing):
    login(client)
    lid = made(models, transcription="the words", sender="Ada", recipient="Bo")
    response = client.post(f"/share/{lid}/create", follow_redirects=True)
    html = response.get_data(as_text=True)
    assert "Link created." in html
    url = link_in(html)
    assert url and url.startswith("http") and "/s/" in url
    assert re.search(r'<input[^>]*id="share-link"[^>]*readonly', html) or re.search(r'<input[^>]*readonly[^>]*id="share-link"', html)
    assert 'for="share-link"' in html and "Link to this letter" in html
    assert "Copy link" in html and "Turn off link" in html and re.search(r"Created [A-Z][a-z]{2} \d{1,2}, \d{4}\.", html)
    relative = client.get(url.split("://", 1)[1].split("/", 1)[1].join(["/", ""]))
    assert relative.status_code == 200 and "Ada to Bo" in relative.get_data(as_text=True)


def test_the_link_shown_is_the_same_each_time_the_page_loads(client, models):
    login(client)
    lid = made(models, transcription="x")
    client.post(f"/share/{lid}/create")
    assert link_in(share_page(client, lid)) == link_in(share_page(client, lid))


def test_creating_again_replaces_the_link(client, models):
    login(client)
    lid = made(models, transcription="x")
    client.post(f"/share/{lid}/create")
    old = link_in(share_page(client, lid))
    client.post(f"/share/{lid}/create")
    new = link_in(share_page(client, lid))
    assert old != new
    old_path = "/" + old.split("/", 3)[3]
    assert client.get(old_path).status_code == 404
    assert client.get("/" + new.split("/", 3)[3]).status_code == 200


def test_turning_off_kills_the_link_and_shows_the_turned_off_state(client, models):
    login(client)
    lid = made(models, transcription="x")
    client.post(f"/share/{lid}/create")
    url = link_in(share_page(client, lid))
    html = client.post(f"/share/{lid}/off", follow_redirects=True).get_data(as_text=True)
    assert "Link turned off." in html
    assert "The link is turned off. Nobody can open the letter with it. Notes are kept." in html
    assert "Create a new link" in html and "A new link has a new address. The old one stays off." in html
    assert link_in(html) is None and "Copy link" not in html
    assert client.get("/" + url.split("/", 3)[3]).status_code == 404


def test_turn_off_is_a_confirmed_form_with_the_shared_confirm_pattern(client, models):
    login(client)
    lid = made(models, transcription="x")
    client.post(f"/share/{lid}/create")
    html = share_page(client, lid)
    form = re.search(r'<form[^>]*action="/share/%d/off"[^>]*>' % lid, html).group(0)
    assert 'data-confirm-question="Turn off this link? Anyone who has it won&#39;t be able to open the letter. Notes are kept."' in form \
        or "Anyone who has it won't be able to open the letter. Notes are kept." in form
    assert 'data-confirm-verb="turn off"' in form and "data-confirm-working=" in form
    assert re.search(r"<button[^>]*data-confirm-trigger[^>]*>Turn off link</button>", html)


def test_a_failed_create_says_so_and_shows_the_true_state(client, models, sharing, monkeypatch):
    login(client)
    lid = made(models, transcription="x")

    def boom(letter):
        raise SQLAlchemyError("down")
    monkeypatch.setattr(sharing, "create_link", boom)
    html = client.post(f"/share/{lid}/create", follow_redirects=True).get_data(as_text=True)
    assert "Not created. Couldn&#39;t create the link, so nothing is shared. Try again." in html \
        or "Not created. Couldn't create the link, so nothing is shared. Try again." in html
    assert 'role="alert"' in html and link_in(html) is None and "This letter isn" in html


def test_a_failed_turn_off_says_the_link_still_works(client, models, sharing, monkeypatch):
    login(client)
    lid = made(models, transcription="x")
    client.post(f"/share/{lid}/create")

    def boom(letter):
        raise SQLAlchemyError("down")
    monkeypatch.setattr(sharing, "turn_off", boom)
    html = client.post(f"/share/{lid}/off", follow_redirects=True).get_data(as_text=True)
    assert "Not turned off. Couldn&#39;t turn off the link, so it still works. Try again." in html \
        or "Not turned off. Couldn't turn off the link, so it still works. Try again." in html
    assert link_in(html) is not None


def test_pages_removed_after_sharing_are_explained(client, models):
    login(client)
    lid = made(models, transcription="x")
    client.post(f"/share/{lid}/create")
    with models.app.app_context():
        for page in models.Page.query.filter_by(letter_id=lid):
            models.db.session.delete(page)
        models.db.session.commit()
    html = share_page(client, lid)
    assert "This letter has no pages now. The link still works, and people who open it see" in html
    assert link_in(html) is not None


def test_the_share_page_loads_its_script_and_has_no_outside_requests(client, models):
    login(client)
    lid = made(models, transcription="x")
    client.post(f"/share/{lid}/create")
    html = share_page(client, lid)
    assert "share.js" in html and "confirm.js" in html
    assert not re.search(r'(?:src|href)="https?://', html)
    assert 'data-share-title="A letter shared with you"' in html


@pytest.mark.parametrize("stamp,expected", [(0, "Jan 1, 1970"), (1796000000, "Nov 30, 2026")])
def test_format_timestamp(sharing, stamp, expected):
    assert sharing.format_timestamp(stamp) == expected
    assert sharing.format_timestamp(None) == ""


# ---------- T5: the Shared marker, the Share link and the delete copy ----------

def index_row(client, filename):
    html = client.get("/").get_data(as_text=True)
    rows = re.findall(r'<tr class="data".*?</tr>', html, flags=re.S)
    return next(row for row in rows if f'data-filename="{filename}"' in row)


def test_index_marks_only_letters_with_a_live_link(client, models, sharing):
    login(client)
    shared = made(models, transcription="x", filename="shared.png")
    off = made(models, transcription="x", filename="off.png")
    never = made(models, transcription="x", filename="never.png")
    shared_link(models, sharing, shared)
    shared_link(models, sharing, off)
    with models.app.app_context():
        sharing.turn_off(letter_obj(models, off))
    assert ">Shared<" in index_row(client, "shared.png")
    assert "Shared" not in index_row(client, "off.png")
    assert "Shared" not in index_row(client, "never.png")


def test_index_does_not_mark_a_letter_shared_because_of_someone_elses_link(client, models, sharing):
    login(client, "alice")
    mine = made(models, transcription="x", filename="mine.png")
    client.post("/logout")
    login(client, "bob")
    theirs = made(models, owner="bob", transcription="x", filename="theirs.png")
    shared_link(models, sharing, theirs)
    client.post("/logout")
    login(client, "alice")
    assert "Shared" not in index_row(client, "mine.png")


def test_delete_confirm_mentions_the_link_only_for_a_shared_letter(client, models, sharing):
    login(client)
    shared = made(models, transcription="x", filename="shared.png")
    plain = made(models, transcription="x", filename="plain.png")
    shared_link(models, sharing, shared)
    assert "Its link will stop working." in index_row(client, "shared.png")
    assert "Its link will stop working." not in index_row(client, "plain.png")
    assert "Delete this letter, its pages and its notes?" in index_row(client, "shared.png")


def test_details_says_shared_or_not_shared_and_links_to_the_share_page(client, models, sharing):
    login(client)
    lid = made(models, transcription="x")
    html = client.get(f"/details?id={lid}").get_data(as_text=True)
    assert re.search(r'<span id="shared-marker">Not shared</span>', html)
    assert f'<a href="/share/{lid}">Share link</a>' in html
    shared_link(models, sharing, lid)
    html = client.get(f"/details?id={lid}").get_data(as_text=True)
    assert re.search(r'<span id="shared-marker">Shared</span>', html)
    with models.app.app_context():
        sharing.turn_off(letter_obj(models, lid))
    assert '<span id="shared-marker">Not shared</span>' in client.get(f"/details?id={lid}").get_data(as_text=True)


def test_deleting_a_letter_through_the_route_deletes_its_link_and_the_link_stops_working(client, models, sharing):
    login(client)
    lid = made(models, transcription="x")
    token = shared_link(models, sharing, lid)
    assert get_as(client, f"/s/{token}").status_code == 200
    assert client.post(f"/delete/{lid}").status_code == 302
    with models.app.app_context():
        assert models.ShareLink.query.count() == 0
    response = get_as(client, f"/s/{token}")
    assert response.status_code == 404 and BAD_TEXT.encode() in response.data


# ---------- T6: the whole journey, as the owner and a relative in a private window ----------

def test_whole_journey_create_open_turn_off_new_link(csrf_client, app, models):
    """Owner: details -> share -> create -> copy the link. Relative (fresh cookies): open it. Owner: turn off.
    Relative: reload and see the bad-link page. Owner: create again; the old link stays dead."""
    owner = csrf_client
    relative = app.test_client()   # a private window: no cookies, no login

    def token_from(page_html):
        return csrf_token_in(page_html)

    form = owner.get("/register").get_data(as_text=True)
    owner.post("/register", data={"username": "alice", "password": "pw", "confirmation": "pw", "csrf_token": token_from(form)})
    form = owner.get("/login").get_data(as_text=True)
    owner.post("/login", data={"username": "alice", "password": "pw", "csrf_token": token_from(form)})
    lid = made(models, pages=["Dear [Martha?],", "Love, Ada"], sender="Ada", recipient="Martha")

    details = owner.get(f"/details?id={lid}").get_data(as_text=True)
    assert "Not shared" in details and f"/share/{lid}" in details

    page = owner.get(f"/share/{lid}").get_data(as_text=True)
    owner.post(f"/share/{lid}/create", data={"csrf_token": csrf_token_in(page)})
    page = owner.get(f"/share/{lid}").get_data(as_text=True)
    first_url = link_in(page)
    first_path = "/" + first_url.split("/", 3)[3]
    assert "Shared" in owner.get(f"/details?id={lid}").get_data(as_text=True)

    shown = relative.get(first_path)
    assert shown.status_code == 200
    body = shown.get_data(as_text=True)
    assert "Ada to Martha" in body and '<span class="flag">Martha</span>' in body and "Page 2 of 2" in body
    assert relative.get("/").status_code == 302   # the relative has no way into the owner's pages
    assert relative.get(f"/details?id={lid}").status_code == 302

    owner.post(f"/share/{lid}/off", data={"csrf_token": csrf_token_in(page)})
    gone = relative.get(first_path)
    assert gone.status_code == 404 and BAD_TEXT in gone.get_data(as_text=True)

    page = owner.get(f"/share/{lid}").get_data(as_text=True)
    assert "The link is turned off." in page
    owner.post(f"/share/{lid}/create", data={"csrf_token": csrf_token_in(page)})
    second_url = link_in(owner.get(f"/share/{lid}").get_data(as_text=True))
    assert second_url != first_url
    assert relative.get(first_path).status_code == 404
    assert relative.get("/" + second_url.split("/", 3)[3]).status_code == 200


def test_shared_pages_send_no_referrer_even_though_owner_pages_do_not(client, models, sharing):
    login(client)
    lid = made(models, transcription="x")
    token = shared_link(models, sharing, lid)
    client.post("/logout")
    assert 'name="referrer" content="no-referrer"' in get_as(client, f"/s/{token}").get_data(as_text=True)
    assert 'name="referrer" content="no-referrer"' in get_as(client, "/s/not-a-link").get_data(as_text=True)


# ---------- Behind a proxy the limit must count the visitor, not the proxy ----------

def bad_link_keys(models):
    with models.app.app_context():
        return {row.key for row in models.RateHit.query.filter_by(bucket="bad-link")}


def test_the_bad_link_limit_counts_the_forwarded_visitor_not_the_proxy(client, models, app):
    app.config["BAD_LINK_LIMIT"] = 2
    def ask(forwarded):
        return client.get("/s/not-a-link", headers={"X-Forwarded-For": forwarded}, environ_overrides={"REMOTE_ADDR": "127.0.0.1"})
    assert [ask("203.0.113.5").status_code for _ in range(3)] == [404, 404, 429]
    assert ask("203.0.113.9").status_code == 404           # another visitor behind the same proxy is not blocked
    assert len(bad_link_keys(models)) == 2


def test_a_visitor_cannot_dodge_the_limit_by_writing_their_own_forwarded_header(client, models, app):
    """The proxy adds the real address on the right. Anything the visitor puts on the left is ignored."""
    app.config["BAD_LINK_LIMIT"] = 2
    def ask(forwarded):
        return client.get("/s/not-a-link", headers={"X-Forwarded-For": forwarded}, environ_overrides={"REMOTE_ADDR": "127.0.0.1"})
    codes = [ask(f"10.0.0.{n}, 203.0.113.5").status_code for n in range(3)]
    assert codes == [404, 404, 429]
