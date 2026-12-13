"""Create or update the database tables. Run it after changing DATABASE_URL and after each deploy that changes the schema:

    python scripts/init_db.py

Safe to run as often as you like.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from app import app  # noqa: E402
from schema import init_db  # noqa: E402

if __name__ == "__main__":
    with app.app_context():
        init_db()
    print("Database is up to date.")
