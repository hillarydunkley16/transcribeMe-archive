# Design Review: Phase 1 - Letter Archive (Job, Journey, IA)

## Rendered Evidence (Step 0)
- Screenshot: none. This is a journey document (JOURNEY.md), not a rendered surface. Pixel-level review does not apply.
- Surface: `/Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/JOURNEY.md` (162 lines; sections Job, Journey, IA). Cross-checked the screen list against `templates/`: apology, details, index, login, phone_message, phone_upload, register, upload (8 screens) plus `layout.html` (wrapper, not a screen). The 8 existing screens in the IA table match the templates one-to-one.

## Assessment B — Deterministic Detector
- Command: not run. No `.html` or mock exists for this review (journey document only).
- Exit: N/A (no rendered artifact)
- Findings: N/A — no rendered artifact
- Opened only after Assessment A findings were frozen: YES (no detector output to open)

## Triage
- Baseline (always-on): visual + usability. Visual baseline is not applicable to a text document; the distinctiveness criterion does not apply. Usability doctrine applied to the flows and states described.
- Dispatched: `journey` (the surface is a journey, JTBD, IA, and page-state document, so the journey signal is present). Usability applied to the states and error paths the document specifies.
- Not applicable: `data-viz` (no charts), `content-design` (no real product copy; microcopy is not written yet), `behavioral` and `deceptive-patterns` (no conversion or persuasion surface), visual `design-dna`/`checklists` (no visual design in Phase 1, no DESIGN.md).
- Deferred (if capped): none.

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Major | journey / usability | Relative's note-submit failure path is not specified. The Journey row "Leave a note" flags "losing what I typed" as an anxiety and "the form hides" as friction, and the Finish row covers only success. The shared layout is "Bare layout (new)... no flash alerts", so there is no stated place for a save error. | Nielsen #9 error recovery (1994); journey doctrine: states (error, empty, success) must be encoded per flow | Add a relative-side note error state to the Journey (what is kept, what is shown, how to retry) and name where it renders in the bare layout. |
| Major | journey | Bad-link next step is inconsistent between the Journey and the IA. Journey edge case says the revoked-link page "gives them somewhere to go that is not a login". IA screen 12 says only "Tells the relative to ask the person who sent it" and specifies no link target. | Internal consistency; Nielsen #4 consistency and standards | Pick one: either the bad-link page carries a non-login next step (e.g., a plain line with a contact route the owner provides), or the Journey wording is changed to match the text-only page. |
| Minor | journey | Job stories use the Moesta four forces inconsistently. Owner Capture, Correct, and Share carry push/pull/anxiety/habit. Owner Find has no forces. Relative Leave a note has only anxiety. The doc also does not separate functional, emotional, and social dimensions, which journey.md (Procedure B.2) asks for. | journey.md Procedure B (Moesta switch interview, four forces; separate functional/emotional/social) | Complete the four forces for Find and Leave a note; add a one-line functional/emotional/social split per job story. |
| Minor | journey | Journey-map theater flag is present but thin. "Basis and owner" names the owner as a role ("the app's owner") and the revisit trigger is event-based, not a cadence. | journey.md rule: map without named owner, cadence, and research basis is theater (Watermark 2023) | Name the owner by person and add a review cadence (e.g., after each phase and after N relative opens). The research-basis disclosure is already present and adequate. |
| Minor | journey | The emotion curve is implicit in the Feel column (+, =, -) and the loyalty-loop placement is stated only as a model sentence, not placed per phase. | journey.md Procedure H.2 (emotion curve, loyalty loop placement) | Add a one-line loop placement note to the owner table (capture/correct/share = loop; find = re-entry). |
| Minor | usability | Apology screen (6) has no outbound route. The Journey acknowledges this as a dead end, and IA reachability says "reachable by error only". Owner can reach it only through a failed login, register, or submit. | Nielsen #3 user control and freedom (1994) | Already listed in Open items (#1). Keep it in Phase 2. |
| Minor | journey | Many-page and phone-layout edge cases are stated as requirements, but their mechanisms are deferred to Phase 2 (Open items 3 and 4). | journey.md Rule: stay generative; deferral is acceptable when named | No change required for Phase 1. Confirm these items are carried into the Phase 2 page specs. |

## Requirement Fulfillment

### DW-1.1
PREMISE:  "JOURNEY.md `## Job` has a job story for the owner and for the relative."
EVIDENCE: `## Job` contains `### Owner (the person doing the work)` with four job stories ("**Capture.** When I have a letter in my hands...", "**Correct.** When the software has transcribed...", "**Share.** When a relative would enjoy a letter...", "**Find.** When I remember a name or a date..."). It also contains `### Relative (arrives from a link)` with "**Read.** When a family member sends me a link to a letter..." and "**Leave a note.** When I notice something the transcription got wrong...".
VERDICT:  PASS

### DW-1.2
PREMISE:  "JOURNEY.md `## Journey` covers both people from first touch through leaving or finishing, on both devices."
EVIDENCE: `### Owner journey` table runs rows "Arrive (first touch)", "Capture", "Wait and review", "Correct", "Share", "Return and find", "Leave", each with Phone and Laptop columns. `### Relative journey` runs "First touch", "Orient", "Read", "Notice", "Leave a note", "Finish", "Return (optional)", each with Phone and Laptop columns. Both start and end states are present (first touch, leave/finish).
VERDICT:  PASS

### DW-1.3
PREMISE:  "JOURNEY.md `## IA` lists every screen (8 existing: apology, details, index, login, phone message, phone upload, register, upload; plus 4 new: shared letter view, notes section with name prompt, owner share-link controls, bad-link page) with entry points; no screen is unreachable."
EVIDENCE: `#### Existing (8)` table lists rows 1 to 8 (Index, Details, Upload, Login, Register, Apology, Phone upload, Phone message), each with an "Entry points" column. The 8 names match `templates/` (apology, details, index, login, phone_message, phone_upload, register, upload). `#### New (4)` lists rows 9 to 12 (Shared letter view, Notes section with name prompt, Owner share-link controls, Bad-link page), each with entry points. `### Reachability check (DW-1.3)` states "No screen is unreachable." Apology's entry point is "Server error responses only; not linked", which is a listed entry point, though an error-only one (noted under Minor).
VERDICT:  PASS

## Edge case verification
- **Relative opens a revoked or mistyped link:** HANDLED. Journey "Edge cases" bullets "Mistyped link" and "Revoked link" specify the same bad-link page with identical wording, not revealing whether a letter exists. IA screen 12 matches. Open gap (Major above): the next-step wording differs between Journey and IA.
- **Relative opens on a phone:** HANDLED. Journey "Edge cases - Phone" bullet and the Phone column in the relative table cover one-hand use, tap-to-open images, and no hover. Mechanisms for the stacked layout are deferred (Open item 4).
- **Owner has letters with no transcription yet:** HANDLED. Journey owner "Wait and review" row ("Letters with no transcription yet show an empty state... must read as 'not yet', not as an error"), Edge case "Letter with no transcription yet (owner)", and Open item 6 for the shared-view wording.
- **Letters with many pages:** HANDLED AT REQUIREMENT LEVEL. Edge case "Letter with many pages" requires an orientation cue (which page, how many) and a quick route to the last page, on both devices. The specific UI is deferred (Open item 3). The requirement is stated, so this is not treated as unhandled. This is the weakest of the five.
- **Relative's journey starts from a link in a text or email, with no login and no prior context:** HANDLED. Relative journey intro: "Entry is always an inbound link in a text or email. No prior context, no login." First-touch opportunity: "First screen must explain itself in a line without instruction." IA screen 9 entry: "Inbound only: text or email link."

## Notes (non-blocking)
- Coverage gap: no pixel evidence exists by design (journey document). Visual findings do not apply in Phase 1.
- Judgment call on the many-page edge case: the requirement is stated with both devices, but the mechanism is deferred. Treated as handled at Phase 1 scope. If the owner wants mechanism-level handling before Phase 2, this becomes a PARTIAL.
- Judgment call on the bad-link next step: the page is specified and does not leak existence, and a text next step exists, so this is not a FAIL. The Journey and IA wording disagree and should be reconciled.
- The relative's note-submit failure state (Major above) is not a listed edge case, so it does not force a FAIL under the verdict rules. It should be fixed before Phase 2 page specs are written.
- The doc's own "Revisit after Phase 2 and after the first real relative opens a link" is a sensible trigger and is noted as acceptable.

## Issues (if FAIL)
None. No DW item is unsupported, and no listed edge case is unhandled.

**Verdict: PASS** (with Major and Minor findings recorded above as non-blocking Notes for Phase 2)
