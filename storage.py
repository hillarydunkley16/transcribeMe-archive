"""Where scan files live. The rest of the app calls save_scan, read_scan and delete_scan and never touches paths.

A scan is named by a key like "<letter folder>/page_1.png". The backend is chosen by STORAGE_BACKEND
("local" by default: files under LETTER_ARCHIVE_UPLOADS, or ./uploads).
"""
import os

basedir = os.path.abspath(os.path.dirname(__file__))


class ScanNotFound(Exception):
    """No scan has this key (or the key is not a safe one)."""


def local_root():
    return os.path.abspath(os.environ.get("LETTER_ARCHIVE_UPLOADS", os.path.join(basedir, "uploads")))


def _backend():
    name = os.environ.get("STORAGE_BACKEND", "").strip() or "local"
    if name == "local":
        return _local
    raise RuntimeError(f"Unknown STORAGE_BACKEND '{name}'.")


def save_scan(key, data):
    _backend().save(key, data)


def read_scan(key):
    return _backend().read(key)


def delete_scan(key):
    _backend().delete(key)


class _local:
    @staticmethod
    def _path(key):
        """The file for a key. Anything that could point outside the scan folder is treated as not found."""
        parts = key.split("/") if isinstance(key, str) else []
        if not key or "\\" in key or "\x00" in key or key.startswith("/") or any(p in ("", ".", "..") for p in parts):
            raise ScanNotFound(key)
        root = local_root()
        path = os.path.abspath(os.path.join(root, *parts))
        if os.path.commonpath([root, path]) != root:
            raise ScanNotFound(key)
        return path

    @classmethod
    def save(cls, key, data):
        path = cls._path(key)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)

    @classmethod
    def read(cls, key):
        try:
            with open(cls._path(key), "rb") as f:
                return f.read()
        except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
            raise ScanNotFound(key)

    @classmethod
    def delete(cls, key):
        path = cls._path(key)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass
        folder = os.path.dirname(path)
        if folder != local_root():
            try:
                os.rmdir(folder)  # only succeeds when the letter's folder is now empty
            except OSError:
                pass
