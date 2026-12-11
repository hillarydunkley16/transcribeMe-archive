# Design Review: Phase 4 - Type and color (flagged paragraph mock), review 2

## Rendered Evidence (Step 0)
- Screenshots: existing `-flagged-paragraph.png` (1200px desktop), `-phone.png` (500px, with PROBE footer), `-gray.png` (grayscale filter), `-zoom.png`. The existing `-zoom.png` shows only the header and first legend, with no flags, so it does not evidence flag spacing. Fresh 2x phone-width render taken for this review at `/private/tmp/claude-501/s/684515728232/scratchpad/flags-2x.png`.
- Surface: flagged-paragraph mock (2 letter pages, 25 flags, notes block), plus DESIGN.md Phase 4 tokens (type scale, color, flag style, contrast table).
- Coverage gap: the named web fonts (Literata, Source Sans 3) are not installed and the mock has no `@font-face`, so Georgia and Arial rendered. Scale, leading and flag geometry are judged on the fallback stack. Word widths and wrap points will differ with the real faces.

## Assessment B — Deterministic Detector
- Command: `node /Users/hillarydunkley/.claude/plugins/cache/rtd/design-for-ai/4.2.0/scripts/detect.mjs <flagged-paragraph.html> > /private/tmp/claude-501/s/684515728232/scratchpad/review-2-detect.json` (written to scratchpad, so the existing `-review-2-detect.json` in the build folder was not overwritten)
- Exit: 0 (ran)
- Findings: 0 (rules run: 16; status "ran")
- Opened only after Assessment A findings were frozen: YES

## Triage
- Baseline (always-on): visual + usability
- Dispatched: visual baseline (typography and color are the subject of Phase 4), usability (the flag cue and the legend navigation are operated by the reader). Doctrine read: chapter-03 typography (medium-form, texture, letterfit), chapter-08 color science (color-only meaning, redundant cues).
- Not applicable: data-viz (no charts), journey (single page), behavioral/deceptive-patterns (no conversion surface). content-design not loaded: microcopy is out of Phase 4 scope.
- Deferred: none

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Minor | visual | Self-hosted faces are declared in DESIGN.md (`static/fonts/`, `font-display: swap`) but the mock has no `@font-face`, so the reviewed render is Georgia/Arial. Type color and wrap cannot be judged on Literata/Source Sans 3. | Medium-form (ch03): judge the face that will render | Build step: add `@font-face` and re-render the mock with the real faces before Phase 5 sign-off |
| Minor | visual | Scans are flat stripe placeholders (`--mock-scan-*`), so the frame-against-scan check is against a solid fill, not a real photograph. | Edge case: flag and frame legibility against real paper tones | Re-check the frame on a real white and dark-brown scan when one exists |
| Minor | usability | The `-zoom.png` shipped with the mock shows no flags, so the flag spacing evidence is weaker than its name suggests. | Evidence quality (not a principle violation) | Replace it with a flag-region crop in a later review |
| Note | visual | Flag wave is 1.5px on a 17px serif. At 2x it reads cleanly; at 1x it is thin but distinct from the straight link underline (shape differs). | Chapter 03 texture: even weight across the block | None required; recheck on the real face |

No Critical or Major findings. Assessment B (detector) contributed 0 rows.

## Requirement Fulfillment

### DW-4.1
PREMISE:  "contrast ratios are recorded for every text/background token pair, and all pass WCAG AA (4.5:1 body, 3:1 large). Enumerate every text-colour token and every surface token in DESIGN.md yourself, check that each combination that can occur has a recorded ratio in the DESIGN.md contrast table, and recompute at least 8 of them from the hex values."
EVIDENCE: Text tokens in DESIGN.md: --ink, --ink-soft, --note-graphite, --accent, --accent-deep, --on-accent, --flag, plus status aliases (--status-draft/reviewed/saving, which alias existing tokens). Surface tokens: --paper, --paper-sunk, --paper-lift. Every text-on-surface pair that can occur (7 text tokens x 3 surfaces, plus on-accent on accent and accent-deep) has a row in the DESIGN.md table (19 text pairs, all listed). I recomputed all 19 text pairs plus the rule/focus pairs with WCAG 2.x relative luminance from the hex values in a script (`/private/tmp/claude-501/s/684515728232/scratchpad/contrast.py`). Every recomputed value matches the table to two decimals: ink/paper 11.98, ink-soft/paper-sunk 4.87, note-graphite/paper-sunk 5.62, accent/paper-sunk 4.90, accent-deep/paper 12.06, flag/paper 6.05, flag/paper-sunk 5.58, on-accent/accent 5.31, rule/paper 3.30, rule/white-scan 3.74, rule/brown-scan 3.66. Minimum text ratio is 4.87:1 (ink-soft on paper-sunk), above 4.5. Minimum non-text ratio is 3.04:1 (rule on paper-sunk, a hover border), above 3. Text never sits on a scan in the mock, so the scan surfaces need no text pair.
VERDICT:  PASS

### DW-4.2
PREMISE:  "the red flag passes 4.5:1 on the paper tone, and the underline cue is distinguishable without color."
EVIDENCE: --flag #b3152b on --paper #f6f0e4 = 6.05:1 (recomputed). In the grayscale render (`-gray.png`, `body.gray { filter: grayscale(1) }`) every flagged word keeps a wavy underline that is visibly distinct from the straight underline on the "Open page larger" link. The wave is a shape cue, so it survives without hue.
VERDICT:  PASS

### DW-4.3
PREMISE:  "type scale tokens `--text-xs` to `--text-4xl` present in DESIGN.md."
EVIDENCE: DESIGN.md lines 157-165 define --text-xs (0.8125rem), --text-sm, --text-base, --text-md, --text-lg, --text-xl, --text-2xl, --text-3xl, --text-4xl (0.8125 to 2.5rem). All nine present in the Phase 4 `:root` block.
VERDICT:  PASS

### DW-4.4
PREMISE:  "the transcription body token resolves to 17-18px at phone width with line height at least 1.5; note text is at least 14px and note attribution at least 13px."
EVIDENCE: `--text-reading: var(--text-md)` = 1.0625rem = 17px below 45rem; `--text-lg` = 18px at 45rem and up. Leading `--leading-reading: 1.65`. The phone render's PROBE footer reads `width=500 transcription=17px leading=1.65 note=15px attribution=13px flags=25 family=Literata` (the family is the declared name; the drawn face is the fallback). Note text is 15px (`--text-sm`, above the 14px floor). Attribution is 13px (`--text-xs`, at the 13px floor).
VERDICT:  PASS

### DW-4.5
PREMISE:  "a mock paragraph with at least 10 flagged words stays legible, with the underline cue distinct and not colliding between lines."
EVIDENCE: The mock has 25 flagged words (page 1: 15, page 2: 10, counted in the HTML and matching the "15/10 uncertain words" counts). In the 2x phone render, the wave sits clear of the next line's ascenders. The two closest adjacent-line flags, "fourteenth" (line 3) and "Pettibone" (line 4), show a visible gap between wave and ascenders. Neighbouring flags in one line ("please do not fret") read as separate waves because the space between them is outside both spans. The 1.65 leading and 0.28em offset match the DESIGN.md claim (tested at 14 flags there; 25 here).
VERDICT:  PASS

### DW-4.6
PREMISE:  "the DESIGN.md DNA section (everything above the `<!-- END OF DNA -->` marker, matched as an exact line) is unchanged. Verify with `diff <(git show HEAD:DESIGN.md | sed '/^<!-- END OF DNA -->$/q') <(sed '/^<!-- END OF DNA -->$/q' DESIGN.md)` run in the worktree."
EVIDENCE: Ran the command in the worktree: no output, exit 0. The marker appears exactly once in the working file and once in HEAD. The DNA section is byte-identical to HEAD.
VERDICT:  PASS

## Edge cases

### EC-1: red flag at AA on the cream paper tone, including any hover tint
EVIDENCE: --flag on --paper 6.05:1; on --paper-sunk (the control hover and pressed tint) 5.58:1; on --paper-lift 6.48:1. All above 4.5. The mock has no flag hover state, and DESIGN.md forbids a background on flags, so the tint case is covered by computed ratio only.
VERDICT: PASS

### EC-2: flag legibility beside a scan (white and dark-brown)
EVIDENCE: The scan frame uses --rule #8c8374. Against the white placeholder 3.74:1 and against the brown placeholder 3.66:1, both above the 3:1 non-text floor. In the desktop and phone renders the frame reads on both placeholders, and the grayscale render keeps it visible. Caveat: the scans are flat fills, not photographs (see Minor finding above).
VERDICT: PASS

### EC-3: many flags in one paragraph (neighbouring flags and flags on adjacent lines)
EVIDENCE: 25 flags across two pages, including runs of adjacent flags ("please do not fret") and cross-line neighbours ("fourteenth"/"Pettibone", "Granville"/"kindly"). No wave collides with another line's glyphs in the 2x render. Each flag is its own span, so the count stays honest.
VERDICT: PASS

## Constraint checks (locked DESIGN.md)
- Muted palette, red as the only warm saturated value: the only saturated value is --flag (#b3152b). The accent #4e6485 and the paper/ink tones are low chroma. The brown scan placeholder is a dark, low-chroma brown.
- Red never on buttons or removal: the mock has no buttons. Red appears only on flagged words.
- No Inter, Roboto, Open Sans, system-ui or Space Grotesk: the stacks are Literata / Source Sans 3 / Georgia / Iowan Old Style / Times New Roman / Helvetica Neue / Arial. None is banned.
- Distinctiveness (ai-tells CHECKER mode): the direction is nameable ("a restrained, old letter-book"), and the legend-heading rule and the marginal flag count are choices a generic system would not produce. Not generic. No distinctiveness failure.

## Notes (non-blocking)
- Fonts: see the coverage gap above. Pixel-level type judgments are provisional until the named faces render.
- Mock scans: placeholder stripes stand in for real scans. The frame test is against flat fills.
- The `-zoom.png` in the build folder does not show flags. The flag evidence here comes from the fresh 2x render.
- No detector findings. No register-justified hits to resolve.

## Issues (if FAIL)
None.

**Verdict: PASS**

DESIGN-REVIEW PASS. Report written to /Users/hillarydunkley/cs50_final/.claude/worktrees/letter-archive/.design-foundations/build/2026-12-11-letter-archive-phase-4-review-2.md
