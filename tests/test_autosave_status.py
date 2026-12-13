"""Changing the status dropdown on the details page saves at once (POST /autosave-status)."""
import pytest

from conftest import login
from test_search import make_letter


@pytest.fixture
def alice(client):
    login(client, "alice")
    return client


def status_of(models, letter_id):
    with models.app.app_context():
        return models.db.session.get(models.Letter, letter_id).status


def test_choosing_reviewed_saves_it_and_answers_with_json(alice, models):
    letter_id = make_letter(models, "alice")

    response = alice.post("/autosave-status", json={"letter": str(letter_id), "status": "reviewed"})

    assert response.status_code == 200
    assert response.get_json() == {"status": "reviewed"}
    assert status_of(models, letter_id) == "reviewed"


def test_choosing_draft_again_saves_it(alice, models):
    letter_id = make_letter(models, "alice")
    alice.post("/autosave-status", json={"letter": letter_id, "status": "reviewed"})

    response = alice.post("/autosave-status", json={"letter": letter_id, "status": "draft"})

    assert response.status_code == 200
    assert status_of(models, letter_id) == "draft"


@pytest.mark.parametrize("bad_status", ["banana", "", "REVIEWED", None, 3, ["reviewed"]])
def test_only_draft_and_reviewed_are_accepted(alice, models, bad_status):
    letter_id = make_letter(models, "alice")

    response = alice.post("/autosave-status", json={"letter": letter_id, "status": bad_status})

    assert response.status_code == 400
    assert status_of(models, letter_id) == "draft"


@pytest.mark.parametrize("body", [{}, {"status": "reviewed"}, {"letter": "abc", "status": "reviewed"}, {"letter": None, "status": "reviewed"}])
def test_a_missing_or_invalid_letter_id_is_a_bad_request(alice, body):
    assert alice.post("/autosave-status", json=body).status_code == 400


def test_a_request_without_a_json_body_is_a_bad_request(alice):
    assert alice.post("/autosave-status", data="not json").status_code == 400


def test_someone_elses_letter_is_not_found_and_stays_unchanged(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice")
    client.post("/logout")
    login(client, "bob")

    response = client.post("/autosave-status", json={"letter": letter_id, "status": "reviewed"})

    assert response.status_code == 404
    assert status_of(models, letter_id) == "draft"


def test_a_letter_that_does_not_exist_is_not_found(alice):
    assert alice.post("/autosave-status", json={"letter": 99999, "status": "reviewed"}).status_code == 404


def test_logged_out_visitors_are_sent_to_log_in_and_nothing_changes(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice")
    client.post("/logout")

    response = client.post("/autosave-status", json={"letter": letter_id, "status": "reviewed"})

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
    assert status_of(models, letter_id) == "draft"
