"""A small rate limiter that keeps its counts in the database, so it works across serverless instances."""
import time

from sqlalchemy import delete, func, select

from extensions import db
from models import RateHit


def allow(bucket, key, limit, window_seconds, now=None):
    """Record one hit and say whether it is within `limit` hits per `window_seconds`.

    A refused hit is not recorded, so waiting out the window always works.
    """
    now = int(time.time()) if now is None else now
    cutoff = now - window_seconds
    match = (RateHit.bucket == bucket) & (RateHit.key == key)
    db.session.execute(delete(RateHit).where(match & (RateHit.created_at <= cutoff)))
    recent = db.session.scalar(select(func.count()).select_from(RateHit).where(match))
    if recent >= limit:
        db.session.commit()
        return False
    db.session.add(RateHit(bucket=bucket, key=key, created_at=now))
    db.session.commit()
    return True
