# New pages and functionality: letter archive

**Status: designed, not built.** Everything below is specified in `JOURNEY.md` (screens and copy) and `DESIGN.md` (look and components). No app code, templates or database changes exist yet. The design is on branch `feature/letter-archive`.

## 1. What is new, in one paragraph

An owner can create one link per letter and send it to family by text or email. Relatives open it on a phone or laptop with no account. They can read the letter, see which words the software was unsure of, and leave notes. Notes are visible to everyone with the link. The owner can remove notes and turn the link off. The whole app also gets a calm, old-book look.

## 2. New pages (4)

| # | Page | Route (proposed) | Who | What it does |
|---|---|---|---|---|
| 9 | Shared letter view | `/s/<token>` | Relative, phone and laptop | Read-only view of one letter: heading "{sender} to {recipient}, {date}", a line saying someone shared it, a status line, each page image beside its transcription, a one-line key for underlined words, and the notes section. No nav, no login prompt, not indexed by search engines. |
| 10 | Notes section with name prompt | Part of pages 9 and 2 | Relative, owner | List of notes (oldest first, name and date under each), and a form to add one. Name is typed once and remembered in that browser, with a "Not you?" reset. Says plainly: "Everyone with this link can see notes. Names aren't checked." |
| 11 | Owner share-link controls | `/share/<letter_id>` | Owner | Create the link, copy it, share it through the phone's share sheet, turn it off, create a new one. Shows what the link allows and how many notes exist. |
| 12 | Bad-link page | any bad `/s/<token>` | Relative | "This link isn't working. It may have been typed wrong, or it may have been turned off. Ask the person who sent it to you for a new link." Same wording and 404 for unknown and turned-off links, so it never reveals whether a letter exists. |

New layout: a bare shell (no nav, footer or flash alerts) for pages 9, 10 and 12.

## 3. New functionality

### Sharing
- One share link per letter, with a random token in the address.
- Create, copy, share, turn off, and create a new link (a new address; the old one stays off).
- Turning a link off keeps the notes.
- Read-only for relatives. They can add notes and change nothing else.
- Anyone who has the link can pass it on. The share page says so.
- The owner sees "Shared" or "Not shared" on the index and details pages.

### Notes
- Relatives add notes with a name and text. Limit 1,000 characters, with a counter from 900.
- Name is typed once, kept in the browser, and cleared with "Not you?".
- Names are not verified, and the page says so.
- The owner can post notes under their own username.
- The owner can remove a note (inline "Yes, remove" / Keep, no modal) but cannot edit one.
- A note posted to a turned-off or unknown link is not saved. The bad-link page shows the typed text in a copyable block so nothing is lost.

### Honest status and uncertain words
- Status line on the shared view: "Transcribed by software; not yet checked", "Checked by the owner", or "Not transcribed yet".
- Words the software was unsure of get a red wavy underline. Red is used for nothing else anywhere in the app.
- Relatives see the flags. They get a one-line key and no counts or banners.
- Owner's details page gets "N pages. M uncertain words.", a "Next uncertain word" button, and a "Mark checked" bar. A flag clears when the owner edits the word or marks it checked. Marking a letter reviewed does not clear flags.

### Changes to existing pages
- **Index:** "Shared" marker, stacked entries on phone instead of the 8-column table, helpful empty states ("Not transcribed yet", search finds nothing), inline delete confirm.
- **Details:** share link and "Shared" state, orientation line, "Jump to notes", notes section after the last page, a status line beside Update details, clearer autosave states ("Saving", "Saved", "Not saved" with the next step).
- **Delete:** a browser `confirm()` becomes an inline "Delete this letter, its pages and its notes? It can't be undone." with "Yes, delete" / Keep. A shared letter adds "Its link will stop working."
- **Apology page:** a plain text page with a "Go back" link replaces the external meme image.
- **Register:** link from the login page (today only the nav links there).
- **Layout wrapper:** the footer (it held only a validator badge) is removed, and the `text-center` wrapping goes.
- **Phone capture and phone message:** same tokens, plainer, no margin track or legend lines. File button made keyboard-focusable. Expired link tells the owner how to get a new code.

## 4. Visual and interaction system (new)

- **Look:** "Kept Margins". Ruled letter-book feel, flat warm cream ground, no cards or shadows, narrow margin track for small labels on wide screens, serif for letters and headings, quiet sans for interface.
- **Fonts:** Literata (serif) and Source Sans 3 (sans), planned as self-hosted files. Not wired in yet.
- **Colors:** paper `#f6f0e4`, ink `#2f2e2a`, muted blue accent `#4e6485`, flag red `#b3152b` for uncertain words only. 67 contrast pairs pass WCAG AA.
- **Breakpoints:** two columns from 48rem (768px); margin track from 72rem (1152px).
- **Confirms:** one pattern everywhere: a question naming the consequence, "Yes, <verb>" (secondary), and "Keep" (filled, focused). Never red.
- **Touch and keyboard:** hover styles only on devices that hover, 44px targets, 16px inputs, visible focus rings on every control, no fixed-position elements that fight the phone keyboard.
- **Components specified:** flagged word, note, status line, inline confirm, buttons, form fields, share-link controls, shared shell, capture variant.

## 5. What the app needs before this works

Not designed here, but required:

1. **Per-word confidence data.** The app stores none, so no flag can render yet. Without it the pages show "no flags" and nothing breaks.
2. **Share token and notes storage.** A token on each letter and a notes table (name, text, date, letter).
3. **Token-scoped image route.** Images are login-only today, so relatives could not see the scans.
4. **CSRF protection** (the app has none) and **spam or abuse limits** on public note posts.
5. **Deleting a letter must also delete its notes and turn off its link.** Otherwise the delete copy must change.
6. **Copy assumptions to match:** 1,000-character note limit, dates like "Dec 12, 2026", name stored in the browser (not the server), and the bad-link echo block escaped and shown as plain text.
7. **Fonts:** add the WOFF2 files to `static/fonts/` and re-check flag spacing on a real phone.
8. **Editor:** the owner's transcription box must show flags inline. If it cannot, use the fallback "Words to check" list (first 10, "Show all N").

## 6. Where the details live

- `JOURNEY.md`: job, journeys, screen inventory, four flows (create link, relative leaves a note, owner removes a note, owner posts a note), page specs with every state and final copy.
- `DESIGN.md`: locked identity, type, palette, token tiers, component specs.
- `.design-foundations/build/…phase-5-component-sheet.html`: component sheet with every state (open in a browser).
- `.design-foundations/build/…phase-5-surface-map.md`: which tokens each screen uses.
