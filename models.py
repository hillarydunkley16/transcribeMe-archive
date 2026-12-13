from sqlalchemy.dialects.postgresql import TSVECTOR

from extensions import db


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.Text, nullable=False)
    hash = db.Column(db.Text, nullable=False)
    letters = db.relationship("Letter", backref="owner")


class Letter(db.Model):
    __tablename__ = "letters"
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    letter_date = db.Column(db.Text)
    sender = db.Column(db.Text)
    recipient = db.Column(db.Text)
    status = db.Column(db.Text, nullable=False, default="draft")
    pages = db.relationship("Page", backref="letter", order_by="Page.page_number")
    filename = db.Column(db.Text)
    tags = db.relationship("Tag", backref="letter", cascade="all, delete-orphan", order_by="Tag.id")
    # Full-text search (see search.py). search_text is the words of the letter as one string, kept in step by
    # search.reindex_letter. search_vector is computed from it by Postgres and indexed. 'simple' means no
    # stemming and no stop words, so every word the user typed can be found.
    search_text = db.Column(db.Text)
    search_vector = db.Column(TSVECTOR, db.Computed("to_tsvector('simple', coalesce(search_text, ''))", persisted=True))
    __table_args__ = (db.Index("ix_letters_search_vector", "search_vector", postgresql_using="gin"),)
    # The letter's share link, if it ever had one. Deleting the letter deletes the row (see sharing.py).
    share = db.relationship("ShareLink", back_populates="letter", uselist=False, cascade="all, delete-orphan")
    # Notes left on the letter by relatives and the owner. Deleting the letter deletes them; turning the link off keeps them.
    notes = db.relationship("Note", back_populates="letter", cascade="all, delete-orphan", order_by="Note.created_at, Note.id")


class Page(db.Model):
    __tablename__ = "pages"
    id = db.Column(db.Integer, primary_key=True)
    letter_id = db.Column(db.Integer, db.ForeignKey("letters.id"), nullable=False)
    page_number = db.Column(db.Integer, nullable=False)
    file_path = db.Column(db.Text, nullable=False)
    transcription = db.Column(db.Text)


class Tag(db.Model):
    __tablename__ = "tags"
    id = db.Column(db.Integer, primary_key=True)
    letter_id = db.Column(db.Integer, db.ForeignKey("letters.id"), nullable=False)
    name = db.Column(db.Text, nullable=False)


class Pairing(db.Model):
    """A short-lived link that lets a phone upload one letter for a user. Only the token's hash is stored."""
    __tablename__ = "pairings"
    id = db.Column(db.Integer, primary_key=True)
    token_hash = db.Column(db.Text, nullable=False, unique=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.Integer, nullable=False)
    expires_at = db.Column(db.Integer, nullable=False)  # seconds since the epoch
    status = db.Column(db.Text, nullable=False, default="waiting")  # waiting, claimed or done
    letter_id = db.Column(db.Integer)  # set when done; no foreign key so deleting the letter is unaffected


class RateHit(db.Model):
    """One counted request, for ratelimit.allow. Rows older than a limiter's window are pruned as it runs."""
    __tablename__ = "rate_hits"
    id = db.Column(db.Integer, primary_key=True)
    bucket = db.Column(db.Text, nullable=False)
    key = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.Integer, nullable=False)  # seconds since 1970, as in pairings
    __table_args__ = (db.Index("ix_rate_hits_lookup", "bucket", "key", "created_at"),)


class ShareLink(db.Model):
    """Whether a letter's share link is on, and which generation it is on. The token itself is never stored:
    sharing.make_token signs it with SECRET_KEY each time it is needed."""
    __tablename__ = "share_links"
    id = db.Column(db.Integer, primary_key=True)
    letter_id = db.Column(db.Integer, db.ForeignKey("letters.id"), nullable=False, unique=True)
    generation = db.Column(db.Integer, nullable=False, default=0)
    active = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.Integer, nullable=False)  # seconds since 1970, as in pairings
    turned_off_at = db.Column(db.Integer)
    letter = db.relationship("Letter", back_populates="share")


class Note(db.Model):
    """One note on a letter. The name is whatever the writer typed: it is not checked and not an account."""
    __tablename__ = "notes"
    id = db.Column(db.Integer, primary_key=True)
    letter_id = db.Column(db.Integer, db.ForeignKey("letters.id"), nullable=False, index=True)
    author_name = db.Column(db.Text, nullable=False)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.Integer, nullable=False)  # seconds since 1970, as in pairings
    letter = db.relationship("Letter", back_populates="notes")
