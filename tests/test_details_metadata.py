from conftest import login
from test_search import found, make_letter, page_ids


def get_letter(models, letter_id):
    with models.app.app_context():
        letter = models.db.session.get(models.Letter, letter_id)
        return letter.sender, letter.recipient, letter.letter_date


def test_details_page_has_inputs_with_current_values(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "text", sender="Ada", recipient="Charles")
    body = client.get("/details", query_string={"id": letter_id}).get_data(as_text=True)
    assert 'name="sender"' in body and 'value="Ada"' in body
    assert 'name="recipient"' in body and 'value="Charles"' in body
    assert 'name="date"' in body and 'value="1843-07-01"' in body


def test_submit_saves_edited_metadata(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "text", sender="", recipient="")
    page_id = page_ids(models, letter_id)[0]
    response = client.post("/submit", data={"id": letter_id, "status": "draft", str(page_id): "text",
                                            "sender": "Winifred", "recipient": "Sam", "date": "1900-02-03"})
    assert response.status_code == 302
    assert get_letter(models, letter_id) == ("Winifred", "Sam", "1900-02-03")


def test_edited_sender_is_searchable(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "text", filename="findme.png", sender="")
    client.post("/submit", data={"id": letter_id, "status": "draft", "sender": "Winifred"})
    assert "findme.png" in found(client, "winifred")


def test_fields_missing_from_the_form_keep_their_old_value(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "text", sender="Ada", recipient="Charles")
    client.post("/submit", data={"id": letter_id, "status": "draft"})
    assert get_letter(models, letter_id) == ("Ada", "Charles", "1843-07-01")


def test_metadata_html_is_escaped_in_the_inputs(client, models):
    login(client, "alice")
    letter_id = make_letter(models, "alice", "text", sender='"><script>alert(1)</script>')
    body = client.get("/details", query_string={"id": letter_id}).get_data(as_text=True)
    assert "<script>alert(1)</script>" not in body


def test_cannot_edit_someone_elses_letter(client, models):
    login(client, "alice")
    login(client, "bob")
    letter_id = make_letter(models, "alice", "text", sender="Ada")
    response = client.post("/submit", data={"id": letter_id, "status": "draft", "sender": "Mallory"})
    assert response.status_code == 400
    assert get_letter(models, letter_id)[0] == "Ada"
