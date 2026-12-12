"""storage.py keeps scan files behind three calls, so the rest of the app never touches paths."""
import os

import pytest

import storage


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("LETTER_ARCHIVE_UPLOADS", str(tmp_path))
    monkeypatch.delenv("STORAGE_BACKEND", raising=False)
    return tmp_path


def test_a_saved_scan_reads_back_exactly(root):
    storage.save_scan("abc/page_1.png", b"\x89PNG data")
    assert storage.read_scan("abc/page_1.png") == b"\x89PNG data"
    assert (root / "abc" / "page_1.png").read_bytes() == b"\x89PNG data"


def test_reading_a_missing_scan_raises_scan_not_found(root):
    with pytest.raises(storage.ScanNotFound):
        storage.read_scan("abc/nothing.png")


def test_a_deleted_scan_is_gone_and_its_empty_folder_too(root):
    storage.save_scan("abc/page_1.png", b"x")
    storage.delete_scan("abc/page_1.png")
    with pytest.raises(storage.ScanNotFound):
        storage.read_scan("abc/page_1.png")
    assert os.listdir(root) == []


def test_deleting_a_scan_leaves_the_folder_while_other_pages_remain(root):
    storage.save_scan("abc/page_1.png", b"x")
    storage.save_scan("abc/page_2.png", b"y")
    storage.delete_scan("abc/page_1.png")
    assert os.listdir(root / "abc") == ["page_2.png"]


def test_deleting_a_missing_scan_is_not_an_error(root):
    storage.delete_scan("abc/nothing.png")


@pytest.mark.parametrize("key", ["../outside.png", "abc/../../outside.png", "/etc/passwd", "", "abc\\..\\x.png", "a\x00b"])
def test_keys_that_could_leave_the_scan_folder_are_rejected(root, key):
    with pytest.raises(storage.ScanNotFound):
        storage.read_scan(key)
    with pytest.raises(storage.ScanNotFound):
        storage.save_scan(key, b"x")
    with pytest.raises(storage.ScanNotFound):
        storage.delete_scan(key)


def test_an_unknown_backend_is_refused(root, monkeypatch):
    monkeypatch.setenv("STORAGE_BACKEND", "carrier-pigeon")
    with pytest.raises(RuntimeError):
        storage.read_scan("abc/page_1.png")


# ---- Vercel Blob backend (the SDK is replaced by an in-memory fake, so nothing touches the network) ----

class FakeBlobSdk:
    def __init__(self):
        self.objects = {}
        self.calls = []

    def put_blob(self, pathname, body, *, access, content_type=None, allow_overwrite=False, **kwargs):
        self.calls.append(("put", pathname, access, content_type))
        self.objects[pathname] = bytes(body)

    def get_blob(self, pathname, *, access):
        from types import SimpleNamespace
        self.calls.append(("get", pathname, access))
        if pathname not in self.objects:
            from vercel.blob.errors import BlobNotFoundError
            raise BlobNotFoundError("missing")
        return SimpleNamespace(body=self.objects[pathname])

    def delete_blob(self, pathname, **kwargs):
        self.calls.append(("delete", pathname))
        self.objects.pop(pathname, None)


@pytest.fixture
def blob(monkeypatch):
    fake = FakeBlobSdk()
    monkeypatch.setenv("STORAGE_BACKEND", "blob")
    monkeypatch.setattr(storage, "_blob_sdk", lambda: fake)
    return fake


def test_blob_scan_round_trips_and_is_stored_privately_under_scans(blob):
    storage.save_scan("abc/page_1.png", b"png bytes")
    assert storage.read_scan("abc/page_1.png") == b"png bytes"
    assert ("put", "scans/abc/page_1.png", "private", "image/png") in blob.calls
    assert ("get", "scans/abc/page_1.png", "private") in blob.calls


def test_blob_missing_scan_raises_scan_not_found(blob):
    with pytest.raises(storage.ScanNotFound):
        storage.read_scan("abc/nothing.png")


def test_blob_delete_removes_the_scan_and_a_missing_one_is_fine(blob):
    storage.save_scan("abc/page_1.pdf", b"x")
    storage.delete_scan("abc/page_1.pdf")
    storage.delete_scan("abc/page_1.pdf")
    with pytest.raises(storage.ScanNotFound):
        storage.read_scan("abc/page_1.pdf")


@pytest.mark.parametrize("key", ["../outside.png", "/etc/passwd", "", "a//b.png", "a\\b.png"])
def test_blob_rejects_unsafe_keys_before_calling_the_sdk(blob, key):
    for call in (lambda: storage.read_scan(key), lambda: storage.save_scan(key, b"x"), lambda: storage.delete_scan(key)):
        with pytest.raises(storage.ScanNotFound):
            call()
    assert blob.calls == []


def test_blob_temporary_uploads_live_under_tmp_not_scans(blob):
    key = "tmp/u7/3f2b8c1e-5d4a-4b7e-9c0d-1a2b3c4d5e6f/a.pdf"
    blob.objects[key] = b"uploaded by the browser"
    assert storage.read_upload(key) == b"uploaded by the browser"
    storage.delete_upload(key)
    assert key not in blob.objects
    assert ("get", key, "private") in blob.calls and ("delete", key) in blob.calls


def test_blob_read_failures_become_storage_errors(blob, monkeypatch):
    def broken(*args, **kwargs):
        raise ConnectionError("network down")
    monkeypatch.setattr(blob, "get_blob", broken)
    with pytest.raises(storage.StorageError):
        storage.read_upload("tmp/u7/3f2b8c1e-5d4a-4b7e-9c0d-1a2b3c4d5e6f/a.pdf")


def test_direct_uploads_are_only_enabled_for_the_blob_backend(monkeypatch):
    monkeypatch.delenv("STORAGE_BACKEND", raising=False)
    assert storage.direct_uploads_enabled() is False
    monkeypatch.setenv("STORAGE_BACKEND", "blob")
    assert storage.direct_uploads_enabled() is True
