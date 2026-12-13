"""schema.init_db builds the tables and brings an older database up to date. Safe to run any number of times."""
from sqlalchemy import inspect, text


def _letters_columns(models):
    return {c["name"] for c in inspect(models.db.engine).get_columns("letters")}


def _indexes(models):
    return {i["name"] for i in inspect(models.db.engine).get_indexes("letters")}


def test_builds_every_table_on_an_empty_database(app_module):
    import schema
    with app_module.app.app_context():
        app_module.db.drop_all()
        schema.init_db()
        tables = set(inspect(app_module.db.engine).get_table_names())
    assert {"users", "letters", "pages", "tags"} <= tables


def test_running_twice_changes_nothing_and_does_not_fail(app_module):
    import schema
    with app_module.app.app_context():
        schema.init_db()
        schema.init_db()
        assert "search_vector" in _letters_columns(app_module)
        assert "ix_letters_search_vector" in _indexes(app_module)


def test_upgrades_a_letters_table_that_predates_search(app_module):
    """The Neon production database has letters without the search columns; create_all would leave it that way."""
    import schema
    with app_module.app.app_context():
        schema.init_db()
        db = app_module.db
        db.session.execute(text("INSERT INTO users (username, hash) VALUES ('old', 'x')"))
        db.session.execute(text("INSERT INTO letters (owner_id, filename, status) "
                                "SELECT id, 'old.png', 'draft' FROM users WHERE username = 'old'"))
        db.session.commit()
        db.session.execute(text("DROP INDEX ix_letters_search_vector"))
        db.session.execute(text("ALTER TABLE letters DROP COLUMN search_vector"))
        db.session.execute(text("ALTER TABLE letters DROP COLUMN search_text"))
        db.session.commit()

        schema.init_db()

        assert {"search_text", "search_vector"} <= _letters_columns(app_module)
        assert "ix_letters_search_vector" in _indexes(app_module)
        # the existing letter was indexed, so it can be found
        found = db.session.execute(text("SELECT filename FROM letters WHERE search_vector @@ to_tsquery('simple', 'old:*')")).all()
        assert found == [("old.png",)]
