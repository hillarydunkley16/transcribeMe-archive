"""Settings read from the environment."""


def database_uri(url):
    """The SQLAlchemy URL for the DATABASE_URL value (Postgres, through the psycopg driver)."""
    url = (url or "").strip()
    if not url:
        raise RuntimeError("DATABASE_URL is not set. Point it at a Postgres database.")
    for scheme in ("postgres://", "postgresql://"):
        if url.startswith(scheme):
            # Hosts hand out postgres:// or postgresql://, which would pick the wrong driver
            return "postgresql+psycopg://" + url[len(scheme):]
    if url.startswith("postgresql+psycopg://"):
        return url
    raise RuntimeError("DATABASE_URL must be a Postgres URL (postgres://...).")
