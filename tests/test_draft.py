"""Tests for the Generate draft route (SPEC-claude-drafts.md).

The Claude call is replaced by a fake, so these tests never touch the network. Each blocked case
also checks that the fake was never called: a blocked request must not cost an API call.
"""
import pytest

from conftest import login
from test_search import found, make_letter, page_ids


class FakeDrafter:
    """Stands in for drafting.draft_page. Records its calls and returns canned text or raises."""

    def __init__(self, text="Dear Ada, the weather was fine.", error=None, during=None):
        self.text = text
        self.error = error
        self.during = during  # optional callback run "while Claude is working"
        self.calls = []

    def __call__(self, file_path, model):
        self.calls.append((file_path, model))
        if self.during:
            self.during()
        if self.error:
            raise self.error
        return self.text


@pytest.fixture
def drafter(monkeypatch):
    """A configured server (key set) whose Claude call is a FakeDrafter."""
    import drafting
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")
    fake = FakeDrafter()
    monkeypatch.setattr(drafting, "draft_page", fake)
    return fake


def post_draft(client, page_id):
    return client.post("/draft", json={"page": page_id})


def page_text(models, page_id):
    with models.app.app_context():
        return models.db.session.get(models.Page, page_id).transcription


def set_status(models, letter_id, status):
    with models.app.app_context():
        models.db.session.get(models.Letter, letter_id).status = status
        models.db.session.commit()


def test_draft_fills_an_empty_page_and_returns_the_text(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    page_id = page_ids(models, letter_id)[0]

    response = post_draft(client, page_id)

    assert response.status_code == 200
    assert response.get_json() == {"status": "drafted", "transcription": drafter.text}
    assert page_text(models, page_id) == drafter.text
    assert len(drafter.calls) == 1


def test_drafted_text_is_searchable_straight_away(client, models, drafter):
    login(client, "alice")
    drafter.text = "Dear Ada, the zeppelin landed safely."
    letter_id = make_letter(models, "alice", "", filename="findme.png")
    post_draft(client, page_ids(models, letter_id)[0])

    assert "findme.png" in found(client, "zeppelin")


def test_a_whitespace_only_page_counts_as_empty(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "  \n ")
    page_id = page_ids(models, letter_id)[0]

    assert post_draft(client, page_id).status_code == 200
    assert page_text(models, page_id) == drafter.text


def test_reviewed_letter_is_blocked_and_claude_is_not_called(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    set_status(models, letter_id, "reviewed")
    page_id = page_ids(models, letter_id)[0]

    response = post_draft(client, page_id)

    assert response.status_code == 409
    assert "reviewed" in response.get_json()["error"]
    assert page_text(models, page_id) == ""
    assert drafter.calls == []


def test_page_with_text_is_blocked_and_text_is_unchanged(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "My own words")
    page_id = page_ids(models, letter_id)[0]

    response = post_draft(client, page_id)

    assert response.status_code == 409
    assert "error" in response.get_json()
    assert page_text(models, page_id) == "My own words"
    assert drafter.calls == []


def test_text_typed_while_claude_works_is_kept(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    page_id = page_ids(models, letter_id)[0]

    def user_types_meanwhile():
        with models.app.app_context():
            models.db.session.get(models.Page, page_id).transcription = "Typed by hand"
            models.db.session.commit()

    drafter.during = user_types_meanwhile

    response = post_draft(client, page_id)

    assert response.status_code == 409
    assert page_text(models, page_id) == "Typed by hand"


def test_another_users_page_looks_like_a_missing_page(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    page_id = page_ids(models, letter_id)[0]
    client.post("/logout")
    login(client, "bob")

    response = post_draft(client, page_id)

    assert response.status_code == 404
    assert page_text(models, page_id) == ""
    assert drafter.calls == []


def test_unknown_page_is_404(client, models, drafter):
    login(client, "alice")
    assert post_draft(client, 99999).status_code == 404
    assert drafter.calls == []


@pytest.mark.parametrize("body", [{}, {"page": "abc"}, {"page": None}, {"page": ""}])
def test_missing_or_bad_page_id_is_400(client, models, drafter, body):
    login(client, "alice")
    response = client.post("/draft", json=body)
    assert response.status_code == 400
    assert drafter.calls == []


def test_non_json_body_is_400(client, models, drafter):
    login(client, "alice")
    assert client.post("/draft", data="page=1").status_code == 400


def test_logged_out_user_is_sent_to_login(client, models, drafter):
    response = post_draft(client, 1)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
    assert drafter.calls == []


def test_without_an_api_key_the_route_answers_503_and_does_not_call_claude(client, models, drafter, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    page_id = page_ids(models, letter_id)[0]

    response = post_draft(client, page_id)

    assert response.status_code == 503
    assert "isn't set up" in response.get_json()["error"]
    assert page_text(models, page_id) == ""
    assert drafter.calls == []


def test_a_claude_failure_shows_its_message_and_leaves_the_page_alone(client, models, drafter):
    import drafting
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    page_id = page_ids(models, letter_id)[0]
    drafter.error = drafting.DraftError("Claude is busy right now. Try again in a minute.", 503)

    response = post_draft(client, page_id)

    assert response.status_code == 503
    assert response.get_json() == {"error": "Claude is busy right now. Try again in a minute."}
    assert page_text(models, page_id) == ""


# --- the details page ---

def details_body(client, letter_id):
    response = client.get("/details", query_string={"id": letter_id})
    assert response.status_code == 200
    return response.get_data(as_text=True)


def test_details_page_has_a_generate_draft_button_for_every_page_when_a_key_is_set(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", pages=["", ""])

    body = details_body(client, letter_id)

    assert body.count("Generate draft") == 2
    for page_id in page_ids(models, letter_id):
        assert f'data-page="{page_id}"' in body
    assert "draft.js" in body


def test_details_page_has_no_button_and_no_script_without_a_key(client, models, drafter, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")

    body = details_body(client, letter_id)

    assert "Generate draft" not in body
    assert "draft.js" not in body


def test_a_blank_key_hides_the_button_too(client, models, drafter, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "  ")
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    assert "Generate draft" not in details_body(client, letter_id)


def test_button_is_disabled_with_a_reason_on_a_reviewed_letter(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    set_status(models, letter_id, "reviewed")

    body = details_body(client, letter_id)

    assert "Generate draft" in body
    assert "disabled" in body
    assert drafting_reviewed_reason() in body


def test_button_is_enabled_on_a_draft_letter(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    assert 'data-draft-button disabled' not in details_body(client, letter_id)


def test_status_dropdown_carries_the_reviewed_reason_so_the_page_can_disable_the_button(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")   # a draft letter: the page may need to disable the button later

    body = details_body(client, letter_id)

    assert f'data-reviewed-message="{drafting_reviewed_reason()}"' in body


def test_the_api_key_never_appears_in_the_page(client, models, drafter):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "")
    assert "test-key-not-real" not in details_body(client, letter_id)


def drafting_reviewed_reason():
    import drafting
    return drafting.REVIEWED_MESSAGE
