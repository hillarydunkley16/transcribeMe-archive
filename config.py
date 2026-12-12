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


def secret_key(value):
    """The key that signs session cookies. The app refuses to start without one."""
    value = (value or "").strip()
    if not value:
        raise RuntimeError("SECRET_KEY is not set. Set it to a long random string "
                           "(python -c \"import secrets; print(secrets.token_hex(32))\").")
    return value


def is_production(environ):
    """True on Vercel, or anywhere APP_ENV=production."""
    return bool(environ.get("VERCEL")) or environ.get("APP_ENV") == "production"


def cookie_settings(production):
    """Session cookie flags. Secure is off locally because plain http://localhost would not send it."""
    return {"SESSION_COOKIE_SECURE": bool(production), "SESSION_COOKIE_HTTPONLY": True,
            "SESSION_COOKIE_SAMESITE": "Lax"}
