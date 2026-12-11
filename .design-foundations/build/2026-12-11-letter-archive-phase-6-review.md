# Design Review: Phase 6 - Letter archive copy (screens 9 to 12)

## Rendered Evidence (Step 0)
- Screenshot: none. No rendered .html or mock exists for this phase; this is a copy and spec review.
- Surface reviewed: JOURNEY.md "Page specs" screens 9 (shared letter view), 10 (notes section), 11 (owner share-link controls), 12 (bad-link page), plus the confirm wording on screens 1 (delete) and 2 (note removal, via screen 10). DESIGN.md "The reserved red", "Confirms" and "Form fields" sections were read for the red rule and for conflicts with the copy.
- Coverage gap: pixel-level verification not possible (no render). Findings are structure- and copy-level only.

## Assessment B — Deterministic Detector
- Command: not invoked. No `.html`/mock exists for this phase.
- Exit: 3 N/A (no rendered artifact)
- Findings: N/A — no rendered artifact
- Opened only after Assessment A findings were frozen: YES (nothing to open)

## Triage
- Baseline (always-on): visual + usability. Visual baseline was applied only to the red rule and the DESIGN.md conflicts, because the surface is copy and states, not pixels. Usability was applied to the confirm and error states.
- Dispatched: `content-design` (the surface is almost entirely microcopy: error, empty, confirm and button copy); `deceptive-patterns` (the surface has confirms, a share link and a notes form, and DW-6.2 asks for the check).
- Not applicable: `data-viz` (no charts); `journey` (the flow itself was not in scope; only its screen copy); `behavioral` (no persuasion mechanics on the new screens); `design-systems` and `ai-native` (no token or agent surface under review).
- Deferred (if capped): none.
- Doctrine read: `references/content-design/content-design.md`, `references/deceptive-patterns/deceptive-patterns.md` (from the design-for-ai 4.2.0 plugin cache, resolved via pillar-taxonomy §5).

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Major | content / spec consistency | DESIGN.md line 460 says the confirm wording "is placeholder", but JOURNEY.md Conventions line 267 says every quoted string in the confirms is final text. A builder following DESIGN.md would ship placeholder copy. | DW-6.1 "no placeholders"; single source of truth per DESIGN/JOURNEY split | Strike "Wording is placeholder" from DESIGN.md "Confirms" and point to the JOURNEY copy as the source. |
| Major | content / spec consistency | DESIGN.md line 479 gives the copy-failed line as "Copy it by hand" (placeholder). JOURNEY screen 11 has final text: "Couldn't copy automatically. The link is selected, so you can copy it by hand." | DW-6.1; Nielsen #4 (consistency) | Replace the DESIGN.md line with the JOURNEY string, or state that DESIGN.md defers to JOURNEY for copy. |
| Major | visual / spec consistency | Confirm button hierarchy disagrees. DESIGN.md line 460: "Yes, <verb>" secondary, "Keep" primary. JOURNEY Conventions line 264 and screen 10 row "Owner: remove confirm": both secondary. Not a dark pattern (the safe action is the one emphasized), but the build has no single answer. | Nielsen #4 (consistency and standards) | Pick one. Keeping Keep primary is the safer default; then fix JOURNEY line 264 and screen 10. |
| Major | visual / token coverage | DESIGN.md line 454 uses `--status-failed` for the "Not saved" label. The token block (lines 193 to 195) defines only `--status-draft`, `--status-reviewed` and `--status-saving`. The color of the failed label is unspecified, so the no-red rule for that label cannot be checked from the tokens. | Token coverage (DESIGN.md contract); reserved-red rule (DESIGN.md "The reserved red") | Define `--status-failed` as an alias of `--ink` or `--ink-soft`, with the label text, and state that it is never `--flag`. |
| Minor | content-design | Screen 10, validation "too long": "so {over} need to go". At one character this reads "1 character need to go". | Redish (plain language, read as a whole); Yifrah (cause plus fix) | "This note is {n} characters. The limit is 1,000, so remove {over} to save it." |
| Minor | content-design | The bad-link fallback wording differs slightly between screen 9 ("Ask the person who sent it for a new link.") and screen 12 ("Ask the person who sent it to you for a new link."). | Nielsen #4 (consistency) | Use one string in both places. |
| Minor | content-design | Screen 11 turned-off state repeats itself: the status line "Link turned off." sits above the standing text "The link is turned off. Nobody can open the letter with it." | Redish (scannability; cut repeated information) | Keep one of the two lines. |
| Minor | spec completeness | Screen 9 rows "No flags", "Dozens of flags" and "No confidence data" carry no quoted text and no N/A reason in the copy sense. They describe absence instead. Compliant in substance. | DW-6.1 enumeration rule | Add "N/A: no copy; the state is the absence of the key" to each row. |
| Minor | edge case (note) | Screen 9 "Error: server error" shows "Something went wrong" on `/s/<token>`, while unknown and turned-off tokens get the 404 bad-link page. The spec does not say what an unknown token shows when the server faults. Wording does not reveal existence, but a fault-time difference could. | Bad-link edge case: must not reveal whether a letter exists | Add one line to screen 9 or 12 stating that a server fault on an unknown token also shows the bad-link page, or that the fault page is identical for all tokens. |

## Requirement Fulfillment

### DW-6.1
PREMISE:  every state in the 4 new page specs has final copy. (The 4 new screens are screens 9, 10, 11 and 12 in JOURNEY.md: the shared letter view, the owner share-link screen, and the other two new screens. Enumerate every state each spec lists and check each has quoted final text, or an N/A row that justifies why. No placeholders.)
EVIDENCE: Enumerated every state row in each spec.
- Screen 9 (`/s/<token>`): Populated = "As above", with block copy quoted in blocks 1 to 6 ("{sender} to {recipient}, {date}", "Someone shared this letter with you. You can read it and add a note.", "Transcribed by software; not yet checked", "Jump to notes", "Underlined words are ones the software wasn't sure of.", "Page {n} of {N}"). Empty, no pages: "This letter has no pages yet." Empty, no transcription: "No transcription yet for this page." No flags: state of absence, no copy (Minor, see table). Dozens of flags: no copy by design. Image fails: alt "Page image unavailable. This link may have been turned off. Ask the person who sent it for a new link." plus a visible line with the same words. No confidence data: no copy; status line stays (Minor). Server error: "Something went wrong. Try again in a moment." with "Reload this page". Bad or turned-off link: refers to screen 12. Loading: N/A with reason (server-rendered; images reserve height).
- Screen 10 (notes): Empty relative: "No notes yet. If you know something about this letter, such as who is in it or where it was written, you can add it below." Empty owner: "No notes yet. Notes from people with the link appear here." Populated: "Skip to add a note". Name remembered: "Posting as {name}.", "Not you?", "Name cleared." Name not known: label "Your name", helper "Shown beside your note. It isn't checked, and everyone with this link can see it." Validation: "Write a note to add it." / "Add your name so people know who wrote this." / "{n} of 1,000" and "This note is {n} characters. The limit is 1,000, so {over} need to go." Saving: "Adding". Success: "Note added". Save failed: "Not saved. Your note didn't go through. What you typed is still here. Try again in a moment." Link turned off at post: screen 12 with its note-post block. Owner remove confirm: "Remove this note? It will disappear for everyone with the link and can't be undone." with "Yes, remove" / "Keep". Owner removed: "Note removed". Owner remove failed: "Not removed. Couldn't remove this note. It's still there. Try again."
- Screen 11 (owner share): Not shared: "This letter isn't shared." / "Create link". No pages: "Add at least one page before sharing." Post-removal: "This letter has no pages now. The link still works, and people who open it see 'This letter has no pages yet.'" Creating: "Creating", "Link created.". Shared: "Link to this letter", "Copy link", "Share", "Created {date}.", "Turn off link". Copied: "Copied", "Link copied." Copy failed: "Couldn't copy automatically. The link is selected, so you can copy it by hand." Turn-off confirm: "Turn off this link? Anyone who has it won't be able to open the letter. Notes are kept." Turned off: "The link is turned off. Nobody can open the letter with it. Notes are kept." / "Create a new link" / "A new link has a new address. The old one stays off." Error: "Not created. Couldn't create the link, so nothing is shared. Try again." / "Not turned off. Couldn't turn off the link, so it still works. Try again." Loading: N/A with reason.
- Screen 12 (bad link): Default: tab "Link not working", heading "This link isn't working", paragraph "It may have been typed wrong, or it may have been turned off. Ask the person who sent it to you for a new link." Note-post variant: "Your note, in case you want to keep it" / "It wasn't saved. Select the text below to copy it." Empty, error, loading: N/A with reason.
- Confirms on screens 1 and 2 (per Conventions): "Delete this letter, its pages and its notes? It can't be undone." (+ "Its link will stop working.") with "Yes, delete" / "Keep".
- No `{placeholder}`-style text, "TBD", "lorem" or "TODO" appears in the four specs. `{braces}` tokens are app-filled (Conventions line 267 says so).
- Placeholder language remains in DESIGN.md at lines 460 and 479 (see Major rows). The JOURNEY page specs themselves are final.
VERDICT:  PASS (Major cross-document conflicts recorded above; they are outside the four page specs but would reintroduce placeholders at build time)

### DW-6.2
PREMISE:  a deceptive-patterns check finds no confirmshaming or hidden costs. (Run your own check on the copy of those four screens plus the confirm wording on screens 1 and 11.)
EVIDENCE: Checked against the deceptive-patterns categories (confirmshaming, urgency or scarcity, hidden costs, misdirection, friction asymmetry, disguised ads, privacy misdirection, forced identity, trick wording).
- Confirmshaming: none. Every decline reads "Keep", the only decline wording (Conventions line 264). No guilt text in any confirm: "Delete this letter ...?", "Remove this note? ...", "Turn off this link? ...". Verified across screens 1, 10 and 11.
- Hidden costs: consequences are stated beside the control, as Conventions line 267 requires. Delete: "can't be undone", "Its link will stop working." Remove: "It will disappear for everyone with the link and can't be undone." Turn off: "Notes are kept." Share: "Anyone you send the link to can also pass it on." Visibility: "Everyone with this link can see notes. Names aren't checked." Name memory in the browser is disclosed ("This browser will remember it"). No cost, fee, or upsell appears.
- Urgency and scarcity: none. No countdowns, "last chance", "only N left" or deadlines. The only time-sensitive wording is "Try again in a moment", which is retry guidance, not pressure.
- Misdirection and friction asymmetry: creating and turning off a link are both one action plus one confirm for turn-off. Keep receives focus on every confirm, so the safe path is the default. Button hierarchy disagrees between documents (Major row), but no screen hides or disguises the decline.
- Privacy misdirection: the shared view states it is not indexed and sends no referrer (screen 9 Entry). Relatives are told notes are visible to everyone with the link.
- Forced identity: the name field is required when no name is remembered ("Add your name so people know who wrote this."). It is disclosed and honest, so it is not a dark pattern. It is a friction choice for the relative; no requirement covers it.
- Regulatory exposure: none identified in the copy.
- Result: no confirmshaming, no hidden costs, no Brignull category matched. No honest-alternative rewrite is needed for a finding. Minor copy items are listed above.
VERDICT:  PASS

## Edge cases

EDGE-1 (bad-link page must not reveal existence)
PREMISE:  same wording for unknown and turned-off links.
EVIDENCE: Screen 12 uses one paragraph "It may have been typed wrong, or it may have been turned off. Ask the person who sent it to you for a new link." for mistyped, malformed, unknown and turned-off tokens. Same status (404), no timing difference. Note-post and image requests route to the same page. Residual gap: a server fault on an unknown token is not specified (Minor, see table).
VERDICT:  PASS

EDGE-2 (honest about unverified names and note visibility)
PREMISE:  copy must be honest about unverified names and about note visibility to everyone with the link.
EVIDENCE: Screen 10 relative: "Everyone with this link can see notes. Names aren't checked." Name helper: "It isn't checked, and everyone with this link can see it." Owner: "Notes are visible to anyone who has this letter's link. Names aren't checked." Screen 11: "Anyone with the link can read this letter and its notes, and can add notes."
VERDICT:  PASS

EDGE-3 (no urgency or guilt wording)
PREMISE:  no urgency or guilt wording anywhere in the new copy.
EVIDENCE: Scanned screens 9 to 12 and confirms for "!", "sorry", "oops", "hurry", "last chance", "expires", "only", "please", "you must". No exclamation marks, no apology, no deadlines. Matches: "need to go" (screen 10 counter, Minor grammar issue, not guilt) and "Try again in a moment" (retry guidance).
VERDICT:  PASS

EDGE-4 (no red except uncertain words)
PREMISE:  no red used or implied for anything except uncertain words.
EVIDENCE: JOURNEY Conventions line 263: red only for uncertain words; no red on errors, Delete, Remove or Turn off. DESIGN.md "The reserved red" lists buttons, errors, Delete, Remove, Turn off, confirms, status lines as never red. `--flag` (#b3152b) is referenced only for flagged words and the shared-view key sample (DESIGN.md lines 198, 231 to 236, 390). Errors use the 2px ink rule (`--border-error`, line 337). Gap: `--status-failed` (DESIGN.md line 454) is undefined, so the failed-status color cannot be confirmed from the tokens (Major row). No copy requires red.
VERDICT:  PASS (token gap recorded)

## Notes (non-blocking)
- Pixel evidence gap: no render exists for this phase. Contrast, hierarchy and layout of screens 9 to 12 were not checked. The DESIGN.md contrast table covers the flagged-word and status pairs on paper, but not the `--status-failed` token because it is undefined.
- Assessment B: N/A (no rendered artifact). Not a skipped detector.
- The 900-character counter (screen 10) is a limit notice, not urgency. Left as is.
- Screen 10 requires a name on the first note. This is disclosed and honest; it is a usability choice, not a dark pattern.
- Consider a spec line for the server-fault path on `/s/<token>` (Minor edge-case row).

## Issues (if FAIL)
None. Verdict is PASS. Recommended before build sign-off: the four Major rows (DESIGN.md placeholder language at lines 460 and 479; confirm button hierarchy; undefined `--status-failed`).

**Verdict: PASS**

DESIGN-REVIEW PASS. Report written to /Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/.design-foundations/build/2026-12-11-letter-archive-phase-6-review.md
