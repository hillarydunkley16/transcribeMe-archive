"""Database setup. init_db() is the only place tables, columns and indexes get created.

It is safe to run on an empty database, on one that is already up to date, and on one made by an older
version of the app. create_all never changes a table that already exists, so the columns added later
(full-text search) are added here with IF NOT EXISTS.
"""
from sqlalchemy import text

import search
from extensions import db

UPGRADES = [
    "ALTER TABLE letters ADD COLUMN IF NOT EXISTS search_text TEXT",
    "ALTER TABLE letters ADD COLUMN IF NOT EXISTS search_vector TSVECTOR "
    "GENERATED ALWAYS AS (to_tsvector('simple', coalesce(search_text, ''))) STORED",
    "CREATE INDEX IF NOT EXISTS ix_letters_search_vector ON letters USING gin (search_vector)",
]


def init_db():
    """Create missing tables, add missing columns and index letters that have no search text. Call inside an app context."""
    db.create_all()
    for statement in UPGRADES:
        db.session.execute(text(statement))
    db.session.commit()
    search.init_search_index()
