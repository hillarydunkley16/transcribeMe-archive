import re
import io
import os

from conftest import JPG_BYTES, PNG_BYTES, login, pdf_bytes


def upload(client, files):
    """POST to /upload. files is a list of (bytes, filename) pairs."""
    data = {
        "file": [(io.BytesIO(content), name) for content, name in files],
        "sender": "Ada",
        "recipient": "Charles",
        "date": "1843-07-01",
    }
    return client.post("/upload", data=data, content_type="multipart/form-data")


def letters_and_pages(app, models):
    with app.app_context():
        letters = models.Letter.query.all()
        pages = models.Page.query.order_by(models.Page.page_number).all()
        return [(l.id, l.filename) for l in letters], [(p.page_number, p.file_path) for p in pages]


def upload_folders(app):
    return os.listdir(app.config["UPLOAD_FOLDER"])


# ---- Baseline: current single-file behaviour ----

def test_single_pdf_becomes_one_letter_with_one_page_per_pdf_page(client, app, models):
    login(client)
    response = upload(client, [(pdf_bytes(2), "letter.pdf")])

    assert response.status_code == 302
    letters, pages = letters_and_pages(app, models)
    assert [name for _, name in letters] == ["letter.pdf"]
    assert [number for number, _ in pages] == [1, 2]
    for _, path in pages:
        assert os.path.isfile(os.path.join(app.config["UPLOAD_FOLDER"], path))


def test_single_image_becomes_one_page_letter(client, app, models):
    login(client)
    response = upload(client, [(PNG_BYTES, "scan.png")])

    assert response.status_code == 302
    letters, pages = letters_and_pages(app, models)
    assert [name for _, name in letters] == ["scan.png"]
    assert len(pages) == 1
    assert pages[0][1].endswith("/page_1.png")


def test_no_file_is_rejected(client, app, models):
    login(client)
    response = client.post("/upload", data={"sender": "Ada"}, content_type="multipart/form-data")

    assert response.status_code == 400
    assert b"Choose at least one file" in response.data
    assert letters_and_pages(app, models) == ([], [])
    assert upload_folders(app) == []


def test_wrong_type_is_rejected(client, app, models):
    login(client)
    response = upload(client, [(b"hello", "notes.txt")])

    assert response.status_code == 400
    assert b"Only PDF, PNG and JPG files are allowed." in response.data
    assert letters_and_pages(app, models) == ([], [])
    assert upload_folders(app) == []


def test_fake_image_is_rejected_and_cleaned_up(client, app, models):
    login(client)
    response = upload(client, [(b"just some text", "fake.png")])

    assert response.status_code == 400
    assert b"could not be read" in response.data
    assert letters_and_pages(app, models) == ([], [])
    assert upload_folders(app) == []


def test_only_the_owner_can_fetch_a_page(client, app, models):
    login(client, "alice")
    upload(client, [(JPG_BYTES, "scan.jpg")])
    _, pages = letters_and_pages(app, models)
    page_url = "/upload/" + pages[0][1]

    assert client.get(page_url).status_code == 200

    client.post("/logout")
    login(client, "bob")
    assert client.get(page_url).status_code == 404


# ---- T3: multi-image letters ----

def test_several_images_become_one_letter_in_natural_filename_order(client, app, models):
    login(client)
    # Sent out of order on purpose; natural order is a_1, b_2, b_10
    files = [(JPG_BYTES + b"ten", "b_10.jpg"), (PNG_BYTES + b"one", "a_1.png"), (PNG_BYTES + b"two", "b_2.png")]
    response = upload(client, files)

    assert response.status_code == 302
    letters, pages = letters_and_pages(app, models)
    assert [name for _, name in letters] == ["a_1.png"]  # first image after sorting
    assert [number for number, _ in pages] == [1, 2, 3]
    assert [path.split("/")[1] for _, path in pages] == ["page_1.png", "page_2.png", "page_3.jpg"]
    # Each page file holds the content of the matching upload
    contents = []
    for _, path in pages:
        with open(os.path.join(app.config["UPLOAD_FOLDER"], path), "rb") as f:
            contents.append(f.read())
    assert contents == [PNG_BYTES + b"one", PNG_BYTES + b"two", JPG_BYTES + b"ten"]
    # All pages live in one folder
    assert len(upload_folders(app)) == 1


def test_pdf_mixed_with_image_is_rejected(client, app, models):
    login(client)
    response = upload(client, [(pdf_bytes(1), "letter.pdf"), (PNG_BYTES, "scan.png")])

    assert response.status_code == 400
    assert b"Upload one PDF, or one or more images, not both." in response.data
    assert letters_and_pages(app, models) == ([], [])
    assert upload_folders(app) == []


def test_two_pdfs_are_rejected(client, app, models):
    login(client)
    response = upload(client, [(pdf_bytes(1), "one.pdf"), (pdf_bytes(1), "two.pdf")])

    assert response.status_code == 400
    assert b"Upload one PDF, or one or more images, not both." in response.data
    assert letters_and_pages(app, models) == ([], [])
    assert upload_folders(app) == []


def test_one_fake_image_rejects_the_whole_batch_and_names_it(client, app, models):
    login(client)
    files = [(PNG_BYTES, "page_a.png"), (b"not an image", "page_b.png"), (JPG_BYTES, "page_c.jpg")]
    response = upload(client, files)

    assert response.status_code == 400
    assert b"page_b.png could not be read" in response.data
    assert letters_and_pages(app, models) == ([], [])
    assert upload_folders(app) == []


def test_other_user_cannot_fetch_any_page_of_a_multi_image_letter(client, app, models):
    login(client, "alice")
    upload(client, [(PNG_BYTES, "p1.png"), (PNG_BYTES, "p2.png")])
    _, pages = letters_and_pages(app, models)
    urls = ["/upload/" + path for _, path in pages]
    assert [client.get(url).status_code for url in urls] == [200, 200]

    client.post("/logout")
    login(client, "bob")
    assert [client.get(url).status_code for url in urls] == [404, 404]


def test_upload_form_allows_multiple_files(client):
    login(client)
    html = client.get("/upload").data.decode()
    file_input = re.search(r'<input[^>]*name="file"[^>]*>', html).group(0)
    assert "multiple" in file_input


def test_natural_sort_key(models):
    names = ["scan_10.jpg", "Scan_2.jpg", "scan_1.jpg", "notes.png", "a.png"]
    assert sorted(names, key=models.natural_sort_key) == ["a.png", "notes.png", "scan_1.jpg", "Scan_2.jpg", "scan_10.jpg"]


# ---- the real reason is logged, not only the generic message ----

def test_a_file_that_cannot_be_read_is_logged_with_its_real_error(client, app, models, caplog):
    login(client)

    with caplog.at_level("ERROR"):
        response = upload(client, [(b"%PDF-1.4 this is not a real pdf", "broken.pdf")])

    assert response.status_code == 400
    assert "broken.pdf could not be read" in response.get_data(as_text=True)
    errors = [record for record in caplog.records if record.levelname == "ERROR"]
    assert errors, "the underlying error was swallowed"
    assert errors[0].exc_info is not None          # the traceback is there for whoever debugs it
    assert "broken.pdf" in errors[0].getMessage()
    assert "this is not a real pdf" not in errors[0].getMessage()   # never the file's contents


# ---- after a successful upload the browser is sent to the letter's details page ----

def new_letter_id(app, models):
    letters, _ = letters_and_pages(app, models)
    assert len(letters) == 1
    return letters[0][0]


def test_a_successful_upload_redirects_to_the_letters_details_page(client, app, models):
    login(client)

    response = upload(client, [(pdf_bytes(2), "letter.pdf")])

    assert response.status_code == 302
    assert response.headers["Location"] == f"/details?id={new_letter_id(app, models)}&uploaded=1"


def test_the_details_page_after_an_upload_says_so_and_links_to_upload_another(client, app, models):
    login(client)

    response = upload(client, [(pdf_bytes(2), "letter.pdf")])
    page = client.get(response.headers["Location"])

    body = page.get_data(as_text=True)
    assert page.status_code == 200
    assert "Letter uploaded" in body
    assert 'href="/upload"' in body
    letter_form = body[body.index('class="details-form'):body.index("</form>", body.index('class="details-form'))]
    assert letter_form.count("<textarea") == 2   # the letter's two pages, ready to transcribe (the note box is outside the form)


def test_the_details_page_without_the_upload_flag_has_no_upload_notice(client, app, models):
    login(client)
    upload(client, [(pdf_bytes(1), "letter.pdf")])

    body = client.get(f"/details?id={new_letter_id(app, models)}").get_data(as_text=True)

    assert "Letter uploaded" not in body


def test_refreshing_after_an_upload_does_not_upload_it_again(client, app, models):
    login(client)
    response = upload(client, [(pdf_bytes(1), "letter.pdf")])

    client.get(response.headers["Location"])
    client.get(response.headers["Location"])

    assert len(letters_and_pages(app, models)[0]) == 1


def test_a_rejected_upload_stays_on_the_upload_page_without_the_old_form(client, app, models):
    login(client)

    response = upload(client, [(b"not an image", "fake.png")])

    body = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "fake.png could not be read" in body
    assert "<select" not in body                  # no leftover status or Apple/Banana dropdowns
    assert "Submit transcriptions" not in body


def test_a_storage_failure_says_it_could_not_be_saved_and_leaves_nothing(client, app, models, monkeypatch, caplog):
    import storage

    def broken(key, data):
        raise storage.StorageError("disk is read-only")

    monkeypatch.setattr(storage, "save_scan", broken)
    login(client)
    response = upload(client, [(PNG_BYTES, "scan.png")])
    body = response.get_data(as_text=True)
    assert response.status_code == 503
    assert "could not be saved" in body and "could not be read" not in body
    letters, pages = letters_and_pages(app, models)
    assert letters == [] and pages == []
    assert "disk is read-only" in caplog.text
