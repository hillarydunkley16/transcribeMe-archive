# Design Plan: Letter Archive

**Date:** 2026-12-11
**Track:** Standard
**Entry stage:** Discover (no DESIGN.md or JOURNEY.md exist)
**Research doc:** .design-foundations/research/2026-12-10-letter-archive.md (confirmed 2026-12-11)
**Status:** complete
**Started:** 2026-12-11
**Current Phase:** done
**Workspace:** worktree .claude/worktrees/letter-archive on feature/letter-archive

## Context

**Problem:** Give the letter archive a calm, muted, old-book identity in place of its default Bootstrap styling. Also design four new screens for sharing letters with family: the shared read-only view, the notes section with the name-entry prompt, the owner's share-link controls, and a bad-link page. The job is to let one person capture and correct transcriptions of a family's letters, and let relatives read them and leave notes.

**Success criteria:**
- Every text/background pair meets WCAG AA, including the red flag on the paper tone.
- Transcription is 17-18px on phone with comfortable line height.
- A relative opening the link for the first time understands it without instruction and can leave a note with no sign-up step.
- The flag still reads when a letter has many flags.
- The phone capture screen shares the same colors and type but is plainer.
- All 8 existing screens, the shared layout wrapper and the 4 new screens use one coherent token set.

## Constraints
- **Devices:** owner uses phone for capture and laptop for reading/editing. Relatives use phone or laptop via a link sent by text or email.
- **Layout:** the side-by-side image and transcription layout stays.
- **Red:** the one loud color, a slightly bright red, used only for uncertain words, always paired with a non-color cue. Delete and other actions stay muted and use a confirmation step.
- **Feel:** restrained old well-kept book, not a scrapbook. References: Seward and Transkribus (calm layout, muted colors).
- **Sharing:** one link per letter, read-only, notes visible to everyone with the link, no accounts, name typed once and remembered by the browser.
- **Data dependency:** the red flag needs per-word confidence, which the app does not store today. Design assumes it will be added.
- **Brand:** none exists. Phase 3 creates it.

### Taste signals (dealer pins, from research doc)
- Muted palette. The only exception is the red uncertain-word flag; no other saturated or bright accents.
- Calm layout with generous space and a clear hierarchy.

## Chosen Approach
Discover the journeys and screens first, lock one identity, then build tokens and components from it. The existing templates are restyled, not rearranged.

## Assumptions (confirmed by user 2026-12-11)
- Type: a book serif for letters and headings, a quiet sans for the interface, forms and capture.
- Background: a flat, slightly warm cream with no texture.
- Flag cue: a wavy red underline.
- The owner can post notes under their own name.
- Names and places get the same flag as other uncertain words.
- Capture screen shares tokens with the rest of the app but is plainer.

## Decision Log
- 2026-12-10: sharing is read-only with notes; red reserved for uncertain words; notes visible to all link holders; name typed once.
- 2026-12-11: link per letter; owner link-controls screen added; relatives see red flags; shared view has a plain status line; notes sit after the last page, not in a margin.
- 2026-12-11: data-viz stage dropped (no charts or data tables).

## DAG
1 -> 2 -> 3 -> {4 -> 5, 6}
Gates: JOURNEY.md page specs before any Design phase; DESIGN.md locked before Phases 4, 5, 6.

---

### Phase 1: Journey and IA
**Stage:** Discover
**Model:** sonnet
**Doctrine:** journey, usability
**Gate:** Standard

**Goal:** Describe the owner's and the relative's jobs and journeys and fix the screen inventory.

**Scope:**
- IN: JTBD job stories for owner (capture, correct, share, find) and relative (read, leave a note); journey maps for both; IA of all screens (8 existing + 4 new, plus the shared layout wrapper).
- OUT: layouts, visuals, copy.

**Constraints:** the relative's journey starts from a link in a text or email, with no login and no prior context.
**Edge cases:** relative opens a revoked or mistyped link; relative opens on a phone; owner has letters with no transcription yet; letters with many pages.

**Produces:** JOURNEY.md sections Job, Journey, IA.
**Depends on:** research doc | **Unlocks:** Phase 2

**Done when:**
- [ ] DW-1.1: JOURNEY.md `## Job` has a job story for the owner and for the relative.
- [ ] DW-1.2: JOURNEY.md `## Journey` covers both people from first touch through leaving or finishing, on both devices.
- [ ] DW-1.3: JOURNEY.md `## IA` lists every screen (8 existing + 4 new) with entry points; no screen is unreachable.

### Phase 2: Flows and page specs
**Stage:** Discover
**Model:** sonnet
**Doctrine:** journey, usability, surface, responsive (surface and responsive are used for layout structure only, not visual rules)
**Gate:** Standard

**Goal:** Specify each screen's purpose, content blocks, states and exits for phone and laptop.

**Scope:**
- IN: page specs for the 4 new screens (shared view, notes + name prompt, owner share-link controls, bad-link page) and the 8 existing screens (apology, details, index, login, phone message, phone upload, register, upload), plus the shared layout wrapper; flows for share, note and removal.
- OUT: styling and final copy.

**Constraints:** touch targets at least 44px; inputs at least 16px on phone; shared view uses a bare layout with no nav, footer or flash alerts; notes come after the last page.
**Edge cases:** empty notes; revoked link; no JavaScript for the magnifier (phone taps open the image); letter with no flags; letter with dozens of flags.

**Produces:** JOURNEY.md sections Flows and Page specs.
**Depends on:** Phase 1 | **Unlocks:** Phase 3

**Done when:**
- [ ] DW-2.1: JOURNEY.md `## Page specs` has a complete entry for all 12 screens and the layout wrapper.
- [ ] DW-2.2: every page spec names each applicable state (empty, error; plus loading or saving for upload, phone upload and the details autosave), with any omitted state marked N/A and justified, and both device layouts (phone and laptop).
- [ ] DW-2.3: flows for share-link creation, relative note-leaving and owner note-removal each reach an end state.
- [ ] DW-2.4: the shared view and notes page specs pass a usability heuristic check (visibility of status, match with the real world, error prevention), and the note flow has no account or sign-up step.

### Phase 3: Design DNA and lock
**Stage:** Design
**Model:** fable
**Doctrine:** design-dna, archetypes, foundations, ai-tells
**Gate:** Full

**Goal:** Fix the old-book identity and lock DESIGN.md.

**Scope:**
- IN: DNA statement, archetype, spacing scale, radius and rule style, the reserved-red rule (stated as a rule, no hex yet), the serif/sans role split (roles only, no font names yet), flat cream surface (described, no hex yet).
- OUT: palette values, font choices and type scale (Phase 4 appends them to the locked DESIGN.md without changing the DNA).

**Constraints:** carry the taste pins verbatim; no other saturated accents; avoid generic AI-look defaults.
**Edge cases:** DNA must still work on the plainer capture screen; scans of varying paper tone sit beside the text.

**Produces:** DESIGN.md locked (token block present with spacing, radius and rule tokens; user-confirmed).
**Depends on:** Phase 2 | **Unlocks:** Phases 4, 5, 6

**Done when:**
- [ ] DW-3.1: DESIGN.md locked (token block present + user-confirmed).
- [ ] DW-3.2: DESIGN.md states the red-only-for-uncertain-words rule.
- [ ] DW-3.3: DNA is checked against the ai-tells list with no hits.

### Phase 4: Type and color
**Stage:** Design
**Model:** sonnet
**Doctrine:** fonts, color
**Gate:** Standard

**Goal:** Define the type scale and the palette, including the red flag.

**Scope:**
- IN: serif and sans pairing; type scale with 17-18px reading size; muted palette with ink, paper, rule and note-graphite tokens; the red and its underline style.
- OUT: components.

**Constraints:** note text at least 14px, note attribution at least 13px.
**Edge cases:** red flag on cream at AA; flag legibility next to a scan; many flags in one paragraph.

**Produces:** type scale and color tokens appended to the locked DESIGN.md (DNA section unchanged), and a mock flagged-paragraph render.
**Depends on:** Phase 3 | **Unlocks:** Phase 5

**Done when:**
- [ ] DW-4.1: contrast ratios are recorded for every text/background token pair, and all pass WCAG AA (4.5:1 body, 3:1 large).
- [ ] DW-4.2: the red flag passes 4.5:1 on the paper tone, and the underline cue is distinguishable without color.
- [ ] DW-4.3: type scale tokens `--text-xs` to `--text-4xl` present.
- [ ] DW-4.4: the transcription body token resolves to 17-18px at phone width with line height at least 1.5; note text is at least 14px and note attribution at least 13px.
- [ ] DW-4.5: a mock paragraph with at least 10 flagged words stays legible, with the underline cue distinct and not colliding between lines.
- [ ] DW-4.6: the DESIGN.md DNA section is unchanged after Phase 4.

### Phase 5: Design system
**Stage:** Design
**Model:** sonnet
**Doctrine:** design-systems, interaction, responsive
**Gate:** Standard

**Goal:** Turn the look into token tiers and component specs.

**Scope:**
- IN: flagged word, note with attribution, status line, inline "Remove / Keep" confirm, buttons, form fields, share-link controls, shared-view layout shell; capture screen variant.
- OUT: copy.

**Constraints:** no red on buttons or removal; visible focus rings; inline confirmation, no modal.
**Edge cases:** hover-only affordances must work on touch; keyboard open on phone.

**Produces:** token tiers and component specs appended to the locked DESIGN.md (DNA section unchanged), and a token-to-surface map for the 12 page specs plus the layout wrapper.
**Depends on:** Phase 4 | **Unlocks:** mock

**Done when:**
- [ ] DW-5.1: all semantic aliases resolved (`--background`, `--surface`, `--text`, `--accent-solid`); `--accent-solid` resolves to a muted tone, never the flag red.
- [ ] DW-5.2: every listed component has each applicable state specified (form fields: default, focus, disabled, error; buttons: default, hover, focus, disabled; status line: one state per status value), with any state left out marked N/A and justified.
- [ ] DW-5.3: interactive elements pass AA non-text contrast (at least 3:1).
- [ ] DW-5.4: the DESIGN.md DNA section is unchanged after Phase 5.
- [ ] DW-5.5: the capture-screen variant uses only tokens from the shared set (no new color or type tokens) and has fewer surface treatments than the laptop detail screen: no decorative rules or secondary panels.
- [ ] DW-5.6: a token-to-surface map shows each of the 12 page specs and the layout wrapper using only semantic tokens from DESIGN.md, with no one-off colors, sizes or spacing values.
- [ ] DW-5.7: every text/background pair in the component specs, in each state (disabled is exempt per WCAG), passes AA (4.5:1 body, 3:1 large).

### Phase 6: Words
**Stage:** Design
**Model:** sonnet
**Doctrine:** content-design, deceptive-patterns
**Gate:** Standard

**Goal:** Write the microcopy for the new screens.

**Scope:**
- IN: shared-view intro line, status line, name helper text, empty notes line, bad-link page, share-link controls, note removal confirm.
- OUT: visual design.

**Constraints:** honest about unverified names and note visibility; no urgency or guilt wording.
**Edge cases:** bad link must not reveal whether a letter exists.

**Produces:** microcopy in the page specs.
**Depends on:** Phases 2, 3 | **Unlocks:** mock

**Done when:**
- [ ] DW-6.1: every state in the 4 new page specs has final copy.
- [ ] DW-6.2: a deceptive-patterns check finds no confirmshaming or hidden costs.

---

## Verification plan
- DW-1.1 to DW-1.3, DW-2.1 to DW-2.3: artifact presence in JOURNEY.md.
- DW-2.4: heuristic review of the shared view and notes page specs.
- DW-3.1 to DW-3.3: DESIGN.md lock and ai-tells check.
- DW-4.1, DW-4.2, DW-5.3, DW-5.7: contrast via `palette.mjs`.
- DW-4.3, DW-4.4: type-token inspection.
- DW-4.5: render of the mock paragraph with 10 or more flags.
- DW-4.6 and DW-5.4: diff of the DESIGN.md DNA section against the Phase 3 lock.
- DW-5.1, DW-5.2, DW-5.6: token coverage.
- DW-5.5: token coverage plus a comparison of the capture-variant and letter-detail entries in the token-to-surface map and component specs (surface treatments listed for each). The side-by-side mock renders are a later check under the mock line.
- DW-6.1, DW-6.2: copy review.
- Mock renders for the shared view, letter detail and capture screen; design-review-agent returns no Critical findings.
- Dirty cases: DESIGN.md missing -> wireframe mode flagged; red flag below AA -> token rejected; page specs absent -> Phase 3 does not start; many flags in one paragraph -> flag still readable.
- Verification level: Standard.

---

## Execution log

### Phase 1: Journey and IA (Gate: Standard)
- [x] BUILD: Discovery + design + production complete
- [x] REVIEW: PASS (no Critical; two Major notes carried to Phase 2: relative note-submit failure state unspecified in the bare layout; bad-link page needs a next step that isn't a login)
- [x] Committed
Commit: see git log
Summary: JOURNEY.md now has Job, Journey and IA sections covering 8 existing screens, 4 new screens and the layout wrapper; Phase 2 turns them into page specs and must resolve the note-failure state, the bad-link next step, and gaps found in the current app (no back link on details, apology dead end, login without register link, delete via browser confirm()).

### Phase 2: Flows and page specs (Gate: Standard)
- [x] BUILD: Discovery + design + production complete (3 fix rounds after review)
- [x] REVIEW: PASS on attempt 4 (attempts 1-3 FAILED on the revoked-link edge case and a zero-page state; the user approved a fourth round after the 3-attempt limit)
- [x] Committed
Commit: see git log
Summary: JOURNEY.md now has Flows F1-F4 and Page specs for all 12 screens plus the layout wrapper; one rule covers every request on a turned-off or unknown link. Carried to later phases as notes: set one laptop breakpoint (720px vs 768px appear), flag-clearing behavior is undecided, the owner editor needs inline flags or a "Words to check" fallback, flags depend on per-word confidence the app does not store, confirm-label wording ("Turn off / Keep" vs "Yes, turn off") needs one form, note text is 15px with 13px attribution.

### Phase 3: Design DNA and lock (Gate: Full)
- [x] BUILD: Discovery + design + production complete (dealer family editorial-minimalism, muted chroma; hand 5 "Kept Margins")
- [x] REVIEW: PASS (DW-3.1 to DW-3.3; Minor notes: scans in white and brown not yet shown on pixels; AI-tells table names fonts and hex as labels)
- [x] User confirmed the lock (2026-12-11)
- [x] Committed
Commit: see git log
Summary: DESIGN.md is locked with the "Kept Margins" DNA (14 spacing, radius and rule tokens, reserved-red rule with wavy-underline cue, serif/sans role split, flat cream ground); nothing above the END OF DNA marker changes in later phases. Carried: Phase 4 keeps the rule color legible against both white and brown scans, keeps red distinct from brick and rust, avoids Inter/Roboto/Open Sans/system-ui/Space Grotesk; Phase 5 settles 720px vs 768px, the margin-track width and how a flag clears.

### Phase 4: Type and color (Gate: Standard)
- [x] BUILD: Discovery + design + production complete (Literata serif, Source Sans 3 sans, cream paper, muted blue-black accent, crimson flag)
- [x] REVIEW: PASS on attempt 2 (attempt 1 FAILED on an incomplete contrast table, fixed; a crashed re-review was re-run, not counted)
- [x] Committed
Commit: see git log
Summary: DESIGN.md now has type scale, palette and flag style appended below the locked DNA (28 contrast pairs all AA; flag #b3152b at 6.05:1 on paper with a wavy underline; 17-18px reading size). Carried to Phase 5: verify Literata and Source Sans 3 on real renders (only the Georgia/Arial fallback was checked), settle 720px vs 768px, the margin-track width and how a flag clears, and keep --rule at 3.04:1 on paper-sunk in mind (thinnest margin).

### Phase 5: Design system (Gate: Standard)
- [x] BUILD: Discovery + design + production complete (token tiers, component specs, surface map, component sheet, contrast and lint scripts)
- [x] REVIEW: PASS on attempt 2 (attempt 1 FAILED: capture "Take a photo" control had no focusable input or focus ring, and components.css had one-off literals; both fixed)
- [x] Committed
Commit: see git log
Summary: DESIGN.md now has token tiers and component specs below the locked DNA (pair layout at 48rem, wide layout with 11rem margin track at 72rem, flags clear by editing or "Mark checked", one "Yes, <verb>" + Keep confirm pattern, no red outside flags); 67 contrast pairs pass; DNA byte-identical. Carried to Phase 6: JOURNEY screens 1 and 11 still say "Delete / Keep" and "Turn off / Keep" and must align to "Yes, <verb>" / Keep; check the scan frame plus split hairline at 1200px for a double rule; fonts still unverified on Literata/Source Sans 3.

### Phase 6: Words (Gate: Standard)
- [x] BUILD: Discovery + design + production complete (final copy for screens 9-12, confirm wording aligned on screens 1 and 11, deceptive-patterns table)
- [x] REVIEW: PASS (4 Major cross-file inconsistencies fixed by the orchestrator after review: placeholder wording in DESIGN.md, Keep as primary, copy-failed line)
- [x] Committed
Commit: see git log
Summary: JOURNEY.md specs 9-12 carry final copy for every state; confirms are "Yes, <verb>" plus filled Keep; the bad-link page is identical for unknown and turned-off links.

### Styled mock checkpoint (home and upload pages)
- [x] Mock rendered (styled), reviewed: PASS (no Critical or Major; 4 Minor)
- [x] User approved the direction (2026-12-11)
Minor items for the app build: widen the upload transcription column at 1200px (page row nested inside the margin track), replace the one max-width media query with min-width rules, render a flagged word on a real screen to check the red, use a typographic apostrophe.
