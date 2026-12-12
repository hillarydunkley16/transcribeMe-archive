"""The database-backed rate limiter (SPEC-csrf-and-limits). Tests pass `now` so no one waits."""
import pytest


@pytest.fixture
def allow(app):
    import ratelimit

    def call(*args, **kwargs):
        with app.app_context():
            return ratelimit.allow(*args, **kwargs)
    return call


def hits(app, models, bucket=None, key=None):
    with app.app_context():
        query = models.RateHit.query
        if bucket:
            query = query.filter_by(bucket=bucket)
        if key:
            query = query.filter_by(key=key)
        return query.count()


def test_allows_up_to_the_limit_then_refuses(allow):
    assert [allow("b", "k", 3, 60, now=100) for _ in range(4)] == [True, True, True, False]


def test_allows_again_after_the_window(allow):
    for _ in range(3):
        allow("b", "k", 3, 60, now=100)
    assert allow("b", "k", 3, 60, now=159) is False
    assert allow("b", "k", 3, 60, now=160) is True


def test_buckets_are_separate(allow):
    allow("one", "k", 1, 60, now=100)
    assert allow("one", "k", 1, 60, now=100) is False
    assert allow("two", "k", 1, 60, now=100) is True


def test_keys_are_separate(allow):
    allow("b", "alice", 1, 60, now=100)
    assert allow("b", "alice", 1, 60, now=100) is False
    assert allow("b", "bob", 1, 60, now=100) is True


def test_refused_hits_are_not_recorded(allow, app, models):
    for _ in range(5):
        allow("b", "k", 2, 60, now=100)
    assert hits(app, models) == 2


def test_old_rows_for_its_own_bucket_and_key_are_pruned(allow, app, models):
    allow("b", "k", 5, 60, now=100)
    allow("other", "k", 5, 60, now=100)
    allow("b", "other", 5, 60, now=100)
    allow("b", "k", 5, 60, now=200)  # the hit at 100 is outside the window now
    assert hits(app, models, "b", "k") == 1
    # Other buckets and keys are left for their own next call to prune
    assert hits(app, models, "other") == 1
    assert hits(app, models, "b", "other") == 1


def test_uses_the_clock_when_now_is_not_given(allow):
    assert allow("b", "k", 1, 60) is True
    assert allow("b", "k", 1, 60) is False
