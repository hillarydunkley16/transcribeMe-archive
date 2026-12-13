"""Uncertain words: `[word?]` and `[illegible]` markers in a transcription (see SPEC-uncertain-words.md).

The drafting prompt asks Claude to write unsure words this way, so the markers are already in the saved text.
Nothing is stored apart from the text. static/flags.js applies the same rule; both read
tests/fixtures/flag_cases.json so they cannot drift apart.
"""
import re
from typing import NamedTuple

from markupsafe import Markup, escape

# A guess: brackets around one or more characters (no bracket or line break) ending in "?".
# Illegible: the exact text [illegible].
FLAG = re.compile(r"\[([^\[\]\n]+)\?\]|\[(illegible)\]")


class Flag(NamedTuple):
    start: int
    end: int
    text: str   # the marker as written, e.g. "[Martha?]"
    word: str   # what a reader sees: "Martha", or "[illegible]" (no word to show, so the brackets stay)
    kind: str   # "guess" or "illegible"


def find(text):
    """Every flag in the text, in order."""
    found = []
    for match in FLAG.finditer(text or ""):
        if match.group(1) is not None:
            found.append(Flag(match.start(), match.end(), match.group(0), match.group(1), "guess"))
        else:
            found.append(Flag(match.start(), match.end(), match.group(0), match.group(0), "illegible"))
    return found


def count(text):
    """How many flags are in this text."""
    return len(find(text))


def render(text):
    """The text as safe HTML: everything escaped, each flagged word wrapped in <span class="flag">.

    Escaping comes first and the span is the only markup ever added, so a transcription cannot inject HTML.
    """
    text = text or ""
    pieces, last = [], 0
    for flag in find(text):
        pieces.append(escape(text[last:flag.start]))
        pieces.append(Markup('<span class="flag">{}</span>').format(flag.word))
        last = flag.end
    pieces.append(escape(text[last:]))
    return Markup("").join(pieces)
