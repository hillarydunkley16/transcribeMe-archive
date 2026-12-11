# Design Review: Phase 5 - Design system and component specs (letter archive)

## Rendered Evidence (Step 0)
- Screenshots: `.design-foundations/build/2026-12-11-letter-archive-phase-5-sheet-laptop.png` and `...-sheet-phone.png` (both read and inspected)
- Surface: component sheet HTML (`...-phase-5-component-sheet.html`) with `...-phase-5-components.css`, plus DESIGN.md Phase 5 section and the token-to-surface map. Fidelity: static component sheet with fallback fonts (Georgia, Arial), hover and focus forced by mirror classes.
- Contrast: recomputed by hand-run script from the hex values in DESIGN.md (WCAG relative luminance), not from any project script's PASS output.
- DNA check: `md5` of DESIGN.md content above `<!-- END OF DNA -->` at HEAD and in the working tree are identical (`f7cb9def…0531`).

## Assessment B - Deterministic Detector
- Command: `node scripts/detect.mjs .design-foundations/build/2026-12-11-letter-archive-phase-5-component-sheet.html > .design-foundations/build/2026-12-11-letter-archive-phase-5-detect.json` (script from the design-for-ai 4.2.0 plugin)
- Exit: 0 (ran)
- Findings: 1 hit, `em-dash-overuse` (medium), evidence "7 em-dashes in body copy". Not kept: I grep'd the HTML for U+2014 and found 0 em-dashes, so the evidence string does not match the file. Recorded as a detector anomaly in Notes, not as a finding.
- Opened only after Assessment A findings were frozen: YES

## Triage
- Baseline (always-on): visual + usability
- Dispatched: `design-systems` (surface is a token system and component spec, DW-5.1, 5.4, 5.6); `interaction` (buttons, fields, confirm, share controls have stated state lifecycles, DW-5.2, DW-5.7); `responsive` (phone and wide breakpoints, capture variant, touch targets, edge cases on touch and keyboard).
- Not applicable: `data-viz` (no charts), `journey` (no route in this artifact), `behavioral` and `deceptive-patterns` (no conversion surface), `content-design` (microcopy only in sample strings; not reviewed beyond error labels).
- Deferred (if capped): none.

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Critical | usability / interaction | The capture screen's "Take a photo" control is `<label class="btn btn--lg" for="cam">` wrapping `<input type="file" hidden>`. The only focusable element is hidden, so the control has no focus state, no focus ring, and no button role. Keyboard and assistive-tech users cannot take a photo. The sheet shows no focus state for this control. | Interaction: every interactive element needs a visible focus indicator (interaction.md, Must pass; WCAG 2.4.7, 2.1.1). Component spec, Buttons: focus state required. | Use a real `<button>` that calls `input.click()`, or keep the input visually hidden (not `hidden`) and style the label on `:focus-within` with the same `--focus` outline. Render the focus state on the sheet. |
| Major | design-systems | One-off literals in the component CSS, against the "tokens only" rule the CSS header and map both claim. `.page-row` uses `clamp(var(--size-scan-min), 32%, var(--size-scan))` at lines 151 and 156 (a raw 32% size). `.capture` uses `min-height: 100dvh` (line 180). The sheet uses `aspect-ratio: 3 / 4` (`.ph-light`, `.ph-dark`). The map's "no literal sizes" claim is contradicted by the file. | design-systems: extend, never replace; one-off values bypass the tier (Frost / Kholmatova token governance; design-systems.md Rules: tier boundary is the design decision layer). | Promote the scan share to a named tier-2/3 token (for example `--scan-share`), and the viewport height to a named token or `--size-*`; move the 3 / 4 ratio to a token. Re-run the lint against the CSS, not only the map. |
| Minor | visual (spec coverage) | Several spec-table states are not rendered on the sheet: share "creating" and "copy failed", note "removed", and the inline confirm "failed" state. All are specified in DESIGN.md. | interaction.md: design the full lifecycle (default, hover, focus, active, disabled, loading, error, success) for each element. | Add rows for these states to the sheet so the pixels match the spec. |
| Minor | visual | Keyboard-open-on-phone handling is in CSS only (`scroll-margin-block` on fields, `scroll-padding` on html). No render shows it. | responsive: keep all functionality reachable at the narrowest width (responsive.md). | Verify in a real phone browser; no change required on the spec. |

Distinctiveness (always on): PASS. The direction is nameable in three words ("restrained old letter-book"), and the legend heading on a rule is a choice a generic system would not make. Not a Critical.

## Requirement Fulfillment
### DW-5.1
PREMISE:  all semantic aliases resolved (`--background`, `--surface`, `--text`, `--accent-solid`); `--accent-solid` resolves to a muted tone, never the flag red.
EVIDENCE: DESIGN.md Phase 5 resolves `--background` to `#f6f0e4`, `--surface` to `#fbf8f3`, `--text` to `#2f2e2a`, and `--accent-solid` to `#4e6485`. `--accent-solid` is a desaturated blue-black. The sheet's semantic swatches render the four tokens. `--flag` (#b3152b) appears only in the `.flag` rule in components.css (grep).
VERDICT:  PASS

### DW-5.2
PREMISE:  every listed component has each applicable state specified (form fields: default, focus, disabled, error; buttons: default, hover, focus, disabled; status line: one state per status value), with any state left out marked N/A and justified.
EVIDENCE: Form fields show default, hover, focus, placeholder, disabled (with reason), error, and read-only on the sheet. Buttons show primary default, hover, focus, disabled with reason, and loading; secondary default, hover, focus, disabled; text default, hover, focus, disabled. The status line shows Draft, Reviewed, Not transcribed, Saving, Saved (first and quiet), Not saved, and Shared. Failing: the capture-screen camera control (`<label class="btn btn--lg">` around a `hidden` file input) has no focusable element and therefore no focus state. The spec has a focus state for buttons, so the requirement is not met for this control.
VERDICT:  FAIL (see Critical finding 1)

### DW-5.3
PREMISE:  interactive elements pass AA non-text contrast (at least 3:1).
EVIDENCE: Recomputed: secondary button and input border `--rule` #8c8374 on `--paper` #f6f0e4 = 3.30:1; on `--paper-lift` #fbf8f3 = 3.53:1; hover border `--ink-soft` #66635c on `--paper` = 5.28:1. Focus ring `--accent-deep` #232e3f on `--paper` = 12.06:1 and on `--paper-lift` = 12.92:1. Primary fill `--accent` on the text `--on-accent`: 5.31:1 (text, see DW-5.7). Disabled controls are exempt. The camera control has no focus ring at all (see DW-5.2), which is a separate defect.
VERDICT:  PASS

### DW-5.4
PREMISE:  the DESIGN.md DNA section is unchanged after Phase 5 (compare against git HEAD: everything above the exact line `<!-- END OF DNA -->` must be identical).
EVIDENCE: Content above `<!-- END OF DNA -->` in the working tree and in `git show HEAD:DESIGN.md` gives the same md5 `f7cb9defc0c403506b7ee20f4a900531`. The working tree diff (status M) is only the appended Phase 5 section.
VERDICT:  PASS

### DW-5.5
PREMISE:  the capture-screen variant uses only tokens from the shared set (no new color or type tokens) and has fewer surface treatments than the laptop detail screen: no decorative rules or secondary panels.
EVIDENCE: The `.capture` block (components.css lines 178–185) and the `#capture-screen` sheet section use only existing tokens (`--background`, `--text`, `--button-*`, `--font-sans`, `--text-2xl`, `--text-lg`, `--size-form`, `--space-*`). The capture variant renders as one sans column with no legend, scan, rule, or panel. The surface map records 5 treatments for capture versus 12 for the laptop detail screen. The only rules on capture are the firm error rule, which is a state. Note: the one-off literal problem (DW-5.6) is not in `.capture` except `100dvh`, which is not a color or type token.
VERDICT:  PASS

### DW-5.6
PREMISE:  a token-to-surface map shows each of the 12 page specs and the layout wrapper using only semantic tokens from DESIGN.md, with no one-off colors, sizes or spacing values.
EVIDENCE: The map covers the layout wrapper and surfaces 1–12. Colors and type use named tokens. But the map's "no literal" claim is contradicted by the CSS it describes: components.css line 151 and line 156 `clamp(var(--size-scan-min), 32%, var(--size-scan))` (one-off 32% size, used by `.page-row`, which serves surfaces 2 and 9); line 180 `min-height: 100dvh` (`.capture`, surfaces 7 and 8). `aspect-ratio: 3 / 4` on the sheet placeholders is a one-off ratio. Color and spacing are token-only.
VERDICT:  FAIL (see Major finding 2)

### DW-5.7
PREMISE:  every text/background pair in the component specs, in each state (disabled is exempt per WCAG), passes AA (4.5:1 body, 3:1 large).
EVIDENCE: Recomputed from DESIGN.md hex values: `--ink` on `--paper` 11.98; on `--paper-sunk` (hover, mark, search tint) 11.05; `--ink-soft` (`--text-muted`, status-quiet, note-meta, placeholder, reason text) on `--paper` 5.28, on `--paper-sunk` 4.87, on `--paper-lift` 5.66; `--note-graphite` (note text) on `--paper` 6.09 (Phase 4 value, consistent); `--accent` (link, primary fill with `--paper` text) on `--paper` 5.31; `--accent-deep` (link hover, primary hover with `--paper` text) on `--paper` 12.06; `--flag` on `--paper` 6.05 and on `--paper-sunk` (owner hover tint) 5.58. Every pair meets 4.5:1. Disabled text pairs are exempt. Large-text pairs pass 3:1.
VERDICT:  PASS

### Edge cases
- **Hover-only affordances must work on touch:** PASS. Every hover style is inside `@media (hover: hover)`, and `:active` mirrors the hover look. Note Remove is always visible (no hover reveal). The flag bar opens on selection with 44px targets. The magnifier is optional and tap opens the image.
- **Keyboard open on phone:** PASS (in CSS). `scroll-margin-block: var(--space-8)` on fields and `scroll-padding-block-end` on `html`; no fixed bars. Not visually demonstrated on the sheet (Minor note).
- **No red on buttons or removal:** PASS. `--flag` is used only by `.flag` and the flagged-word key. Buttons, Remove, confirm, and errors use ink, accent, or neutral tokens.
- **Visible focus rings:** FAIL for the capture-screen camera control (no focusable element, no ring). PASS for buttons, fields, and flagged words (2px `--accent-deep` ring).
- **Inline confirmation, no modal:** PASS. Remove, Turn off, and Delete all use the inline `.confirm` block; no dialog element appears in the sheet or CSS.

## Notes (non-blocking)
- Detector anomaly: `em-dash-overuse` reported "7 em-dashes in body copy", but the sheet HTML contains 0 U+2014 characters. Treated as an unreproducible detector hit and not kept as a finding.
- The surface map says a lint script checks for literals. The CSS contains literals the map does not mention (see Major finding 2), so the lint either did not scan `clamp()` percentages or did not run on this file. I did not run the lint script.
- Fallback fonts (Georgia, Arial) are used because Literata and Source Sans 3 are not installed; pixel line lengths and wrapping will differ with the real faces. Not a finding.
- Spec-only states not rendered on the sheet: share "creating" and "copy failed", note "removed", inline confirm "failed" (Minor finding 3).
- The phone screenshot shows the component sheet at phone width; the capture variant reads clearly there.

## Issues (if FAIL)
1. Capture-screen camera control is not focusable (hidden file input wrapped in a label styled as a button): no keyboard or screen-reader access, no focus ring. Critical / usability, interaction / WCAG 2.1.1, 2.4.7 / Fix: real button that triggers the input, or a visually hidden input with `:focus-within` styling on the label, and a rendered focus state on the sheet. Blocks DW-5.2 and the visible-focus edge case.
2. One-off literals in components.css: `32%` in two `clamp()` calls (`.page-row`, lines 151 and 156), `100dvh` in `.capture` (line 180), and `aspect-ratio: 3 / 4` on the sheet placeholders. The token-to-surface map claims zero such literals. Major / design-systems (token tier discipline) / Fix: name the scan share and the viewport height as tokens, move the placeholder ratio to a token, re-run the lint against the CSS. Blocks DW-5.6.

**Verdict: FAIL — blockers: (1) DW-5.2 and the visible-focus edge case: the capture-screen camera control has no focusable element or focus ring; (2) DW-5.6: one-off size literals (32%, 100dvh, 3 / 4) in the component CSS, contrary to the token-to-surface map.**

DW-5.1, 5.3, 5.4, 5.5, 5.7 PASS. Hover-only, keyboard-on-phone, no-red, and inline-confirm edge cases PASS.
