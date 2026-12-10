"""Phone pairing: a one-time, 10-minute token that lets a phone upload a single letter.

The raw token only ever exists in the QR/URL. The database holds its SHA-256 hash.
"""
import hashlib
import secrets
import time

import segno
from sqlalchemy import text

from extensions import db

LIFETIME_SECONDS = 10 * 60
KEEP_SECONDS = 24 * 60 * 60  # expired rows older than this are deleted when a new pairing is made


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def create_pairing(user_id):
    """Make a pairing for this user and return the raw token."""
    now = int(time.time())
    db.session.execute(text("DELETE FROM pairings WHERE created_at < :cutoff"), {"cutoff": now - KEEP_SECONDS})
    token = secrets.token_urlsafe(32)
    db.session.execute(text("""
        INSERT INTO pairings (token_hash, user_id, created_at, expires_at, status)
        VALUES (:hash, :user_id, :now, :expires, 'waiting')
    """), {"hash": hash_token(token), "user_id": user_id, "now": now, "expires": now + LIFETIME_SECONDS})
    db.session.commit()
    return token


def is_usable(token):
    """True if the token is waiting and not expired (for showing the phone page)."""
    return db.session.execute(text("""
        SELECT 1 FROM pairings WHERE token_hash = :hash AND status = 'waiting' AND expires_at > :now
    """), {"hash": hash_token(token), "now": int(time.time())}).first() is not None


def claim_pairing(token):
    """Spend a waiting, unexpired token. Returns (pairing_id, user_id), or None if it can't be used.
    One UPDATE does the check and the change, so only one of two simultaneous requests wins."""
    token_hash = hash_token(token)
    result = db.session.execute(text("""
        UPDATE pairings SET status = 'claimed'
        WHERE token_hash = :hash AND status = 'waiting' AND expires_at > :now
    """), {"hash": token_hash, "now": int(time.time())})
    if result.rowcount != 1:
        db.session.rollback()
        return None
    row = db.session.execute(text("SELECT id, user_id FROM pairings WHERE token_hash = :hash"),
                             {"hash": token_hash}).one()
    db.session.commit()
    return row.id, row.user_id


def release_pairing(pairing_id):
    """Give a claimed token back (the upload failed) so the phone can try again before it expires."""
    db.session.execute(text("UPDATE pairings SET status = 'waiting' WHERE id = :id AND status = 'claimed'"),
                       {"id": pairing_id})
    db.session.commit()


def finish_pairing(pairing_id, letter_id):
    """Mark the pairing done. Does not commit: call it in the same transaction as the letter."""
    db.session.execute(text("UPDATE pairings SET status = 'done', letter_id = :letter_id WHERE id = :id"),
                       {"id": pairing_id, "letter_id": letter_id})


def pairing_status(token, user_id):
    """{'status': 'waiting'|'done'|'expired', 'letter_id': int|None} for the user who made the pairing,
    or None if there is no such pairing for that user."""
    row = db.session.execute(text("""
        SELECT status, letter_id, expires_at FROM pairings WHERE token_hash = :hash AND user_id = :user_id
    """), {"hash": hash_token(token), "user_id": user_id}).first()
    if row is None:
        return None
    if row.status == "done":
        return {"status": "done", "letter_id": row.letter_id}
    if row.expires_at <= int(time.time()):
        return {"status": "expired", "letter_id": None}
    return {"status": "waiting", "letter_id": None}


def qr_svg(url):
    """The QR code for url as an inline <svg> string, made here so the URL never leaves the server."""
    return segno.make(url, error="m").svg_inline(scale=5, border=2)
