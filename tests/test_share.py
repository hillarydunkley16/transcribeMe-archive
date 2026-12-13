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
