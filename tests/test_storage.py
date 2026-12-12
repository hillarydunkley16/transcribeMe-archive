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
