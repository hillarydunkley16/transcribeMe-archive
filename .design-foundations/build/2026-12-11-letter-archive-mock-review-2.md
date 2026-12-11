# Design Review: Letter Archive mock (styled), review 2

## Rendered Evidence (Step 0)
- Screenshots: styled-index-1200.png, styled-index-390.png, styled-index-empty-1200.png, styled-index-empty-390.png, styled-upload-1200.png, styled-upload-390.png (all in `.design-foundations/mock/`)
- Surface: library (populated), library (empty), upload page; 1200 and 390 widths. Source reviewed: styled-index.html, styled-index-empty.html, styled-upload.html, plus DESIGN.md (Kept Margins, Phase 4 and Phase 5 tokens) and JOURNEY.md screens 1 and 3.

## Assessment B — Deterministic Detector
- Command: `node scripts/detect.mjs` on styled-index.html, styled-index-empty.html, styled-upload.html, redirected to `scratchpad/detect-letter-archive-mock-2.json`
- Exit: 0 (ran)
- Findings: 1 advisory hit, rule `numbered-section-markers`, evidence "decorative sequence: 03, 04, 06, 11, 12"
- Opened only after Assessment A findings were frozen: YES
- Resolution: the numbers are the real filename serials of the letters (ruth-to-edwin-1944-03.pdf, edwin-to-ruth-1944-04.pdf, marta-to-ruth-1951-11.pdf, ruth-to-helen-1958-06.pdf, helen-to-ruth-1962-12.pdf). They are data, not section numbering. Kept as a Note, not a defect. No fix needed.

## Triage
- Baseline (always-on): visual + usability
- Dispatched: visual baseline (typography, color, composition, hierarchy, AI-tells); usability baseline (state, targets, confirm pattern, focus order).
- Not applicable: data-viz (no charts); journey (only the two pages named in the DWs were reviewed); behavioral and deceptive-patterns (no conversion surface).
- Deferred: none.

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Minor | visual / composition | Upload page at 1200px: the page-row margin track sits inside the `.body` column, which the outer `.layout` track has already narrowed. The transcription column is about 349px (about 36 characters per line), below the about 63-character wide measure the Phase 5 breakpoint note cites. | Measure and line length (Phase 5 breakpoints table; Bringhurst measure guidance) | Let the page row span the full body width, or drop the outer track on the upload page, so the reading column reaches about 510px at 1152px. |
| Minor | visual / system discipline | `styled-*.html` states "the only literals in @media are 48rem and 72rem", but `.table` uses `@media (max-width:47.99rem)`. | The file's own token rule; design-systems token discipline | Rewrite the phone table rules as min-width rules, or name the breakpoint as a token-backed value, so the only `@media` literals stay at 48rem and 72rem. |
| Minor | visual / coverage | No flagged word (`.flag`, red wavy underline) is rendered on any screen. The only saturated value in the system is therefore not verified on pixels. | DESIGN.md "The reserved red" (the flag is the one red; it must be visible and checked on render) | Add one flagged word to the upload transcription and one to the library snippet, then re-render and check the flag on the page. |
| Minor | visual / copy typography | Empty-state copy "You haven't added any letters yet" uses a straight apostrophe. | Typographic apostrophe (Bringhurst, typography basics) | Use a typographic apostrophe (haven’t). |
| Note | detector | `numbered-section-markers` advisory: "decorative sequence: 03, 04, 06, 11, 12". The numbers are real filename serials of the letters. | Register and context: real data is not decorative numbering (DESIGN.md "Never": zero-padded decorative numbers) | None. Recorded as a false positive for this surface. |

Assessment A also checked and found clean: no hex literal outside the `:root` token block in any of the three HTML files (grep), no inline color, and no shadows, gradients or cards.

## Requirement Fulfillment
### DW-MOCK.1
PREMISE:  "the mock renders a viewable surface for the named page(s) (a home/library page and an upload page)."
EVIDENCE: All six PNGs render. The library (populated and empty) and the upload page show the legend headings, the search row, the table with status, tags and snippet, the inline Delete confirm with Keep focused, the upload form, the phone-upload block and the transcription check at 1200 and 390 widths.
VERDICT:  PASS

### DW-MOCK.2
PREMISE:  "text/interactive contrast and applied tokens hold on the rendered pixels (styled): DESIGN.md tokens applied, no hard-coded hex outside the token definitions."
EVIDENCE: Contrast recomputed from hex (WCAG relative luminance): ink #2f2e2a on paper #f6f0e4 = 11.97 (target 4.5); ink-soft #66635c on paper = 5.28 (4.5); accent #4e6485 on paper, and on-accent on accent button = 5.31 (4.5); flag #b3152b on paper = 6.05 (4.5); rule #8c8374 on paper = 3.30 (3.0, non-text). All match the Phase 4 table. Hex grep across the three HTML files returns hex only inside the `:root` block. Rendered text (labels, status lines, table cells, note-free library, form fields) reads at the stated tokens. Caveat: the flag state is not rendered, so its pixel contrast is verified by calculation only (see Minor row 3).
VERDICT:  PASS

**All requirements met:** YES

## Notes (non-blocking)
- The QR graphic on the upload page is a decorative stand-in and does not encode a real link. Fine for a mock, but it cannot be scanned.
- Distinctiveness: the direction is nameable (Kept Margins: legend rules, serif reading voice, cream ground, muted blue ink, no cards). It is not a generic default, so the distinctiveness criterion is met.
- Detector hit is a false positive for this surface (see table). No severity assigned to the detector finding beyond Note.
- Lowercase "Upload" and "Log Out" in the nav are consistent with the screen specs. No issue.

## Issues (if FAIL)
None. No Critical or Major findings. Verdict is PASS with three Minor items and one Note to address in the next pass.

**Verdict: PASS (Minor items listed above; no blockers)**
