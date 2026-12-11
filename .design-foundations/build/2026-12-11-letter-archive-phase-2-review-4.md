# Design Review: Phase 2 - Journey and page specs (letter archive)

## Rendered Evidence (Step 0)
- Screenshot: none. This is a spec document (JOURNEY.md), not a rendered surface. Structure-level critique only; pixel-level checks do not apply.
- Surface: /Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/JOURNEY.md, sections `## Flows` (F1 to F4, heuristic check) and `## Page specs` (conventions, layout wrapper, screens 1 to 12, open-item table). Cross-checked against the 9 files in `templates/` (layout.html plus the 8 existing screen templates). The 8 existing screens match the screen inventory.
- No DESIGN.md exists yet, so no token checks were run.

## Assessment B — Deterministic Detector
- Command: not run. No .html or mock exists in the prompt (JOURNEY.md is a spec document).
- Exit: N/A (no rendered artifact). Not a skipped detector.
- Findings: N/A — no rendered artifact.
- Opened only after Assessment A findings were frozen: YES (N/A, so nothing to open).

## Triage
- Baseline (always-on): visual + usability.
- Dispatched: `journey` (the artifact is a journey, IA, flows and page-spec document; signal present). `usability` (multi-step flows, forms, notes and share controls; signal present). `design-dna` / `checklists` visual baseline was not applied as a visual critique, because nothing visual is rendered. Only the spec-level distinctiveness question is relevant, and it is out of scope for this spec-only artifact.
- Not applicable: `data-viz` (no charts). `content-design` (copy is placeholder and deferred to Phase 6 by the doc itself; not reviewed as copy). `behavioral` / `deceptive-patterns` (no persuasion surface; the share and note flows contain no conversion mechanics).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)

Severity: Critical (breaks the experience / fails a requirement) · Major (clearly hurts it) · Minor (polish or internal inconsistency). None of the findings below breaks a DW item or a listed edge case, so none of them drives the verdict. They are ranked by how much they would hurt a builder or a user.

| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Minor | journey (IA / layouts) | Laptop breakpoint is stated two ways. Conventions say "about 720px" (line 261) and "Phase 5 sets the exact value", but the bare shared layout says "from 768px up" (line 285) and screen 9 says "from 768px up" (line 484). | Internal consistency (journey.md Rules: sitemap and spec must not encode two values) | Pick one token and state it once in Conventions. Mark the others "see Conventions". |
| Minor | journey (IA) | Bare layout is described as "One column of content" (line 133), but screen 9 and line 285 add side-by-side pages from 768px up (the existing layout). | Internal consistency | Change line 133 to "one column on phone; side-by-side from the breakpoint on laptop" to match line 285. |
| Minor | usability (Nielsen #4 consistency) | Confirm labels drift. F1 says "inline 'Turn off / Keep' confirm" (line 188). Screen 11 says "Yes, turn off" and Keep (line 536). Screen 2 and screen 1 say "Delete" and Keep; F3 and screen 10 say "Yes, remove" and Keep. The pattern is the same (action plus Keep), but the action words differ. | Nielsen #4 consistency and standards (1994) | Use one rule for the action label: "Yes, <verb>" everywhere, or "<Verb>" everywhere. Update F1 to match screen 11. |
| Minor | usability (Hick / layout) | Update details is described as both "full width" and "beside the fields at the top" (line 340). The same screen also says the button "stays with the fields at the top" (line 321). The placement is ambiguous on phone. | Fitts 1954 (primary target size and position) | State placement once for phone: for example, "Update details full width, directly below the fields." |
| Minor | journey (flags build dependency) | The flags section is labelled both "Open decision for the owner" and "the default is inline flags" (line 322). The "Words to check" list is a fallback, but it is also a standalone list that the "Dozens of flags" state forbids (line 330). The conditional wording is correct, but a builder could read it as two features. | Hick 1952 (few options per decision) | Resolve the open decision in the spec, or state that the list is out of scope for Phase 2 and only applies if inline flags are impossible. |
| Minor | journey (F2 relative flow) | F2 step 7 says a too-long or empty note that is abandoned means "nothing lost to them (the text is still on screen until they close the tab)". The journey anxiety list says "losing what I typed". Closing the tab does lose the text. | Nielsen #5 error prevention (1994); Journey relative "Leave a note" anxiety | Reword to: "the text stays on screen until they leave the page; closing the tab loses it. Say so in the message." Or add a warning before close. |
| Minor | content / spec | Notes text at 15px is justified as meeting "the plan's 14px and 13px minimums" (line 494). Those minimums are not in this document, so the claim cannot be checked from JOURNEY.md. | Traceability (journey.md: cite the source) | Cite the plan section or state the minimum here. |
| Minor | usability (heuristic coverage) | The heuristic table (lines 243 to 251) covers Nielsen #1, #2, #3, #5, #6 and #9. It skips #4 (consistency, see the label finding above), #7 (flexibility), #8 (minimalist design) and #10 (help). The result line says "no unmet item", which is accurate only for the six rows listed. | Usability doctrine (Rules: heuristic evaluation is a complement; state what was checked) | Add one line saying which heuristics were not evaluated and why. Ideally add #4 and #10, because the bad-link page and confirm labels touch them. |
| Minor | journey (owner page) | The journey doc names an owner ("the app's owner") and a revisit trigger (after Phase 2 and after the first relative opens a link). It has no update cadence. The doc itself flags the journey-map theater risk (line 6). | journey.md Rules: journey maps are research, not decoration; name owner, cadence, basis | Add a cadence (for example, "review at each phase gate") or accept the event trigger explicitly. |
| Note | usability (phone) | Phone nav "brand plus at most 3 short items fit at 390px" (line 284) is asserted, not measured. | Visibility of system status; no evidence | Verify in Phase 5 at 390px. Not a spec defect. |
| Note | usability (laptop / owner) | The list of "Also-JS" controls is incomplete. Confirm pairs, Copy link and Next uncertain word need JavaScript. Line 264 states this only for the confirm pairs. Next uncertain word and Copy link are not stated. | Usability (no-JS path, documented) | Add Copy link and Next uncertain word to the JS list at line 264. |
| Note | IA (text) | Line 99 repeats "No outbound or site links." twice. | Editorial | Delete the duplicate. |
| Note | relative / shared device | Name memory is kept in the browser, so on a shared family device a later relative's note can post under the previous person's remembered name. "Not you?" is available, so this is covered by a control, but it is not called out. | Nielsen #3 user control (1994); Recognition over recall | Accept as stated or note it in the "Who sees it" line. Not a DW or edge defect. |
| Note | journey (edge) | Screen 9 image-failure text reads "This link may have been turned off" and is shown for any image failure on a valid link as well. This does not reveal whether a letter exists, but it may mislead a relative into thinking the link is dead when the network failed. | Nielsen #9 error recovery (1994) | Consider wording that covers both: "Page image unavailable. Try again, or ask the person who sent it for a new link." Not a DW defect. |

Notes on what the spec gets right (evidence, for the record):
- The consistent revoked-link rule is written in the same words in five places (screen 12 line 548; F2 step 7 line 210; screen 10 line 512; screen 9 line 477; heuristic paragraph line 252) and in the edge-case line 82.
- Confirm pairs all use one control with Keep focused (line 264; F3 line 219; screen 11 line 536).

## Requirement Fulfillment

### DW-2.1
PREMISE:  "JOURNEY.md `## Page specs` has a complete entry for all 12 screens and the layout wrapper."
EVIDENCE: The `## Page specs` section has `### Layout wrapper (`layout.html`)` (line 269) and `### 1. Index / library` (289) through `### 12. Bad-link page` (545). The 12 entries cover all 12 screens in the inventory (lines 110 to 126). Each has Purpose, Entry, Blocks, States, Phone, Laptop, Primary action and Exit. Cross-check: the 8 existing screens match the 8 files in `templates/` (apology, details, index, login, phone_message, phone_upload, register, upload), plus layout.html.
VERDICT:  PASS

### DW-2.2
PREMISE:  "every page spec names each applicable state (empty, error; plus loading or saving for upload, phone upload and the details autosave), with any omitted state marked N/A and justified, and both device layouts (phone and laptop)."
EVIDENCE: Each screen has a States table, and each has Phone and Laptop lines (screens 4 and 5 point to 4 by reference: "as screen 4").
- Empty and error present on screens 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12 (for example, screen 1 States "Empty (no letters)" line 297 and "Error" line 303).
- Upload loading: "Loading (upload and transcription running)" line 354. Phone upload sending: "Loading (sending)" line 429. Details autosave: "Autosave: saving" line 331, "Autosave: failed" line 333.
- Omitted states are marked N/A with a reason, for example: screen 1 "Loading | N/A: server-rendered; tag and date filtering is instant" (line 304); screen 4 "Loading | N/A: one request, instant for one user" (line 379); screen 8 "Empty | N/A: the page always carries a message" (line 450); screen 12 "Empty | N/A: the page has fixed content" (line 555).
- Phone and laptop lines: screen 2 lines 340 and 341; screen 3 lines 364 and 365; screen 9 lines 483 and 484; screen 12 line 559 ("identical at both widths"); screen 8 line 453 ("same single narrow column").
VERDICT:  PASS

### DW-2.3
PREMISE:  "flows for share-link creation, relative note-leaving and owner note-removal each reach an end state."
EVIDENCE: F1 (share-link creation) reaches END at line 181 (no link exists), line 186 (link live and sent), line 189 (link still live after Keep), line 190 (link off), line 191 (link still live after failed turn-off). F2 (relative note) reaches END at line 197 (cannot read; one next step), line 200 (read only), line 208 (no note saved), line 209 (no note saved), line 210 (note not saved, copyable text), line 211 (note visible). F3 (owner removes a note) reaches END at line 221 (note unchanged), line 224 (note gone), line 225 (note still present).
VERDICT:  PASS

### DW-2.4
PREMISE:  "the shared view and notes page specs pass a usability heuristic check (visibility of status, match with the real world, error prevention), and the note flow has no account or sign-up step."
EVIDENCE: `### Heuristic check: shared view (9) and notes (10)` (line 239) has rows for #1 visibility of system status (line 245), #2 match with the real world (line 246) and #5 error prevention (line 247), each with a stated "How the spec meets it" and a severity-if-missing value. No-account check: line 214 ("F2 contains no account, password, email, or sign-up step") and line 253 ("PASS"). Screen 10 line 496 confirms the name field is "only ever inside this form".
VERDICT:  PASS

## Edge cases

- **Empty notes: HANDLED.** Screen 10 States "Empty (no notes)": "No notes yet." with an invitation (line 502). Screen 9 Populated (line 472). F2 step 4 "the quiet empty line" (line 202). The owner variant states notes appear once shared (line 502).
- **Revoked link (one consistent rule across 9, 10, 12, F2 and the heuristic table): HANDLED.** The rule is stated the same way in all places: a turned-off or unknown token gets the bad-link page (screen 12, line 548: "One rule for every request ... page load, note post, image request ... same wording, same status code (404), no timing difference"). F2 step 2 (line 197) and step 7 (line 210) route to screen 12. Screen 10 line 512 routes a note post at revoked time to screen 12. Screen 9 line 477 says "a direct visit to a turned-off image address returns the bad-link page" and that a failed image in an open page shows the text fallback, which answers the "<img> cannot render an HTML page" point. The heuristic paragraph (line 252) repeats the rule. Next step is to ask the sender (line 82, line 548). Nothing reveals whether a letter exists: screen 12 has no title, no owner name and no link (line 549). The Note on the copyable echo above does not change this.
- **No JavaScript for the magnifier (phone taps open the image full-size): HANDLED.** Screen 2 laptop line 341 ("With no JavaScript, the image is still a link to the full-size image"). Screen 9 laptop line 484 (same). Phone: screen 9 line 483 and screen 2 line 340 say a tap opens the image full size in a new tab. The image is a link in both cases, so no script is needed. The phone text does not name "no JavaScript" explicitly; that is a Note, not a gap.
- **Letter with no flags: HANDLED.** Screen 2 "No flags" (line 329): the orientation line omits the count and the Next button. Screen 9 "No flags" (line 475). "No confidence data available" (lines 335 and 478).
- **Letter with dozens of flags: HANDLED.** Screen 2 "Dozens of flags" (line 330): same underline on every word, no banner, count plus a 44px Next button. Screen 9 "Dozens of flags" (line 476): no count, no summary, no banner for relatives. The "Words to check" fallback shows the first 10 with "Show all N" (line 322) and is out of the default path (see Minor finding above).

## Constraints named in the prompt

- **Red only for uncertain words.** HOLDS. Line 263: "Used only for uncertain words in the transcription. No red on errors, Delete, Remove or Turn off." Screen 1 line 300 ("not red"), screen 10 line 494 and line 511 ("no red"). Red appears only as the flag underline (line 322, line 74).
- **Shared view bare layout (no nav, footer or flash alerts).** HOLDS. Line 133 (bare layout row), line 285 (bare shared layout), line 458 (screen 9 purpose), line 511 ("No flash ... the bare layout has none"), line 549 (screen 12).
- **Notes come after the last page.** HOLDS. Screen 9 block 7 (line 467), screen 2 block 6 (line 320), F3 line 218 ("past the last page"), screen 10 line 490.
- **Touch targets at least 44px.** HOLDS by convention, line 262 ("every interactive element is at least 44px by 44px on touch devices"). Explicit 44px values also appear on screen 2 (line 330), screen 6 (line 415), screen 7 (line 434), screen 10 (line 517) and screen 11 (line 541).
- **Phone inputs at least 16px.** HOLDS by convention, line 262 ("Inputs and text areas use at least 16px text on phone"). Explicit on screen 4 (line 381), screen 10 (line 517).

**All requirements met:** YES

## Internal contradictions in JOURNEY.md, ranked (summary)

1. Minor: laptop breakpoint 720px (line 261) vs 768px (lines 285, 484).
2. Minor: bare layout "one column" (line 133) vs side-by-side at 768px+ (lines 285, 484).
3. Minor: confirm labels "Turn off / Keep" (line 188) vs "Yes, turn off" (line 536).
4. Minor: Update details "full width" and "beside the fields" (line 340).
5. Minor: flags "Open decision" and "the default is inline flags" (line 322); "Words to check" list vs "no standalone list" (line 330).
6. Minor: F2 step 7 "nothing lost" vs closing the tab loses text (line 208) vs journey anxiety (line 42).

No contradiction found in the revoked-link rule, the no-account claim, the red-only rule, or the bare-layout rule.

## Notes (non-blocking)

- Coverage gap: no pixel evidence exists (spec document only). The verdict relies on the spec text, quoted above. Nothing here can be verified visually until Phase 5 renders the pages.
- Usability heuristic table (line 243) evaluates only #1, #2, #3, #5, #6 and #9. Heuristics #4, #7, #8 and #10 are not evaluated. This is outside the DW-2.4 wording, which names only three heuristics, so it is a Note.
- Journey doctrine: journey-map owner and cadence are thin (an event trigger, not a cadence). Flagged as Minor above.
- Phone breakpoint, nav-fit at 390px, and the 14px/13px "plan minimums" are unverified in this document.
- Build dependency (per-word confidence not stored) is acknowledged in the doc (line 165) and handled by the "No confidence data available" state on screens 2 and 9. Not a defect.

## Issues (if FAIL)

None. No DW item and no listed edge case fails.

**Verdict: PASS**

DESIGN-REVIEW PASS. Report written to /Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/.design-foundations/build/2026-12-11-letter-archive-phase-2-review-4.md
