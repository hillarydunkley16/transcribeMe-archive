# Spec: owner-ui-refresh

Module of `SPEC-letter-archive.md`. Depends on `design-system` and `csrf-and-limits`. `share-links` and `letter-notes` build on the pages it leaves behind, and `uncertain-words` Part B waits for its details page.

Screens, states and every word of copy: `JOURNEY.md` (layout wrapper and screens 1 to 8). Look and components: `DESIGN.md`. This spec lists what changes, in what order, and how we know it is done. It does not repeat the copy.

## Objective

Move every page the owner uses today onto the Kept Margins design, make it usable on a phone, and replace the rough edges listed in `NEW-PAGES-AND-FUNCTIONALITY.md` ("Changes to existing pages"). **No new feature and no new data.** Sharing, notes and flags arrive in later modules, and this module leaves room for them.

**Users:** the owner on a laptop and on a phone.

### What changes

| Page | Change |
|---|---|
| Layout wrapper | New owner layout on the design tokens: one-row nav that never collapses, plain flash line, no footer, no `text-center`. Bootstrap goes. |
| Index (1) | Stacked entries on phone, table from the pair breakpoint, real empty states ("no letters", "search finds nothing"), "Not transcribed yet" snippet, inline delete confirm. |
| Details (2) | Back link "All letters", orientation line "N pages.", "Page n of N" labels, image above transcription on phone, PDF as "Open page n (PDF)" link on phone, laptop advisory line, status line beside Update details, autosave states "Saving", "Saved", "Not saved" with the next step, no-pages state, "Not transcribed yet" placeholder. |
| Upload (3) | Labelled fields, "Uploading" state with the keep-open line, "Choose at least one file", errors that keep the entered fields, real tags instead of the demo Apple and Banana options. |
| Login, Register (4, 5) | Visible labels, autocomplete hints, Register link on the login page and Log in link on the register page. |
| Apology (6) | Plain text message with a "Go back" link. The meme image from an outside service is removed. |
| Phone capture and message (7, 8) | The `.capture` variant on the bare shell: plainer, no margin track or legend lines, keyboard-focusable file button, expired-link text that says how to get a new code. |
| Logout | Becomes a POST button (deferred from `csrf-and-limits`). |

### Decisions and assumptions (correct me now)

1. **Page by page, one swap at the end.** The new CSS and Bootstrap cannot load together (both define `.btn` and form classes). So the work adds a new owner layout, `templates/owner.html`, beside the old `layout.html`. Each page moves to `owner.html` as it is finished. The last task deletes `layout.html` and Bootstrap and renames `owner.html` to `layout.html`. The app works after every task.
2. **Delete copy grows with the features.** Today: "Delete this letter and its pages? It can't be undone." `share-links` appends "Its link will stop working." for a shared letter, and `letter-notes` changes the wording to "its pages and its notes". This is the spec's own fallback from `NEW-PAGES-AND-FUNCTIONALITY.md` item 5, so the copy never promises something that does not exist yet.
3. **Details leaves hooks, not features.** The orientation line shows only the page count for now. "Jump to notes" (`letter-notes`) and the uncertain-word count (`uncertain-words`) are added to it later. The "Shared" marker is `share-links`.
4. **Go back** goes to the previous page only if the referrer is on this same site, otherwise to the index. It never redirects to another host.
5. **The meme apology image is dropped** (`JOURNEY.md` marks it a call for the owner to confirm; see Open Questions).
6. **Logout is `POST /logout` with the CSRF token.** The GET route is removed, so a plain link or image on another site cannot log the owner out.
7. **Behavior that exists today keeps working unchanged**: search, tag filtering, autosave, Generate draft, phone pairing, delete. The existing test suite is the safety net.
8. **Built after deployment T11 and after `csrf-and-limits`**, so it edits the final upload templates and JS once.

## Tech Stack

Flask and Jinja (existing), the CSS and shell from `design-system`, vanilla JS, pytest, `node --test`. No new dependencies. Chrome DevTools for the visual and accessibility checks.

## Commands

```
Test all:   .venv/bin/python -m pytest tests/ -v
Test one:   .venv/bin/python -m pytest tests/test_owner_pages.py -v
JS tests:   node --test tests/js/
Run app:    .venv/bin/flask --app app run --debug
Check page: Chrome DevTools at 375px and 1280px; run the Lighthouse accessibility audit on each owner page
```

## Project Structure

```
templates/owner.html          → new owner layout (renamed to layout.html in the last task)
templates/_nav.html, _flash.html → small partials used by owner.html
templates/index.html, details.html, upload.html, login.html, register.html, apology.html → restyled, one task each
templates/phone_upload.html, phone_message.html → on the shell, `.capture` variant
static/owner.js               → confirm triggers, autosave status text, Go back; small and per-page
static/autosave.js, draft.js, pair.js, tags.js → keep behavior, update status wording and classes
static/index.css              → emptied into components.css and deleted in the last task
app.py                        → apology() without memegen, /logout as POST, referrer-safe go-back helper
tests/test_owner_pages.py     → new
```

## Code Style

Templates use components from `design-system` and nothing else: classes such as `.btn--primary`, `.field`, `.status`, `.confirm`. No inline styles and no Bootstrap class names left in a migrated page. One example of the go-back rule:

```python
def back_target():
    """Where Go back leads: the page we came from if it is on this site, otherwise the index."""
    referrer = request.referrer or ""
    parts = urlsplit(referrer)
    if parts.scheme in ("http", "https") and parts.netloc == request.host:
        return referrer
    return url_for("index")
```

## Testing Strategy

- **Per-page render tests** (`tests/test_owner_pages.py`): each migrated page returns 200 or its expected status, extends `owner.html`, has no Bootstrap class or link, labels every input (a visible `<label>` or `aria-label`), and shows its empty, error and success copy exactly as `JOURNEY.md` words it.
- **Behavior kept:** the existing upload, search, details, draft, pairing and delete tests pass unchanged. Add a test for each new state (no letters, search finds nothing, letter with no pages, upload with no file).
- **Delete and logout:** delete is a POST with a token and still removes the letter; `GET /logout` returns 405; `POST /logout` without a token returns 400 and with one logs out.
- **Go back:** same-host referrer is used; another host, a missing referrer and a malformed one all lead to the index (test each).
- **Apology:** no `<img>` and no request to another site; the message is escaped text.
- **Manual, per page, in Chrome DevTools at 375px and 1280px:** targets are 44px or more, focus rings show by keyboard, the page has no horizontal scroll, the keyboard does not hide the focused field, and the Lighthouse accessibility audit has no failing items. For details, also check a PDF letter and a 6-page letter.
- **Last task:** a grep test confirms Bootstrap and `layout.html` are gone and the footer validator form no longer exists.

## Boundaries

- **Always:** keep copy exactly as `JOURNEY.md` words it; run the full suite after each page; keep every route and form field name unchanged so existing behavior and tests hold; use only design-system tokens and components.
- **Ask first:** changing any route, form field or JSON shape; adding a dependency; changing copy in `JOURNEY.md`; removing Bootstrap before every page has moved.
- **Never:** use red for anything but `.flag`; add shadows, cards or emoji; use `position: fixed`; load anything from another site; remove a failing test to get green; touch the real `transcribe.db` or `uploads/`.

## Success Criteria

1. Every owner page and both phone pages use the new design and render at 375px and 1280px with no horizontal scroll.
2. Bootstrap, the old `layout.html`, `index.css`, the validator footer and the memegen image are gone.
3. The index shows stacked entries on phone and a table on laptop, and each empty state reads as in `JOURNEY.md`.
4. Delete uses the inline confirm, with no browser `confirm()` anywhere.
5. Details shows "Saving", "Saved" and "Not saved" with the next step, and a letter with no pages or no transcription reads as "not yet", not as an error.
6. Logout works only by POST with a token.
7. Go back never leaves this site (tested).
8. Lighthouse accessibility audit has no failing items on any owner page at mobile width.
9. The full existing test suite passes, plus the new tests.

## Open Questions

1. **Drop the meme apology image?** `JOURNEY.md` flags it as your call. I recommend yes: it needs an outside service, so it breaks offline and on a private deployment, and its text is not readable by a screen reader.
2. **One layout swap at the end, as described in decision 1?** The alternative is a single big-bang restyle, which I would not advise.
