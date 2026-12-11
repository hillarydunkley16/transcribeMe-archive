# Design Review: Phase 2 - Journey and page specs (letter archive)

## Rendered Evidence (Step 0)
- Screenshot: none. Spec document, no rendered surface.
- Surface: `/Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/JOURNEY.md`, sections `## Flows` (F1 to F4, heuristic check) and `## Page specs` (conventions, layout wrapper, screens 1 to 12, resolution table). Read `## Job`, `## Journey`, `## IA` for cross-checks only.
- Templates were listed in the dispatch for cross-checking. Screen inventory was checked against `templates/` (apology, details, index, layout, login, phone_message, phone_upload, register, upload). `shared`, `notes` and `share` templates do not exist yet, which is expected for new screens 9 to 12.
- Doctrine read: `journey/journey.md` and `usability/SKILL.md` (Nielsen heuristics, 0 to 4 severity, Hick, Fitts, cite-the-principle rule).

## Assessment B — Deterministic Detector
- Command: not run. No `.html` or mock exists in this review (spec document only).
- Exit: N/A (no rendered artifact). Assessment B is N/A and is not a skipped detector.
- Findings: N/A — no rendered artifact.
- Opened only after Assessment A findings were frozen: N/A (no detector output).

## Triage
- Baseline (always-on): visual + usability. For a spec document the visual baseline reduces to the distinctiveness and convention checks in the specs (red use, touch targets, text sizes). Usability was applied to the shared view and notes via the spec's own heuristic table and my independent walk of F2 and F3.
- Dispatched: journey doctrine (the surface is a journey, IA, flows and page specs, so the journey signal is present), usability (the surface is an operated flow: forms, notes, confirms).
- Not applicable: data-viz (no charts), content-design (copy is placeholder per the Conventions "Copy" rule; final copy is Phase 6), behavioral and deceptive-patterns (no conversion surface).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)

| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Critical | journey / edge case | Revoked-link note POST has two incompatible specified responses. Screen 10 (`Error: link turned off while open (or unknown)`, "identical for a revoked and an unknown link") and F2 step 7 (`Link turned off or unknown ... the message is identical`) say an inline message in the form. Screen 12 (`Entry: a mistyped, malformed or turned-off link. All cause the same page`) and screen 9 (`Bad or turned-off link | Screen 12`, IA "any shared-view response with a bad token") say the bad-link page. A note POST to a revoked token therefore gets a different response than a POST to an unknown token, which breaks the "nothing may reveal whether a letter exists" rule the spec states. | Nielsen #9 error recovery (1994); the spec's own no-leak invariant; cite-down consistency inside JOURNEY.md | Pick one rule for every bad-token POST. Either (a) every bad-token POST returns the same inline message in the form, and GET returns screen 12, or (b) every bad-token request returns screen 12 and the typed text is lost, with F2 step 7 and screen 10 rewritten to match. Option (a) keeps the typed text the spec promises. |
| Critical | page spec / DW-2.2 | Shared letter view (screen 9) does not name the zero-page empty state. Details (screen 2) does (`Empty: letter with no pages`). Screen 11 does not block creating a link on a zero-page letter, so the state is applicable. Screen 9 `Empty` covers only "letter with no transcription yet", where pages exist and images show. With zero pages, block 6 ("For each page") renders nothing and no text explains it. | Usability: visibility of system status (Nielsen #1, 1994); DW-2.2 applicable-state rule | Add an `Empty: letter with no pages` row to screen 9 (for example, "This letter has no pages yet." with the heading and notes still shown), or make screen 11 refuse to create a link for a zero-page letter and say so in screen 11's Not-shared state. |
| Major | page spec | Image route is not named. Screen 9 says `A direct visit to a turned-off image address returns the bad-link page`, but no path for the page image is given anywhere, so the "image requested after the link was turned off" path cannot be checked against a route. | Specification completeness (journey.md page-spec format, route per screen) | Name the image route (for example `/s/<token>/pages/<n>`) and say it returns screen 12 on a bad token, same status code as the page. |
| Major | page spec / IA | Shared view and notes page "Reload link" on the server-error state (screen 9 `Error: server error`) is a second in-app link. IA says the relative has "no outbound or site links" and that the image tap is "the one exception" (IA Navigation model; screen 9 "the only link on the page besides in-page anchors"). A Reload link conflicts with both statements. | Nielsen #4 consistency; relative bare layout rule | Either drop "Reload link" and say "Refresh this page" in plain text, or add it to the IA exception list and to block 6's "the only link" sentence. |
| Minor | journey vs page spec | Owner Journey, Return and find (laptop cell): "Index: ... Sees notes left by relatives, removes one via inline Remove / Keep." Screen 1 (Index) has no notes block, and notes live on details (screens 2 and 10). The Journey's own opportunity column says "Notes need a home on the owner's detail screen." | Consistency within JOURNEY.md | Change the Journey cell to "Opens the letter to see notes left by relatives" and leave Remove on details only. |
| Minor | page spec | Details block 4 ("Orientation line ... with Jump to notes") is always shown. Shared view block 4 shows "Jump to notes" only when the letter has 2 or more pages. Both appear on single-page letters, so the rules differ. | Consistency (Nielsen #4) | State the same rule in both, or say why the owner always needs it. |
| Minor | page spec | Flags: the owner default is inline underlines in a rich editor, but the spec also says the box "cannot style single words" and that the "Words to check" list is the fallback. The "Dozens of flags" row says "no standalone list" and cites the list only under the fallback. If the fallback ships, the dozens-of-flags owner view is a long list, which the Journey calls a "Long letter" problem. The choice is open for the owner. | Build dependency (noted in JOURNEY.md); Hick 1952 for the owner decision | Record the fallback's dozens-of-flags behavior (a scrollable list, or a count only) so the fallback is not left open. |
| Minor | page spec | Notes section (screen 10) has no `Loading` row. It is server-rendered like the other pages, so a N/A row with a reason would satisfy DW-2.2 for this screen. | DW-2.2 wording (state rows with N/A reasons) | Add `Loading | N/A: server-rendered; the Saving row covers the post.` |
| Minor | page spec | Bare layout has no entry in `## Page specs`. It is defined in IA (`Bare layout (new)`) and in screen 9's Purpose. DW-2.1 names only the "layout wrapper", which has an entry. | DW-2.1 | Add a short "Bare layout" block under the layout wrapper, with the no-nav, no-footer, no-flash rules and the single column. |
| Note | usability | Phone upload error (screen 7, `Error`): "the photos were not sent and must be taken again (the browser cannot keep them)". This is a loss the user cannot prevent after the failure. | Nielsen #5 error prevention; #9 error recovery (1994) | Out of scope for the listed items; consider a retry of the same photos before the phone page clears them. Recorded only. |
| Note | usability | Owner Remove, Delete and Turn off confirm pairs require JavaScript (Conventions: `These pairs need JavaScript`). The note flow itself works without JavaScript, which is correct. The owner tools do not degrade. | Progressive enhancement; Nielsen #5 | Record as a known limit. |

## Requirement Fulfillment

### DW-2.1
PREMISE:  "JOURNEY.md `## Page specs` has a complete entry for all 12 screens and the layout wrapper."
EVIDENCE: Entries present: `### Layout wrapper (\`layout.html\`)` (line 269); `### 1. Index / library (\`/\`)` (288); `### 2. Letter details` (309); `### 3. Upload` (343); `### 4. Login` (367); `### 5. Register` (384); `### 6. Apology` (400); `### 7. Phone upload` (417); `### 8. Phone message` (437); `### 9. Shared letter view` (455); `### 10. Notes section with name prompt` (485); `### 11. Owner share-link controls` (519); `### 12. Bad-link page` (542). Each has Purpose, Entry, Blocks, States and an exit. Bare layout has no separate entry (Minor row above).
VERDICT:  PASS

### DW-2.2
PREMISE:  "every page spec names each applicable state (empty, error; plus loading or saving for upload, phone upload and the details autosave), with any omitted state marked N/A and justified, and both device layouts (phone and laptop)."
EVIDENCE: Checked per screen. Pass for 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12 and the layout wrapper. Upload: `Loading (upload and transcription running)` (line 353). Phone upload: `Loading (sending)` (428). Details autosave: `Autosave: saving` (330) and `Autosave: failed` (332). Both device layouts are named on every spec (`- **Phone:**` and `- **Laptop:**` or "as screen 4"). Omitted states are justified (for example `Loading | N/A: server-rendered`). FAIL cause: screen 9 (shared letter view) does not name the zero-page empty state, which is applicable because screen 2 names it and screen 11 does not block it (Critical row above).
VERDICT:  FAIL

### DW-2.3
PREMISE:  "flows for share-link creation, relative note-leaving and owner note-removal each reach an end state."
EVIDENCE: F1 (line 173): every branch ends: `END: no link exists` (181), `END: link is live and sent` (186), `END: link still live` (189, 191), `END: link off` (190). F2 (193): every branch ends: `END: read only` (200), `END: no note saved ... ` (208), `END: note not saved; relative has the one next step` (210), `END: note visible to everyone with the link` (211). F3 (216): `END: note unchanged` (221), `END: note gone for everyone with the link` (224), `END: note still present` (225). Steps 2 and 3 use Back-to-step loops only where a decision can still end.
VERDICT:  PASS

### DW-2.4
PREMISE:  "the shared view and notes page specs pass a usability heuristic check (visibility of status, match with the real world, error prevention), and the note flow has no account or sign-up step."
EVIDENCE: Heuristic table (line 245 #1 Visibility of system status: `Status line under the heading ... Page n of N ... Note added ... role=status`; line 246 #2 Match with the real world: `Wording is a letter and a note under a name, not "submit", "comment thread"`; line 247 #5 Error prevention: `Add note disables while sending ... A typed note is never discarded on error`). No-account check line 253: `F2 contains no account, password, email, or sign-up step. PASS.` I checked F2 steps 5 to 7 independently and found no account, password or email field. Caveat: the heuristic table reports "Severity if missing", not evidence per row, so the pass rests on the stated mechanisms. Accepted as meeting the DW.
VERDICT:  PASS

## Edge cases

| Case | Handling in spec | Verdict |
|------|------------------|---------|
| empty notes | Screen 10 `Empty (no notes)`: "No notes yet." with quiet invitation (line 500); owner variant adds that notes appear once shared. | PASS |
| revoked link, note posted after turn-off | Screen 10 `Error: link turned off while open`: inline message, typed text kept, no retry, ends at F2 step 7 (lines 210, 510). Contradicts screen 12 and screen 9 "Bad or turned-off link | Screen 12" (lines 126, 478, 545): a POST to a revoked token gets a different response from a POST to an unknown token, so the spec's own "nothing may reveal whether a letter exists" rule does not hold on this path. | FAIL |
| revoked link, image requested after turn-off | Screen 9 `Error: an image fails to load`: alt text and a visible text line with the next step; wording identical for turned-off and unknown; direct image visit returns screen 12 (line 475). Image route not named (Major row). | PASS (with note) |
| no JavaScript for magnifier, phone taps open full image | Screen 9 Phone: "Tapping an image opens it full size in a new tab" (481); block 6 "the image is a link" (465) is plain markup. Screen 9 Laptop: "with no JavaScript the image is still a link" (482). | PASS |
| letter with no flags | Screen 2 `No flags` (328): omits count and Next button. Screen 9 `No flags` (473): key and flag styling absent. | PASS |
| letter with dozens of flags | Screen 2 `Dozens of flags` (329): underline on every word, no banner, Next uncertain word at 44px. Screen 9 `Dozens of flags` (474): same treatment, no count, no banner. Owner fallback list is a build decision (Minor row). | PASS (with note) |

Constraints:
- Red only for uncertain words: Conventions "Red" (263): `Used only for uncertain words ... No red on errors, Delete, Remove or Turn off.` Consistent across screens. PASS.
- Shared view bare layout (no nav, footer, flash): screen 9 Purpose (457) and IA `Bare layout` (133). PASS.
- Notes come after the last page: screen 9 block 7 (466); screen 2 block 6 (319); F4 step 1 (231). PASS.
- Touch targets 44px and phone inputs 16px: Conventions "Touch" (262), with per-screen restatements (nav 44px at 284; Add note 44px at 515; Share 44px at 538; Login inputs 16px at 380). PASS.

## Internal contradictions (ranked, JOURNEY.md)
1. Critical: revoked-link note POST response (screen 10 and F2 step 7 vs screen 12 and screen 9). This is the FAIL edge case above.
2. Major: "Reload link" on the server-error page vs the no-outbound-links rule (IA "Relative" and screen 9 block 6).
3. Minor: Journey owner "Return and find" puts notes on Index; screen 1 and the Journey's own opportunity cell put them on details.
4. Minor: Jump to notes shown always on details (block 4) and only at 2+ pages on the shared view (block 4).
5. Minor: Flags fallback ("Words to check") has no dozens-of-flags behavior recorded.

## Notes (non-blocking)
- Coverage gap: spec only. No pixel evidence exists, so contrast, spacing and touch sizes are unverified in render. Checks above are against the written specs.
- Accepted limits in the heuristic table (unverified names, the link-turned-off path) are stated honestly in JOURNEY.md; they are not defects.
- Journey and page specs say "Phase 5 sets exact values" for layout widths (about 720px and 768px). Two numbers appear (720 in Conventions, 768 in screen 9 laptop). Not a DW failure; record the mismatch for Phase 5.
- Phase 1 resolution table (lines 559 to 571) maps all seven open items to specs; I confirmed each mapped screen exists.

## Issues (if FAIL)
1. Revoked-link note POST has two incompatible responses (screen 10, F2 step 7 vs screen 12, screen 9 line 478). Critical. Edge case: revoked link. Principle: Nielsen #9 (1994) and the spec's own no-leak invariant. Fix: one rule for bad-token POST (inline message for all bad-token POSTs, screen 12 for GET), and rewrite screen 10 and F2 step 7 to say so.
2. Shared view (screen 9) does not name the zero-page empty state. Critical. DW-2.2. Principle: Nielsen #1 (1994) and the DW applicable-state rule. Fix: add `Empty: letter with no pages` to screen 9's States, or block share creation on zero-page letters in screen 11 and say so.

**Verdict: FAIL — blockers: (1) edge case "revoked link (note posted after turn-off)" has two incompatible specified responses that break the stated no-leak rule; (2) DW-2.2 is missing the applicable zero-page empty state on the shared letter view.**
