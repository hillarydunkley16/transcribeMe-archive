# Design Review: Phase 2 - Journey, IA, Flows, Page specs

## Rendered Evidence (Step 0)
- Screenshot: none. No rendered surface; the artifact is a spec document.
- Surface: `/Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/JOURNEY.md`, sections `## Flows` (lines 167-242) and `## Page specs` (lines 244-541), plus `## IA` (lines 90-165) and `## Job`/`## Journey` for cross-checking edge cases.
- Cross-check templates (`templates/*.html`) were listed but not used for verdicts. The DW items and edge cases are about the spec's internal completeness, not about matching the current templates.

## Assessment B — Deterministic Detector
- Command: not run. No `.html` or mock is the artifact; `templates/*.html` are source templates, not rendered mocks.
- Exit: N/A (no rendered artifact), per the dispatch prompt.
- Findings: N/A — no rendered artifact.
- Opened only after Assessment A findings were frozen: N/A (no detector output to open).

## Triage
- Baseline (always-on): visual (distinctiveness check) + usability.
- Dispatched: usability (flows, forms, error states, touch targets); journey (Journey map, IA, flows, page specs, which the spec explicitly is).
- Not applicable: visual (no visual surface; typography, color and composition are not specified in this document beyond the red-reserved rule). Distinctiveness criterion: N/A, the artifact has no visual design to judge. Data-viz: no charts. Deceptive-patterns / behavioral: no persuasion surface.
- Deferred: content-design. The spec states copy is placeholder until Phase 6 (line 254). Quoted strings were only checked for error-recovery wording, not for voice.

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Major (blocks: edge case) | usability / journey | **Revoked link while the relative is on the page or posting a note has no next step.** Screen 10 row "Error: link turned off while open" (line 494) shows the same inline "Not saved" form as a save failure, which says only "try again" (line 493). Flow F2 step 7 (line 207) sends a turned-off link to a Retry loop (back to 6) with no route to screen 12. The Journey edge case (line 82) says a revoked link shows the bad-link page and the relative's next step is to ask the sender for a new link. The spec never says that on the note path. | Nielsen #9 error recovery (1994): bad link says what to do next (the spec's own rule, line 237). Nielsen #1 visibility of status (1994): a revoked link is invisible until the relative posts. Journey edge case, Revoked link (line 82). | On a POST to any token that is revoked or unknown, return one identical inline message above the kept text: "This link isn't working. It may have been typed wrong or turned off. Ask the person who sent it for a new link. Your note is still here, so copy it first." Wording must be the same for both cases to keep the privacy rule (line 494). Add the same branch to F2 step 7 and route to screen 12 on the next GET. |
| Major | usability / journey | **Dozens-of-flags state is contradicted by the flags paragraph.** Line 307 allows "a 'Words to check' list above the box" as the fallback edit surface. The Dozens state (line 315) says "no banner, no list". If the fallback is built, a letter with dozens of flags gets a list, and the listed edge case is not met. | Edge case: dozens of flags must read as normal (listed requirement). Hick 1952 / Miller-Cowan chunking (line 92): a list of dozens of items is a choice overload. | Choose one surface in the spec. Either require an inline editor that shows flags in place, or, if the fallback is used, cap it (for example, show the next 5 and a Next control) and state that the Dozens state still has no list. |
| Minor | journey / spec consistency | **Layout wrapper scope conflicts.** Layout table (line 132) says the wrapper covers "Screens 1 to 6". The wrapper spec (line 259) says "wraps screens 1 to 6, 11". Screen 11 (line 507) says "Back to letter" and "Exit: Back to letter; nav", which means it is wrapped. | Spec internal consistency (Nielsen #4 consistency, 1994, applied to the spec itself). | Change line 132 to "Screens 1 to 6, 11". |
| Minor | usability | **Enter key in the name field is unspecified.** Line 491 says Enter in the note box never submits. The name field is a single-line input, where Enter submits the form by default. The spec does not say what Enter does there. | Nielsen #5 error prevention (1994). | Specify that Enter in the name field moves focus to the note box. |
| Minor | usability | **"Remove" is both the row control and the confirm button** (line 216, and the owner remove confirm on line 495). Two controls with the same label in a row. | Nielsen #4 consistency and standards (1994). | Label the row control "Remove" and the confirm "Remove this note" or "Yes, remove" for the owner. Keep "Keep" as is. |
| Minor | usability | **"A refresh does not post it twice" (line 492) is asserted without a mechanism.** Refreshing after a POST re-submits unless the flow uses post-redirect-get or a token. | Nielsen #5 error prevention (1994). | Name the mechanism (post-redirect-get with the anchor, as the Success row implies), or drop the claim. |
| Minor | usability | **Mid-session revoke while reading is unspecified.** The image-error state (line 460) offers an "Open the page image" link. On a turned-off link, that link would point to a token-protected image that also fails. The spec says only that a turned-off link goes to screen 12 on open (line 462). | Nielsen #1 visibility of status (1994). | State what the image-error link does on a revoked token: show the bad-link page on next navigation, or hide the link. |
| Note | usability | The heuristic check (lines 230-237) says "no unmet item" (line 239). That claim is about the three DW-2.4 heuristics, which do pass. It does not cover the revoked-while-open path, which is the defect in row 1. The check is self-assessed and spec-level (its own caveat, line 228). | Usability rule: heuristic evaluation is a complement, not user testing (usability SKILL.md). | Add a row for "link turned off mid-session" under #1 and #9, and reword line 239 so it no longer reads as a full pass. |

Principles cited for pass items (for the record): Fitts 1954 (44px targets, line 249; Send near bottom, line 418; full-width Add note, line 499); Hick 1952 (few options, lines 92, 234); Rosenfeld/Morville four IA systems (line 92); journey rule "Journey maps are research" (theater check: owner and research basis named, lines 6-8, owner and cadence stated). Moesta switch interview, one school (line 8).

## Requirement Fulfillment

### DW-2.1
PREMISE:  JOURNEY.md `## Page specs` has a complete entry for all 12 screens and the layout wrapper.
EVIDENCE: Line 256 `### Layout wrapper (layout.html)`. Lines 275, 282 ... 541 give `### 1. Index` through `### 12. Bad-link page`, in order, each with Purpose, Entry, Blocks or Blocks/states, States table, device layouts (Phone and Laptop, or "same as screen 4" for screen 5), Primary action and Exit. Screen 10 (line 469) and the owner variant (line 479) are covered. The 8 existing and 4 new screens match the IA inventory (lines 106-126).
VERDICT:  PASS

### DW-2.2
PREMISE:  Every page spec names each applicable state (empty, error; plus loading or saving for upload, phone upload and the details autosave), with any omitted state marked N/A and justified, and both device layouts (phone and laptop).
EVIDENCE: Upload (line 335): Empty, Loading "Uploading", Success, Error, with Loading and Phone-panel states; Phone and Laptop at lines 348-349. Phone upload (line 409): Empty, Ready, Loading "Sending N photos", Success, Error; Phone and Laptop at 418-419. Details autosave (line 316): Saving, Saved, Failed. Empty states at 312-313. Each N/A carries a reason, for example Index Loading "N/A: server-rendered" (line 289), Apology Error "this screen is the error state" (line 396), Bad-link Error "this page is the error state for screen 9" (line 537). Device layouts present for every screen (phone and laptop lines per entry).
VERDICT:  PASS

### DW-2.3
PREMISE:  Flows for share-link creation, relative note-leaving and owner note-removal each reach an end state.
EVIDENCE: F1 share-link creation: "END: no link exists" (line 179); "END: link is live and sent" (line 184); "END: link off" (line 188); "END: link still live" (line 189). F2 relative note: "END: relative cannot read" (line 195); "END: read only" (line 198); "END: no note saved, nothing lost silently" (line 207); "END: note visible to everyone with the link" (line 208). F3 owner removal: "END: note unchanged" (line 218); "END: note gone for everyone with the link" (line 221); "END: note still present" (line 222). Every decision branch has a labelled END.
VERDICT:  PASS

### DW-2.4
PREMISE:  The shared view and notes page specs pass a usability heuristic check (visibility of status, match with the real world, error prevention), and the note flow has no account or sign-up step.
EVIDENCE: Heuristic table, lines 230-237: #1 visibility of status (line 232), #2 match with the real world (line 233), #5 error prevention (line 234). Spec rows support each: "Page n of N" (line 296 and 452), status line (line 447), "Note added" role=status (line 492), "Note says who sees it before the relative types" (line 477, "Names aren't checked"). No account step: F2 (lines 191-211) and line 211 "No step asks for an account, password, email, or verification." Name field only inside the note form (line 478).
Caveat: row #1 and the claim on line 239 overstate the pass for the revoked-while-open path (see Cross-Pillar row 1). The three named heuristics are met on the paths the table covers.
VERDICT:  PASS

**All requirements met:** YES (DW items), with the edge-case FAIL below.

## Edge cases and constraints (listed in the prompt; same verdict standing as DW)

| Item | Verdict | Evidence |
|------|---------|----------|
| empty notes | PASS | Notes Empty state, line 484: "No notes yet." with an invitation. Owner variant line 484. |
| **revoked link** | **FAIL** | Line 82 requires the bad-link page with a next step; line 494 and flow F2 step 7 (line 207) keep a revoked-while-posting relative in a Retry loop with no next step to ask for a new link. See Issues 1. |
| no JavaScript for the magnifier (phone taps open full-size) | PASS | Shared view phone: "Tapping an image opens it full size in a new tab ... (no magnifier, no hover)" (line 465). Laptop: "with no JavaScript the image is still a link to the full-size image" (line 466). Details the same (lines 324-325). |
| letter with no flags | PASS | Details "No flags" (line 314); Shared view "No flags" (line 458). |
| letter with dozens of flags | PASS with Major caveat | Details "Dozens of flags" (line 315) and Shared view (line 459) both state no banner, no list. Line 307 leaves a "Words to check" list fallback open. See Cross-Pillar row 2. |
| red reserved for uncertain words only | PASS | Conventions line 250: "Used only for uncertain words ... No red on errors, Delete, Remove or Turn off." Index snippet "not red" (line 286). Notes "no red" (line 476). |
| shared view bare layout (no nav, footer, flash alerts) | PASS | Line 442: "no nav, no footer, no flash alerts, no login prompt." Notes save: "No flash (the bare layout has none)" (line 493). Bad-link: bare layout (line 528). |
| notes come after last page | PASS | Shared view block 7 after page block 6 (lines 450-451). Notes entry "after the last page on 9 and on 2" (line 472). Details block 6 (line 305). |
| touch targets at least 44px | PASS | Conventions line 249. Applied: nav 44px (line 271), Next uncertain word 44px (line 315), Add note 44px or taller (line 499), Remove 44px (line 499), Go back 44px (line 399). |
| phone inputs at least 16px | PASS | Conventions line 249; Login line 365; Notes line 499 ("16px or more"). |

## Notes (non-blocking)
- The spec is a planning document; there is no rendered surface. Pixel-level contrast, spacing and hierarchy are unverified. This is a coverage gap, not a FAIL. Phase 3 (DESIGN.md) and the mocks will need their own review.
- Distinctiveness (ai-tells.md CHECKER) is N/A here: the artifact has no visual design yet.
- Copy is deliberately placeholder until Phase 6 (line 254). Error wording was checked only for whether it gives a next step.
- The journey rules pass: JTBD school named and single (line 8); journey map has a named owner and a research basis disclosure, and says it is not from user research (lines 6-8); IA validation by card sort and tree test is not done, which is acceptable at spec stage per the journey doctrine (Rosenfeld/Morville), but should be recorded as an open item.
- Independence: I read only JOURNEY.md, the two doctrine files and the templates directory listing. I did not read the discovery or review files in `.design-foundations/build/`.

## Issues (if FAIL)
1. **Revoked link has no next step on the note path (edge case, FAIL).** A relative whose link is turned off while the page is open, or while posting a note, sees only "Not saved ... try again" (line 493-494) and is routed to a Retry loop (F2 step 7, line 207). The Journey edge case (line 82) requires the bad-link page and the instruction to ask the sender for a new link. Severity: Major. Pillar: usability / journey. Principle: Nielsen #9 error recovery (1994), Journey edge case "Revoked link". Fix: make the POST response for a revoked or unknown token show one identical inline message: "This link isn't working. It may have been typed wrong or turned off. Ask the person who sent it for a new link. Your note is still here, so copy it first." Keep the text (no data loss), keep the wording identical for both cases (privacy, line 494), and update F2 step 7 to reach screen 12 on the next GET.

**Verdict: FAIL — blocker: listed edge case "revoked link" is not handled as the spec's own Journey edge case requires (line 82, Screen 10 line 494, flow F2 step 7 line 207). All DW-2.1 to DW-2.4 items PASS. Fix Issue 1 and re-run the review. Major non-blocking items: the dozens-of-flags list fallback (line 307 vs line 315) should be resolved before Phase 5.**
