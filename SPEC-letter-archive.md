# Capability Map: Letter archive (sharing, notes, Kept Margins look)

Source: `NEW-PAGES-AND-FUNCTIONALITY.md`. Screens and copy: `JOURNEY.md`. Look and components: `DESIGN.md`.
Approved by the owner on 2026-12-11. Module ids are fixed; do not rename.

| Module id | Responsibility | Depends on | Spec |
|---|---|---|---|
| `csrf-and-limits` | App-wide CSRF tokens on every POST that uses the login session. A small rate-limit helper for public posts. | none | `SPEC-csrf-and-limits.md` |
| `design-system` | "Kept Margins" tokens, default font stacks (no font files), component CSS, the bare shell template, the inline-confirm script. Changes no existing page. | none | `SPEC-design-system.md` |
| `owner-ui-refresh` | Changes to existing pages: stacked index on phone, empty states, inline delete confirm, apology page, register link, footer removal, phone capture and message pages, autosave states. | `design-system`, `csrf-and-limits` | `SPEC-owner-ui-refresh.md` |
| `uncertain-words` | Flags are the `[word?]` markers the draft prompt already writes into the text, so nothing new is stored. Parser and `flagged` filter, the "Words to check" list in the owner's editor, Next uncertain word, Mark checked, clear rules. | `design-system` | `SPEC-uncertain-words.md` |
| `share-links` | A `ShareLink` table (one row per letter, token inside), `/share/<id>` owner controls, `/s/<token>` shared view, token-scoped image route, bad-link page (same 404 for unknown and turned-off), status line, "Shared" marker. | `design-system`, `csrf-and-limits`, `uncertain-words` (display only) | `SPEC-share-links.md` |
| `letter-notes` | Notes table, relative's note form with the name kept in the browser, owner posts and removes notes, 1,000-character limit, bad-link echo block, notes deleted with their letter. | `share-links`, `csrf-and-limits` | `SPEC-letter-notes.md` |

Build order: `csrf-and-limits` and `design-system` → `owner-ui-refresh` and `uncertain-words` → `share-links` → `letter-notes`.

Boundary decisions:
- `uncertain-words` is display-only for `share-links`. With no confidence data the shared view shows no flags.
- Deleting a letter removes its notes inside `letter-notes`. Turning a link off lives in `share-links`.
- The owner's editor shows flags as a "Words to check" list (the design's fallback), not inline. Part of `uncertain-words`.
- `uncertain-words` splits in two. Part A (parser, filter, script) can start once `design-system` is done. Part B (editing `details.html`) waits for `owner-ui-refresh`'s details rewrite, so that template is edited once.
- `design-system` leaves `layout.html` and Bootstrap alone. `owner-ui-refresh` swaps the owner layout and removes Bootstrap in one step.
