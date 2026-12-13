"""Uncertain words: the Python side of the flag rule (SPEC-uncertain-words.md)."""
import json
import re
from pathlib import Path

import pytest
from flask import render_template_string

import flags

CASES = json.loads((Path(__file__).parent / "fixtures" / "flag_cases.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_find_count_and_render_follow_the_shared_cases(case):
    found = [{"text": f.text, "word": f.word, "kind": f.kind} for f in flags.find(case["text"])]
    assert found == case["flags"]
    assert flags.count(case["text"]) == len(case["flags"])
    assert str(flags.render(case["text"])) == case["rendered"]


def test_find_reports_where_each_flag_sits():
    text = "Dear [Martha?], the [illegible] farm"
    spans = [(f.start, f.end) for f in flags.find(text)]
    assert [text[a:b] for a, b in spans] == ["[Martha?]", "[illegible]"]


def test_markup_inside_and_outside_a_flag_is_escaped():
    out = str(flags.render("<script>a()</script> [<b>x</b>?] [illegible] <img src=x>"))
    assert "<script>" not in out and "<b>" not in out and "<img" not in out
    assert "&lt;script&gt;" in out and "&lt;b&gt;x&lt;/b&gt;" in out
    tags = re.findall(r"<[^>]+>", out)
    assert set(tags) <= {'<span class="flag">', "</span>"}


def test_quotes_and_ampersands_are_escaped_in_a_flag():
    out = str(flags.render('[a"b&c?]'))
    assert out == '<span class="flag">a&#34;b&amp;c</span>'


def test_flagged_filter_is_registered_and_safe(app):
    with app.test_request_context():
        out = render_template_string("{{ t | flagged }}", t="Dear [Martha?] <i>x</i>")
    assert out == 'Dear <span class="flag">Martha</span> &lt;i&gt;x&lt;/i&gt;'
