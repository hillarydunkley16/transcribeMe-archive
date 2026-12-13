"""Share links (see SPEC-share-links.md).

A link's token is "<letter_id>-<generation>-<mac>". The mac is an HMAC of the letter id and generation, made with
SECRET_KEY, so nothing secret is stored: the database only says whether the link is on and which generation it is.
Making a link again raises the generation, which kills every earlier link. Changing SECRET_KEY kills all of them.
"""
import base64
import hashlib
import hmac
import re
import time
from datetime import datetime, timezone

from flask import current_app

from extensions import db
from models import ShareLink

# At most 9 digits each, so a huge number in a made-up token can never reach the database as an integer.
TOKEN = re.compile(r"(\d{1,9})-(\d{1,9})-([A-Za-z0-9_-]{43})")


def make_token(letter_id, generation):
    """The token for this letter and generation. It is worked out again each time, so nothing secret is stored."""
    key = current_app.config["SECRET_KEY"].encode()
    digest = hmac.new(key, f"share-link:{letter_id}:{generation}".encode(), hashlib.sha256).digest()
    return f"{letter_id}-{generation}-{base64.urlsafe_b64encode(digest).decode().rstrip('=')}"


def create_link(letter):
    """Turn the letter's link on as a new generation, so any earlier link stops working. Returns the new token."""
    link = letter.share
    if link is None:
        link = ShareLink(letter_id=letter.id, generation=0, created_at=int(time.time()))
        db.session.add(link)
    link.generation += 1
    link.active = True
    link.turned_off_at = None
    db.session.commit()
    return make_token(letter.id, link.generation)


def turn_off(letter):
    """Turn the link off. Does nothing for a letter that was never shared."""
    link = letter.share
    if link is not None and link.active:
        link.active = False
        link.turned_off_at = int(time.time())
        db.session.commit()


def link_for(letter):
    """The letter's current token, or None when it is off or was never made. The owner can copy it again later."""
    link = letter.share
    if link is None or not link.active:
        return None
    return make_token(letter.id, link.generation)


def find_letter_by_token(token):
    """The letter this token opens, or None. Off, replaced, made-up and malformed tokens all give None.

    The mac is always worked out and compared, even when the letter does not exist, so how long the answer
    takes does not say which case failed.
    """
    token = token if isinstance(token, str) else ""
    match = TOKEN.fullmatch(token)
    letter_id, generation = (int(match[1]), int(match[2])) if match else (0, 0)
    link = db.session.execute(db.select(ShareLink).filter_by(letter_id=letter_id)).scalars().first()
    expected = make_token(letter_id, generation)
    good = (match is not None and hmac.compare_digest(expected.encode(), token.encode())
            and link is not None and link.active and link.generation == generation)
    return link.letter if good else None


def format_date(value):
    """A stored date as "Dec 12, 2026". The column is free text, so anything that is not a date comes back as typed."""
    text = (value or "").strip()
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        return text
    return f"{parsed.strftime('%b')} {parsed.day}, {parsed.year}"


def format_timestamp(seconds):
    """A stored time (seconds since 1970) as "Dec 12, 2026", or "" when there is none."""
    if seconds is None:
        return ""
    when = datetime.fromtimestamp(seconds, timezone.utc)
    return f"{when.strftime('%b')} {when.day}, {when.year}"


def heading_for(letter):
    """"Sender to Recipient, Dec 12, 2026". A missing part goes with its joining word; with none, "A shared letter"."""
    sender = (letter.sender or "").strip()
    recipient = (letter.recipient or "").strip()
    date = format_date(letter.letter_date)
    if sender and recipient:
        who = f"{sender} to {recipient}"
    elif sender:
        who = sender
    elif recipient:
        who = f"To {recipient}"
    else:
        who = ""
    heading = ", ".join(part for part in (who, date) if part)
    return heading or "A shared letter"


def status_for(letter):
    """The plain status line under the heading."""
    if not any((page.transcription or "").strip() for page in letter.pages):
        return "Not transcribed yet"
    return "Checked by the owner" if letter.status == "reviewed" else "Transcribed by software; not yet checked"
