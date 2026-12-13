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
