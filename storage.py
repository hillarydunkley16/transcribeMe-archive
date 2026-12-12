"""Where scan files live. The rest of the app calls save_scan, read_scan and delete_scan and never touches paths.

A scan is named by a key like "<letter folder>/page_1.png". The backend is chosen by STORAGE_BACKEND:
"local" (the default: files under LETTER_ARCHIVE_UPLOADS, or ./uploads) or "blob" (a private Vercel Blob
store, reached with BLOB_READ_WRITE_TOKEN).
"""
import mimetypes
import os

basedir = os.path.abspath(os.path.dirname(__file__))


class ScanNotFound(Exception):
    """No scan has this key (or the key is not a safe one)."""


class StorageError(Exception):
    """The backend could not save the scan (read-only disk, Blob unreachable, ...)."""


def local_root():
    return os.path.abspath(os.environ.get("LETTER_ARCHIVE_UPLOADS", os.path.join(basedir, "uploads")))


def _backend():
    name = os.environ.get("STORAGE_BACKEND", "").strip() or "local"
    if name == "local":
        return _local
    if name == "blob":
        return _blob
    raise RuntimeError(f"Unknown STORAGE_BACKEND '{name}'.")


def save_scan(key, data):
    backend = _backend()
    try:
        backend.save(key, data)
    except ScanNotFound:
        raise
    except Exception as error:
        raise StorageError(f"could not save {key}: {error}") from error


def read_scan(key):
    return _backend().read(key)


# Temporary uploads: files the browser put in Blob before Flask has validated them. They live under "tmp/",
# apart from the "scans/" area, and are deleted as soon as Flask has filed (or refused) them.
def read_upload(key):
    backend = _backend()
    try:
        return backend.read(key, area="uploads")
    except ScanNotFound:
        raise
    except Exception as error:
        raise StorageError(f"could not read {key}: {error}") from error


def delete_upload(key):
    _backend().delete(key, area="uploads")


def direct_uploads_enabled():
    """True when browsers should upload straight to Blob (only the blob backend can receive them)."""
    return (os.environ.get("STORAGE_BACKEND", "").strip() or "local") == "blob"


def delete_scan(key):
    _backend().delete(key)


def _parts(key):
    """A key split into its folders and file name. Anything that could point somewhere else is treated as not found."""
    parts = key.split("/") if isinstance(key, str) else []
    if not key or "\\" in key or "\x00" in key or key.startswith("/") or any(p in ("", ".", "..") for p in parts):
        raise ScanNotFound(key)
    return parts


class _local:
    @staticmethod
    def _path(key):
        """The file for a key inside the scan folder."""
        parts = _parts(key)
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
    def read(cls, key, area=None):
        try:
            with open(cls._path(key), "rb") as f:
                return f.read()
        except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
            raise ScanNotFound(key)

    @classmethod
    def delete(cls, key, area=None):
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


def _blob_sdk():
    from vercel.blob import sync
    return sync


class _blob:
    PREFIXES = {"scans": "scans/", "uploads": ""}  # temporary uploads (keys start "tmp/") never mix with scans

    @classmethod
    def _name(cls, key, area="scans"):
        return cls.PREFIXES[area] + "/".join(_parts(key))

    @classmethod
    def save(cls, key, data):
        _blob_sdk().put_blob(cls._name(key), data, access="private", allow_overwrite=True,
                             content_type=mimetypes.guess_type(key)[0] or "application/octet-stream")

    @classmethod
    def read(cls, key, area="scans"):
        from vercel.blob.errors import BlobNotFoundError
        try:
            return _blob_sdk().get_blob(cls._name(key, area), access="private").body
        except BlobNotFoundError:
            raise ScanNotFound(key)

    @classmethod
    def delete(cls, key, area="scans"):
        from vercel.blob.errors import BlobNotFoundError
        try:
            _blob_sdk().delete_blob(cls._name(key, area))
        except BlobNotFoundError:
            pass
