"""The app reads its database from DATABASE_URL (Postgres only)."""
import pytest

from config import database_uri


def test_postgres_scheme_is_rewritten_for_the_psycopg_driver():
    # Neon and Vercel hand out postgres://, which SQLAlchemy no longer accepts
    assert database_uri("postgres://u:p@host/db") == "postgresql+psycopg://u:p@host/db"


def test_postgresql_scheme_is_rewritten_for_the_psycopg_driver():
    assert database_uri("postgresql://u:p@host/db") == "postgresql+psycopg://u:p@host/db"


def test_driver_already_named_is_left_alone():
    assert database_uri("postgresql+psycopg://u:p@host/db") == "postgresql+psycopg://u:p@host/db"


def test_query_string_such_as_sslmode_is_kept():
    assert database_uri("postgres://u:p@host/db?sslmode=require") == "postgresql+psycopg://u:p@host/db?sslmode=require"


@pytest.mark.parametrize("value", [None, "", "   "])
def test_a_missing_url_says_which_variable_to_set(value):
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        database_uri(value)


def test_a_non_postgres_url_is_refused():
    with pytest.raises(RuntimeError, match="Postgres"):
        database_uri("sqlite:///transcribe.db")
