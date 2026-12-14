import io 
import os

from conftest import login, pdf_bytes, JPG_BYTES, PNG_BYTES
from tests.test_upload import letters_and_pages

def upload(client, files):
    """POST to /upload. files is a list of (bytes, filename) pairs."""
    data = {
        "file": [(io.BytesIO(content), name) for content, name in files],
        "sender": "Ada",
        "recipient": "Charles",
        "date": "1843-07-01",
    }
    return client.post("/upload", data=data, content_type="multipart/form-data")

def test_single_letter(client, app, models):
    login(client)
    response = upload(client, [(pdf_bytes(2), "letter.pdf")])
    assert response.status_code == 200
    assert b"File uploaded successfully" in response.data
    letters, pages = letters_and_pages(app, models)
    assert [name for _, name in letters] == ["letter.pdf"]
    assert [number for number, _ in pages] == [1, 2]
    for _, path in pages:
        assert os.path.isfile(os.path.join(app.config["UPLOAD_FOLDER"], path))
    edited_data = {
        "id": 1, 
        "sender": "Hillary",
        "recipient": "Lucas",
        "letter_date": "1899-09-01",
        "status": "draft"
    }
    client.post("/submit", data= edited_data, content_type = "multipart/form-data")
    with app.app_context():
        letter = models.Letter.query.get(edited_data["id"])
        assert letter.sender == "Hillary"
        assert letter.recipient == "Lucas"
        assert letter.status == "draft"

def test_unchanged_fields(client, app, models):
    login(client)
    response = upload(client, [(pdf_bytes(2), "letter.pdf")])
    assert response.status_code == 200
    assert b"File uploaded successfully" in response.data
    edited_data = {
        "id": 1, 
        "status": "draft",
    }
    client.post("/submit", data= edited_data, content_type = "multipart/form-data")
    with app.app_context(): 
        letter = models.Letter.query.get(edited_data["id"])
        assert letter.sender == "Ada"
        assert letter.recipient == "Charles"
        assert letter.letter_date == "1843-07-01"

def test_other_user(client, app, models): 
    login(client)
    response = upload(client, [(pdf_bytes(2), "letter.pdf")])
    assert response.status_code == 200
    assert b"File uploaded successfully" in response.data
    letters, pages = letters_and_pages(app, models)
    assert [name for _, name in letters] == ["letter.pdf"]
    assert [number for number, _ in pages] == [1, 2]
    for _, path in pages:
        assert os.path.isfile(os.path.join(app.config["UPLOAD_FOLDER"], path))

    login(client, "bob", "bob123")
    edited_data = {
        "id": 1, 
        "sender": "Hillary",
        "recipient": "Lucas",
        "letter_date": "1899-09-01",
        "status": "draft"
    }
    client.post("/submit", data= edited_data, content_type = "multipart/form-data")
    with app.app_context(): 
        letter = models.Letter.query.get(edited_data["id"])
        assert letter.sender == "Ada"
        assert letter.recipient == "Charles"
        assert letter.letter_date == "1843-07-01"

# inputs = {
    #     "sender": "Grandma Ruth",
    #     "recipient": "Grandpa Joe",
    #     "date": "1944-09-01"

    # }

def test_three_inputs_details(client, app, models):
    login(client)
    upload(client, [(pdf_bytes(2), "letter.pdf")])
    letters, pages = letters_and_pages(app, models)
    letter_id, _ = letters[0]
    assert [name for _, name in letters] == ["letter.pdf"]
    assert [number for number, _ in pages] == [1, 2]
    for _, path in pages:
        assert os.path.isfile(os.path.join(app.config["UPLOAD_FOLDER"], path))
    response = client.get("/details", query_string={"id": letter_id})
    assert response.status_code == 200
    assert b'name="sender"' in response.data
    assert b'name="recipient"' in response.data
    assert b'name="date"' in response.data
    assert b'value="Ada"' in response.data
    assert b'value="Charles"' in response.data
    assert b'value="1843-07-01"' in response.data

def test_submit(client, app, models):
    login(client)
    upload(client, [(pdf_bytes(2), "letter.pdf")])
    letters, pages = letters_and_pages(app, models)
    letter_id, _ = letters[0]
   
    with app.app_context(): 
       page = models.Page.query.filter_by(letter_id=letter_id, page_number=1).first()
       page_id = page.id
    data = {
    "id": letter_id,
    "status": "draft",
    str(page_id): "abc 123",
    }
    client.post("/submit", data = data)
    with app.app_context():
        page = models.Page.query.filter_by(letter_id=letter_id, page_number=1).first()
        assert page.transcription == "abc 123"
