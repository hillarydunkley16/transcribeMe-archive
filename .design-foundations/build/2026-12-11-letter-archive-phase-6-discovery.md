# Discovery + Design: Phase 6 - Words

## Artifacts Found / Current State
- JOURNEY.md (574 lines, Phase 2) holds the 4 new specs (9 shared view, 10 notes, 11 share controls, 12 bad-link). Their strings are marked "working placeholders" (Conventions, line 267). Several are already near-final; none carry a final-copy mark.
- DESIGN.md is locked (Phase 3); it fixes sans for interface text, serif for letter text and notes, and the "Saved" status behavior (about 4 s at `--status-saved`, then `--status-quiet`, color step only).
- Phase 5 carry-overs still in JOURNEY.md: "Delete / Keep" (screen 1, Conventions, heading index), "Turn off / Keep" (F1), "Remove / Keep" (Phase 1 rows, F3 wording), and screen 2 "Saved ... Fades to quiet".

## Gaps
1. No final text for: shared-view intro and key, name helper, "Not you?" result, empty notes (relative and owner), note form errors, bad-link body and echo block, share controls (create, copied, copy failed, turn off, turned off, errors), page titles, server-error button.
2. Confirm wording is three different shapes. Align to one: question, "Yes, <verb>" (secondary button), "Keep".
3. Delete confirm (screen 1) says "letter and its pages" but the owner's notes and the share link also go with it. That is a hidden cost in the copy unless named. Build assumption: deleting a letter deletes its notes and stops its link. If the build keeps notes, the copy must change.
4. The "Saved" line says "Fades"; DESIGN.md says a color step, so the word stays.
5. Echo block on the bad-link page needs a "not saved" sentence, or a relative could think the note went through.

## Gate Status
DESIGN.md locked: yes (not edited). JOURNEY.md present: yes. Prerequisites met: yes. No red in any copy instruction.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-6.1 | Every state in the 4 new page specs has final copy | COVERED | State-by-state coverage table (below) built from the edited specs; scan of JOURNEY.md showing no placeholder marker and no unquoted "copy TBD" in specs 9 to 12 |
| DW-6.2 | Deceptive-patterns check: no confirmshaming, no hidden costs | COVERED | Doctrine table (below), one row per Brignull category (9) plus the two named in the DW |

**All items COVERED:** YES (2 of 2)

## Design Decisions
Voice (content-design, Podmajersky: voice stable, tone contextual): plain, calm, second person, short sentences, sentence case. No exclamation marks, no "oops", "sorry", "just", "hurry", no countdown or "only N left". Interface copy is sans; note text is serif italic (DESIGN.md), so copy never relies on formatting.

- Error formula (Yifrah: what happened, why or what is kept, how to fix): label "Not saved" (plain text, heavier rule, never red), then what happened, then what is kept, then the next step. Never blames the reader.
- Honesty (Nielsen #2 and #9): names are said to be unchecked in two places (the notes line, the name helper); visibility is said before typing, not after; the "remembered on this device" fact sits beside the field.
- Confirm pattern, one shape everywhere: question that names the consequence, "Yes, <verb>" (secondary button), "Keep". "Keep" is a neutral option label, not a self-deprecating decline (Brignull confirmshaming test).
- Bad-link page (Redish: front-load the next step): says the link "may have been typed wrong, or turned off" for every case, so one wording serves unknown and turned-off tokens. No letter title, owner, date, or "no longer shared". Tab title is generic ("Link not working"). Echo block says "It wasn't saved", so the relative is not misled.
- Share controls say the real cost of sharing before the button: anyone with the link can pass it on; notes are visible to everyone with it; turning off keeps notes.
- Tools: no tool replaces this phase (prose only). Cited principles: Yifrah (error formula), Redish (front-load, plain language), Podmajersky (voice vs tone), Nielsen #1, #2, #5, #9.

## Deceptive-patterns check (DW-6.2)
Doctrine: `references/deceptive-patterns` (9 categories, detection checklist). Findings only when the structure fits a named pattern.

| Category | Instance reviewed | Result | Note |
|---|---|---|---|
| 1 Urgency / false scarcity | Share, notes, bad-link copy | None | No timers, counts of views, "act now". Link has no expiry, and none is implied. |
| 2 Misdirection (incl. confirmshaming) | "Keep" vs "Yes, delete / remove / turn off" | None | "Keep" is neutral; no "No, I don't care about my letters". Both choices shown in the same row, same size; "Keep" is focused by default as a protective default, not to hide the other. No accent or red on either. |
| 3 Hidden information | Share, delete, note visibility, name memory | None after edits | Delete confirm now names notes and the link (was a gap); share statement says the link can be passed on; notes line says everyone sees them; name helper says the name is unchecked and remembered in this browser. |
| 4 Friction asymmetry | Create link (1 step) vs Turn off (1 confirm) | None | One confirm, no re-confirm, no "are you sure you're sure", no support contact. The confirm exists because turning off cannot be taken back for people mid-read; creating a new link is one tap. Turn off is on the same screen as Create and Copy. |
| 5 Social manipulation | Notes | None | No "N relatives have read this", no read receipts. |
| 6 Default exploitation | Name remembered; Share | None | Memory is stated at the field, reversible with "Not you?", and never pre-ticked. Letters are not shared by default; no link until Create link. |
| 7 Language manipulation | All copy | None | No double negatives; "Turn off" and "Yes, turn off" say what happens; "Notes are kept" is stated, not buried. |
| 8 Addiction traps | Notes list | None | No feed, no pull-to-refresh, no notifications. |
| 9 Pricing opacity | n/a | N/A | No money anywhere. |
| Confirmshaming (named in DW) | 3 confirms (delete letter, remove note, turn off link) | PASS | Verified by reading each decline label: "Keep". |
| Hidden costs (named in DW) | Same screens | PASS | Costs here are consequences (loss, visibility, forwardability); each is stated beside the control. |

Regulatory exposure: none (no commerce, no consent flow, no tracking; the shared page sets no cookie by design except the browser-side remembered name, which the helper text states).

## Recommendation
BUILD

---

## Evidence (filled after production)
See the sections appended below.

### Evidence: DW-6.1 state coverage (spec rows in JOURNEY.md after edit)
| Screen | States covered with final text | N/A states (reason stated in the row) |
|---|---|---|
| 9 Shared view | heading (and all-missing fallback), intro, status (3 values), page count, Jump to notes, key, page label, image alt, PDF link, populated, no pages, no transcription, no flags, dozens of flags, image failed (alt plus visible line), no confidence data, server error (title, line, "Reload this page"), bad link (to 12) | loading (server-rendered, no copy) |
| 10 Notes | heading, visibility line (relative and owner), attribution, name label and helper, JS-only "remember" sentence, "Posting as", "Not you?" plus "Name cleared.", empty (relative and owner), populated, "Skip to add a note", 3 validations plus counter, "Adding", "Note added", save-failed, post-on-bad-token (echo, in 12), owner remove confirm, removed, remove failed | none |
| 11 Share controls | back link, heading, statement, draft and no-transcription notices, note count, not shared, no pages, creating, "Link created.", shared (label, buttons, created date), copied, copy failed, turn-off confirm, turned off (plus helper), create error, turn-off error, owner note for pages removed | loading (buttons only, covered by "Creating") |
| 12 Bad link | tab title, heading, paragraph, note-post echo (heading, line, Name/Note block), 404 for all cases | empty, error, loading (fixed content) |
| Carried | screen 1 delete confirm and failure, F1 and F3 confirm wording, Phase 1 rows, Conventions, screen 2 "Saved" step | |

Scans on JOURNEY.md after edit (grep):
- Old confirm shapes ("Delete and Keep", "Turn off / Keep", "Remove / Keep"): 0 left; the only "/ Keep" strings are the new `"Yes, <verb>" / Keep`.
- "Fades": 0 left.
- Specs 9 to 12 (lines 456 to 560) searched for oops, sorry, hurry, exclamation marks, "only N", "last chance", "are you sure", "no thanks": 0 hits.
- "placeholder" left: only the textarea placeholder UI term (screen 2) and the "not only a placeholder" label rule (screen 4); the Conventions line no longer says "working placeholders".
- Red: no copy instruction names red for any state; Conventions keep "No red" for confirms and errors.

DW-6.1: PASS (all states have quoted final text or a stated N/A reason). DW-6.2: PASS (table above).

## Open items for the build / review
1. Build must make delete cascade to notes and the link, or the screen 1 copy changes.
2. "Remembered in this browser" assumes browser-side storage; if the app stores the name server-side the helper must change.
3. Date format "Dec 12, 2026" and the 1,000-character limit are copy-bound values; the build should use the same.
4. Screen 1's other states (empty, search) were not in scope and are unchanged.
