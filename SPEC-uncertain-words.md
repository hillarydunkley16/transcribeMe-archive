# Spec: uncertain-words

Module of `SPEC-letter-archive.md`. Depends on `design-system` (the `.flag`, `.flag-bar`, `.btn` and `.status` styles). `share-links` uses its output for display only.

Screens and copy: `JOURNEY.md` screen 2 (details, "Flags" and its states) and screen 9. Look: `DESIGN.md` ("The flag style", "Flagged word").

## Objective

Show the words the software was unsure of, to the owner so they can check them, and to relatives so they know which words to doubt.

**Key finding that shapes this module:** the drafting prompt already tells Claude to wrap unsure words as `[word?]`, for example `Dear [Martha?]`. Those markers are saved inside the transcription text today. So **no new column, table, route or prompt change is needed.** A flag is a `[word?]` marker in the text. This replaces the earlier idea of parsing and storing confidence data separately.

**Users:** the owner (finds and checks flags while correcting), relatives (see underlined words in the shared view).

### The flag rule (one definition used everywhere)

A flag is either of two forms.

- **Guess:** text matching `\[([^\[\]\n]+)\?\]`: an opening bracket, one or more characters with no bracket or line break, a question mark, a closing bracket. `[Martha?]` is a flag for "Martha". `[dear Martha?]` is one flag for two words.
- **Illegible:** the exact text `[illegible]`, which the drafting prompt writes for a word it cannot read (owner's choice: flag these too).

`[Martha` and `[Martha]` are not flags.

| Thing | Rule |
|---|---|
| **Cleared by** | A guess: removing the `[` and `?]` around the word (typing, or the Mark checked button, which removes them). An illegible flag: replacing `[illegible]` with the word, by typing. Nothing else clears a flag. Setting the letter to Reviewed does not. |
| **Count** | Number of flags in the page text. A letter's count is the sum over its pages. |
| **Relatives see** | A guess shows the word underlined (`.flag`) with the brackets and question mark hidden. An illegible flag shows the text "[illegible]" underlined, brackets kept, because there is no word to show. They never see counts or banners. |
| **Owner sees** | See "Owner editor" below. |
| **Unsafe text** | Everything is HTML-escaped first. Only the `<span class="flag">` wrapper is ever added. |

### Decisions and assumptions (correct me now)

1. **Owner editor: the "Words to check" list, not inline flags, for this build.** A plain `<textarea>` cannot style single words. `JOURNEY.md` allows the list as the fallback. The inline alternatives (a contenteditable editor, or a transparent textarea laid over a mirror) are fragile on phones, because wrapped text drifts out of alignment and autosave gets harder. The list can be replaced later without changing the data, because the data is just the text.
2. **The list:** first 10 flags, then "Show all N". Tapping a word focuses the textarea and selects that marker, which also scrolls to it. It shows the word, a **Mark checked** button and a **Next uncertain word** button (44px targets). An illegible flag has no **Mark checked**, because removing its brackets would leave the word "illegible" in the letter. The owner clears it by typing the real word. A word that really is unreadable therefore stays flagged. That is the cost of flagging `[illegible]`, and the count tells the owner how many remain.
3. **Mark checked runs in the browser.** It removes the `[` and `?]` in the textarea and fires the usual `input` event, so the existing autosave saves it. No new route, no new CSRF surface. The status line says "Word checked. N uncertain words left."
4. **Orientation line.** The server renders "N pages. M uncertain words." from the saved text. The script keeps M current as the owner types. With no flags the count and the Next button are absent (screen 2 "No flags").
5. **Next uncertain word** moves to the next flag across all pages of the letter, wrapping at the end, and focuses that page's textarea.
6. **Search is unchanged.** The markers stay in the text, so the search snippet may show `[Martha?]`. Words still match. Stripping markers from snippets is out of scope.
7. **The draft prompt is not changed.** The marker format is now a contract between `drafting.py` and this module. Changing one means changing the other.
8. **Letters typed by hand** can use `[word?]` too. That is fine and intended.
9. **JavaScript and Python share one set of test cases** (`tests/fixtures/flag_cases.json`), so the two parsers cannot drift apart.

## Order of work

Part A (the parser, the filter and the script, with tests) does not touch any template and can be built as soon as `design-system` is done. Part B (placing the orientation line, the list and the script in `details.html`) edits the same template that `owner-ui-refresh` rewrites. **Do Part B after `owner-ui-refresh`'s details task**, so the template is edited once.

## Tech Stack

Python 3 and Flask (existing), Jinja filter, vanilla JavaScript, pytest, `node --test` for the script. No new dependencies.

## Commands

```
Test all:  .venv/bin/python -m pytest tests/ -v
Test one:  .venv/bin/python -m pytest tests/test_flags.py -v
JS tests:  node --test tests/js/
Run app:   .venv/bin/flask --app app run --debug
```

## Project Structure

```
flags.py                      → find(text), count(text), render(text) -> Markup; registered as the `flagged` Jinja filter
static/flags.js               → the same rule in JS: find, count, mark checked, next, the Words to check list
templates/details.html        → Part B only: orientation line, list mount point, script tag
tests/fixtures/flag_cases.json→ shared cases: text → expected flags and rendered output
tests/test_flags.py           → Python tests
tests/js/flags.test.mjs       → JS tests
```

No change to `models.py`, `drafting.py`, `search.py` or `app.py` beyond registering the filter.

## Code Style

Small pure functions with a docstring that says why, as in `search.py` and `drafting.py`.

```python
"""Uncertain words: `[word?]` and `[illegible]` markers in a transcription (see SPEC-uncertain-words.md).

The drafting prompt asks Claude to write unsure words this way, so the markers are already in the saved text.
"""
import re
from markupsafe import Markup, escape

FLAG = re.compile(r"\[([^\[\]\n]+)\?\]|\[(illegible)\]")


def count(text):
    """How many flags are in this text."""
    return len(FLAG.findall(text or ""))


def render(text):
    """The text as safe HTML, with each flagged word in <span class="flag"> and no brackets."""
    pieces, last = [], 0
    for match in FLAG.finditer(text or ""):
        pieces.append(escape(text[last:match.start()]))
        word = match.group(1) or match.group(0)  # a guess shows the bare word; [illegible] keeps its brackets
        pieces.append(Markup('<span class="flag">{}</span>').format(word))
        last = match.end()
    pieces.append(escape((text or "")[last:]))
    return Markup("").join(pieces)
```

The transcription is shown with `white-space: pre-wrap`, so line breaks need no `<br>`. `|safe` is never used on transcription text except through `render`.

## Testing Strategy

- **Shared cases** in `flag_cases.json` run in both Python and JS: no flags; one flag; several on a line; two adjacent flags (two spans, space outside both); multi-word flag; `[illegible]` (a flag, brackets kept in the output, no Mark checked); unclosed `[Martha?`; `[Martha]`; nested brackets; marker across a line break (not a flag); empty and `None` text; a `~~crossed~~` word beside a flag.
- **Safety tests:** `<script>` inside a flag and outside one comes out escaped; the output contains no tag except `<span class="flag">`.
- **Filter test:** a template using `{{ text | flagged }}` renders the spans.
- **JS tests:** mark checked removes the markers and keeps the word and all other text; Next wraps from the last flag to the first and works across pages; the count updates after an edit; "Show all N" appears only above 10.
- **Route test (Part B):** the details page for a letter with two flags shows "2 uncertain words" and the Next button; with none, neither appears.
- **Manual, once, in Chrome DevTools at 375px and 1280px (Part B):** select a flag from the list and the textarea scrolls to and selects it; Mark checked autosaves ("Saved") and the count drops; reload and the word stays checked.

## Boundaries

- **Always:** escape before wrapping; keep Python and JS rules identical through the shared cases; hide the marker syntax from relatives.
- **Ask first:** changing the marker format or the drafting prompt; adding any dependency; switching the owner editor to inline flags.
- **Never:** store a second copy of flags in the database; use `|safe` on transcription text; show counts or banners to relatives; use red for anything except `.flag`; clear flags when a letter is marked Reviewed.

## Success Criteria

1. `flags.find`, `count` and `render` pass every shared case in Python, and the JS versions pass the same cases.
2. Rendered output is escaped and contains only `<span class="flag">` as added markup (tested).
3. The shared view's author (`share-links`) can call `{{ page.transcription | flagged }}` and get underlined words with no brackets.
4. Part B: the owner's details page shows "N pages. M uncertain words.", a Words to check list (10, then "Show all N") and a working Next uncertain word button, and shows none of them when there are no flags.
5. Mark checked removes only that marker and autosaves. It is not offered on `[illegible]`.
6. Reviewed does not change the flag count (tested).
7. No change to the database schema, `drafting.py`, `search.py` or any route.

## Open Questions

Decided by the owner: the Words to check list for this build, and `[illegible]` is flagged.

1. **Part B timing:** wait for `owner-ui-refresh`'s details rewrite (my recommendation), or add a minimal hook to today's `details.html` now?
