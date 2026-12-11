# Discovery + Design: Phase 2 - Flows and page specs

## Artifacts Found / Current State
- JOURNEY.md has Job, Journey, IA (Phase 1, review PASS). No Flows or Page specs yet.
- DESIGN.md does not exist (Phase 3 creates it). This phase is Discover-stage and specifies structure only, so no tokens are applied or needed.
- Templates read (read-only): layout, index, details, upload, login, register, apology, phone_upload, phone_message. Also read autosave.js, magnify.js, pair.js for real states.
- Facts from the code that shape the specs:
  - Layout wrapper: Bootstrap nav with a toggler, flash alert, centered `main`, footer holding only a W3C validator badge.
  - Details: form hidden entirely when a letter has no pages (blank screen). Autosave covers transcription textareas only ("Saving..." / "Saved!" / "Failed to save" in the next sibling). Sender, recipient, date, status save only on "Update details". PDF pages use a 500px iframe. Magnifier is hover plus touchmove.
  - Index: delete uses browser `confirm()`; empty state is one plain sentence; table has 7 columns plus delete.
  - Upload: after upload, review form is inline; tags dropdown holds demo options (Apple, Banana). Phone panel states come from pair.js: waiting, done (redirects to details), expired ("Make a new code").
  - Apology shows the message only as a meme image from an external service (message is in alt text only).
  - Phone upload: Send disabled until a photo exists; no way to remove a bad photo; no sending state.
  - Phone message: expired message tells the owner to generate a new code on the computer.

## Gaps
1. No inline note-error state in the bare layout (Phase 1 Major 1). Resolved in screen 10.
2. Bad-link next step differs between Journey and IA (Phase 1 Major 2). Resolved: text-only, sender is the route. Journey edge-case line edited to match.
3. Flags cannot show inside a plain `<textarea>`. The owner's edit surface needs an inline-flag-capable editor or a "words to check" fallback. Specified as a build dependency in the details spec.
4. Apology depends on an external meme image and shows no readable message.
5. Details has no back link, no page orientation, no share entry, no notes.
6. Layout footer holds nothing the user needs.

## Gate Status
DESIGN.md: absent (expected; Phase 3). Not a blocker: this phase is Discover and specifies no tokens. JOURNEY.md present, Phase 1 reviewed PASS. Prerequisites met.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-2.1 | `## Page specs` has an entry for all 12 screens and the layout wrapper | COVERED | Count check of `###` entries under Page specs: 13 headings (1 wrapper + 12 screens), each with purpose, entry, blocks, states, both layouts, exit |
| DW-2.2 | Every spec names applicable states and both device layouts, N/A justified | COVERED | Each spec has a States table (empty, error, loading/saving where applicable, success) and Phone / Laptop lines; grep for "N/A" rows each carry a reason; upload, phone upload, details autosave carry loading or saving rows |
| DW-2.3 | Flows for share-link creation, note-leaving, note-removal each reach an end state | COVERED | `## Flows` has F1, F2, F3 with every branch ending in a marked END |
| DW-2.4 | Shared view and notes pass heuristic check; no account or sign-up step | COVERED | Heuristic table (Nielsen 1, 2, 5, plus 3, 6, 9) in Flows; F2 step list shows no account step |
**All items COVERED:** YES (4 DW-IDs in the dispatch, 4 in the table)

## Design Decisions
- Specs use one format: Purpose, Entry, Blocks (in order), States table, Phone, Laptop, Primary action, Exit. Source: journey.md section F (purpose, entry points, content blocks, states, CTA, exit).
- Phone is the base layout, laptop adds columns (responsive.md mobile-first). Breakpoint is content-driven: two columns only when each column can hold a readable page image and about 60 characters of text, roughly 720px; the exact value is set in Phase 5. Nothing is removed on phone, only reordered or stacked (responsive.md "adapt, don't hide").
- Phone is a surface of its own (one-handed touch, interruptible): primary actions in reach at the end of the content, no hover (surfaces.md red flag), targets 44px, inputs 16px or more.
- Many pages: "Page n of N" label on every page plus a "Jump to notes" in-page anchor. An anchor works with no JavaScript. (Fitts, Hick: one obvious route to the end.)
- Note failure: inline error inside the note form just above the submit button, role=alert, text and name kept. Not red, not a flash (Nielsen 9).
- Bad link: one page, same body and status for mistyped, revoked, malformed, and POSTs to any bad token. Next step is plain text telling them to ask the sender. No links.
- Name memory: stored in the browser, with a "Posting as X. Not you?" line. With no JavaScript the field simply shows every time.
- Confirmation pattern: one inline Remove / Keep (or Turn off / Keep, Delete / Keep) used for note removal, link turn-off and letter delete; focus lands on Keep. Replaces browser `confirm()`.
- Apology: real text message plus a back link; meme image dropped.
- Footer removed from the wrapper (validator badge only). Layout wrapper phone nav stays inline (brand plus 2 items fit), so no toggler or JavaScript is needed.
- Small additions kept inside the plan's scope: "Shared" marker on index and details; "Next uncertain word" button for owner on dozens of flags; "Start over" on phone upload so a bad photo can be dropped; native Share button next to Copy where the device supports it.
- No existing tool replaces this work (palette.mjs and prototype are for later phases).

## Recommendation
BUILD
