# Design Review: Phase 2 - Letter archive (Job, Journey, IA, Flows, Page specs)

## Rendered Evidence (Step 0)
- Screenshot: none. No rendered artifact; this is a spec document.
- Surface: `/Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/JOURNEY.md` (## Flows, ## Page specs, plus Journey, IA and Job for cross-checks). Templates in `templates/` were listed (apology, details, index, layout, login, phone_message, phone_upload, register, upload) and match the 8 existing screens in the IA.

## Assessment B - Deterministic Detector
- Command: not run. No `.html` or mock exists in the prompt.
- Exit: N/A (no rendered artifact).
- Findings: N/A - no rendered artifact.
- Opened only after Assessment A findings were frozen: YES (nothing to open).

## Triage
- Baseline (always-on): visual + usability. Visual has no pixels here, so it is limited to the spec's typography/colour rules (red reserved, 44px, 16px).
- Dispatched: journey (the file is a journey/IA/flows/page-spec document, the doctrine's own scope); usability (flows, forms, notes, confirms).
- Not applicable: data-viz (no charts); content-design (microcopy is working placeholder, final copy is Phase 6 per JOURNEY.md line 255); behavioral/deceptive-patterns (no conversion surface).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Major | journey / usability | Revoked-link, image request: line 461 says "the image and its link return the same bad-link page (screen 12)". An `<img>` cannot display an HTML page. On the page the relative is on, they see a broken image, alt text that only "names the page" (line 461), and a link. The next step ("ask the person who sent it") is only visible after a click. The edge case requires the relative to reach a next step and nothing to reveal letter existence; the mechanism as written cannot produce the stated result. | Nielsen #9 error recovery (1994): say what to do next; Journey edge case "Revoked link" (JOURNEY.md line 82) | Put the next step in the shared-view fallback itself: when an image fails, show the plain text "This link isn't working. Ask the person who sent it for a new link." (identical wording to screen 12) beside the alt text, and make the image link a plain navigation to screen 12. Revise line 461 to describe this mechanism. |
| Major | journey (contradiction) | Details save model conflicts. Journey Correct row (line 59): "edits details (autosave)". Page spec 2, Details fields (line 320): "Not autosaved. Unsaved changes are saved by Update details." The DW-2.2 autosave states (lines 317-319) sit under each page's transcription box, not the details. | Journey doctrine: JOURNEY.md carries the spec that tokens cannot encode; one state per control (Nielsen #5 error prevention: a typed value that is silently lost is the failure this spec guards against) | Pick one model. Line 59 should say "edits transcription (autosave); details saved by Update details". |
| Major | usability / build | Flags depend on data that is not stored. Line 308: "per-word confidence is not stored today." The dozens-of-flags state (line 316), Next uncertain word (line 304) and the relative's red underlines (line 326, 460) all need per-word flags. The inline-vs-list choice is left open (line 308). | Spec-to-build traceability; Hick 1952 (flagged-word navigation depends on the count being correct) | Add a Phase 3/5 build item for the flag data model, or state the fallback behaviour when no flag data exists (no count, no Next button, no underline). |
| Major | usability | Primary action far from the fields it saves. Details fields are at the top (block 3, line 303) and not autosaved; "Update details" is block 7, after every page (lines 300-307). For a many-page letter (Journey line 59), the owner must scroll past every page to save a sender or date. | Fitts 1954: primary target near the working area; Journey line 59 flags long letters | Pin Update details (sticky footer on phone, or repeat it beside the fields), or move it to the top beside the fields. |
| Minor | journey (contradiction) | Naming and destination of the details save. Primary action "Update details" (line 327) and block 7 (line 306), but Exit says "Submit (to index)" (line 327), IA says "Submit (reloads to index)" (line 111), and state "submit success returns to the index" (line 320). It is unclear whether Update details stays on the page or leaves. | Nielsen #4 consistency (1994) | Use one name ("Update details") and state the destination once. |
| Minor | usability (flow) | F2 step 7 "Name or note empty": loops back to step 6 with no END. Notation rule "Every branch ends" (line 169) is not met on this branch. | Journey notation rule (line 169) | Add an END (for example, "relative fixes the field and posts, or closes the tab"). |
| Minor | usability (flow) | F3 step 4 "Failed" is labelled END and also "owner can retry (back to 2)" (line 223). The label and the loop contradict. | Journey notation rule (line 169) | Mark it as a loop, not an END. |
| Minor | visual (spec) | Note text size contradicts itself. Line 477: "note text at least 14px". Line 500: "note text matches reading size" while reading size is 17-18px (lines 325, 466). | Medium-form match; 16px phone input rule (line 250) | Choose one size and state it once. |
| Minor | usability / IA | Relative "links" contradict. IA line 99 says "The only links are in-page". Shared view line 451 says image links open a new tab; line 468 says "no outbound links". | Journey doctrine: state the exit model once | Change line 99 and 468 to "in-page or same-site links only; image links open a new tab". |
| Minor | journey (contradiction) | Phone correction. Journey line 59: "Possible but not designed for". Page spec 2 (lines 325-327) gives a full phone editing layout with autosave. | Journey doctrine: Journey and page spec must agree | Change line 59 to match the page spec, or drop the phone editing layout. |
| Minor | journey (gap) | Journey edge case line 84: "index and details show an empty state" for a letter with no transcription. Index page spec (lines 283-290) has no such state. | DW-2.2 (state completeness) | Add an index row state for "no transcription yet". |
| Minor | usability (gap) | Relative PDF on laptop is unspecified. Phone is specified (line 466). Owner laptop embeds PDF (line 326). Shared view laptop (line 467) says "image beside transcription" only. | DW-2.2 (both device layouts) | State the laptop PDF behaviour for the shared view. |
| Minor | journey (method) | IA not validated. Journey doctrine: validate with card sorting and tree testing before visual design. Line 6 says the basis is "not from user research" (honest). The IA is self-asserted. | Rosenfeld/Morville; journey.md Rule "Sitemap is not IA" | Note as a known limit; re-validate after the first relative opens a link (line 6 already says this). |
| Minor | usability (method) | The DW-2.4 heuristic table (lines 231-239) is self-assessed. Line 229 says so. | usability SKILL Rule: heuristic evaluation is a complement, not user testing | No change; keep the caveat. |

## Requirement Fulfillment

### DW-2.1
PREMISE:  "JOURNEY.md `## Page specs` has a complete entry for all 12 screens and the layout wrapper."
EVIDENCE: Headings present: "### Layout wrapper (`layout.html`)" (line 257), "### 1. Index / library" (276), "### 2. Letter details" (296), "### 3. Upload" (329), "### 4. Login" (353), "### 5. Register" (370), "### 6. Apology" (386), "### 7. Phone upload" (403), "### 8. Phone message" (423), "### 9. Shared letter view" (441), "### 10. Notes section with name prompt" (470), "### 11. Owner share-link controls" (504), "### 12. Bad-link page" (527). Each has Purpose, Entry, Blocks, States and device bullets. Screen 10 is a section, but it still gets its own entry.
VERDICT:  PASS

### DW-2.2
PREMISE:  "every page spec names each applicable state (empty, error; plus loading or saving for upload, phone upload and the details autosave), with any omitted state marked N/A and justified, and both device layouts (phone and laptop)."
EVIDENCE: States tables are present for every entry (for example, Index "Empty (no letters)" line 285, "Error" line 289; Upload "Loading" line 339, "Error" line 341; Phone upload "Loading (sending)" line 414; Details "Autosave: saving" line 317, "Autosave: failed" line 319). N/A rows carry reasons: "Loading | N/A: server-rendered" (lines 290, 323, 464, 521, 539); "one request, instant for one user" (line 364); "Error | N/A: this page is the error state for screen 9" (line 538). Phone and laptop bullets exist for each screen (for example, line 292-293 Index; 325-326 Details; 349-350 Upload; 419-420 Phone upload; 500-501 Notes; 523-524 Share; 541 Bad link). Register uses "as screen 4" (line 383), which is a cross-reference, not a restated layout; acceptable. Caveat: the "details autosave" states (317-319) are attached to transcription boxes, and line 320 says details are "Not autosaved" (see the contradiction row above). The states exist; the control they belong to is ambiguous.
VERDICT:  PASS

### DW-2.3
PREMISE:  "flows for share-link creation, relative note-leaving and owner note-removal each reach an end state."
EVIDENCE: F1 share-link creation: "END: no link exists." (line 179); "END: link is live and sent." (184); "END: link still live" (187, 189); "END: link off." (188). F2 relative note: "END: relative cannot read; has one clear next step." (195); "END: read only." (198); "END: note not saved; relative has the one next step" (208); "END: note visible to everyone with the link." (209). F3 owner removal: "END: note unchanged." (219); "END: note gone for everyone with the link." (222); "END: note still present" (223, with a retry loop; see Minor row).
VERDICT:  PASS (with the Minor loop notes above)

### DW-2.4
PREMISE:  "the shared view and notes page specs pass a usability heuristic check (visibility of status, match with the real world, error prevention), and the note flow has no account or sign-up step."
EVIDENCE: Heuristic table (lines 231-239): #1 Visibility of status: status line "Transcribed by software; not yet checked" (448), "Page n of N" (line 233), role=status "Note added" (233). #2 Match: "letter and a note under a name" (234), "Checked by the owner" (234). #5 Error prevention: "Enter in the note box adds a line, never submits" (235; also 492), "Add note disables while sending" (235; also 492). No-account check: "F2 contains no account, password, email, or sign-up step. PASS." (line 241); F2 step 5 and 6 confirm only a name and note (lines 202-204).
VERDICT:  PASS (heuristic check is self-assessed, see Minor row)

## Edge cases (prompt-listed)

- **Empty notes: PASS.** "No notes yet." with a quiet invitation (line 485); Journey "quiet empty line" (line 76).
- **Revoked link: FAIL.** Notes path is handled: the identical inline message, next step, typed text kept (lines 82, 208, 495). Image path is not: see the Major Cross-Pillar row for line 461. The image cannot show the bad-link page, so the next step is not on the page the relative is on.
- **No JavaScript for the magnifier: PASS.** "phone taps open the image full-size" via a link (lines 325, 451, 466). "with no JavaScript the image is still a link to the full-size image" (lines 326, 467).
- **Letter with no flags: PASS.** Owner: "Orientation line omits the count and the Next button" (line 315). Relative: key and flag styling absent (line 459).
- **Letter with dozens of flags: PASS, with a dependency.** Owner: "same underline on every flagged word, no banner, no standalone list" (line 316). Relative: "no count, no summary, no banner for relatives" (line 460). Build dependency noted at line 308.

## Constraints also checked
- **Red only for uncertain words: PASS.** Line 251 ("No red on errors, Delete, Remove or Turn off"); the match highlight is "not red" (line 287); notes "No red" (line 477); error "no red" (line 494).
- **Shared view bare layout (no nav, footer, flash): PASS.** Line 133 and line 443 ("no nav, no footer, no flash alerts, no login prompt").
- **Notes after the last page: PASS.** Owner block 6 after the page blocks (lines 300-307); shared view block 7 after the pages (lines 445-452).
- **Touch 44px, phone inputs 16px: PASS by convention.** Line 250 covers every interactive element. Specific sizes: nav 44px (line 272), Add note 44px (line 500), Remove 44px (line 500), camera and Send 44px (line 419), share controls 44px (line 523), "Next uncertain word" 44px (line 316).

## Journey doctrine check (journey.md rules)
- One JTBD school: PASS. Moesta is named once (line 8).
- Named owner and research basis: PASS. Owner and basis stated (line 6).
- Every branch ends: partial. See the F2 and F3 Minor rows.
- Cite the principle: PASS. Nielsen, Hick, Fitts and Rosenfeld/Morville are cited throughout.
- Validate IA before visual design: not met (self-assessed). See the Minor row.

## Internal contradictions (summary)
1. Details autosave: Journey line 59 vs Page 2 line 320 (Major).
2. "Update details" vs "Submit" for details: lines 111, 320, 327, 303 (Minor).
3. Relative exit model: line 99 and line 468 vs line 451 (Minor).
4. Note text size: line 477 vs line 500 (Minor).
5. Phone correction: line 59 vs lines 325-327 (Minor).
6. Index no-transcription state: line 84 vs lines 283-290 (Minor).
7. Notes block "Owner variant" lists "Posting as <username>" (line 480) without a stated owner note-posting flow in F1-F3 (Minor; no flow for owner posting).

## Notes (non-blocking)
- No pixels: visual findings (contrast of the muted italic note text, line 477) are unverified. Phase 5 must measure them.
- The shared view heuristic evaluation (DW-2.4) is spec-level only, not user testing (lines 229, 240).
- The owner posting a note (Owner variant, line 480) has no flow in F1-F3. That is a gap, not a listed requirement.

## Issues (if FAIL)
1. Revoked link, image request: the specified mechanism (line 461, "the image and its link return the same bad-link page") cannot work in an `<img>`, so the relative sees a broken image and no next step on the page. Severity: Major (edge case, handled incorrectly). Pillar: journey / usability. Principle: Nielsen #9 (1994); Journey edge case line 82. Fix: show the plain next-step text beside the fallback alt and make the link a navigation to screen 12; rewrite line 461 to match.

**Verdict: FAIL - blocker: the revoked-link edge case for an image request (line 461) does not reach a next step on the page as specified. All four DW items PASS. The other Major findings (details autosave contradiction, flag data dependency, far primary action on details) are not blockers under the verdict rules but should be fixed before Phase 3.**

DESIGN-REVIEW FAIL. Report written to /Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/.design-foundations/build/2026-12-11-letter-archive-phase-2-review-2.md
