# Design Review: Phase 5, letter archive components (review 2)

## Rendered Evidence (Step 0)
- Screenshots: `.design-foundations/build/2026-12-11-letter-archive-phase-5-sheet-laptop.png`, `.design-foundations/build/2026-12-11-letter-archive-phase-5-sheet-phone.png`
- Surface: component sheet `.design-foundations/build/2026-12-11-letter-archive-phase-5-component-sheet.html` (all components, all states, laptop and phone layouts), components CSS, DESIGN.md Phase 5 section, token-to-surface map.
- Live browser: not run. Tab-order and focus indicators were checked from the CSS and the forced-state screenshots, not by keyboard in a live browser. This is a coverage gap.

## Assessment B: Deterministic Detector
- Command: `node scripts/detect.mjs .design-foundations/build/2026-12-11-letter-archive-phase-5-component-sheet.html > .design-foundations/build/2026-12-11-letter-archive-phase-5-review-2-detect.json`
- Exit: 0 (ran)
- Findings: 1, rule `em-dash-overuse` (medium), evidence "7 em-dashes in body copy". The detector gives no line number. I could not locate seven em-dashes in the sheet's visible copy on my read, so the location is unverified.
- Opened only after Assessment A findings were frozen: YES

## Triage
- Baseline (always-on): visual + usability
- Dispatched: design-systems (token tiers, component library, governance signal from the DW items); interaction (buttons, fields, focus, inline confirm and file input states); responsive (phone and laptop layouts, touch, keyboard-open signal from the edge cases)
- Not applicable: data-viz (no charts), journey (no page-to-page sequence reviewed here), behavioral (no conversion surface)
- Deferred: none

## Cross-Pillar Findings (ONE ranked report)
| Severity | Pillar | Problem | Principle | Fix |
|----------|--------|---------|-----------|-----|
| Minor | detector | `em-dash-overuse`: "7 em-dashes in body copy" (no line given; location not found on read) | ai-tells.md, copy rule | Check the source for the seven em-dashes; replace with commas or periods only where they are in visible copy. Not a requirement failure. |
| Minor | visual | Keyboard-open on phone is handled by mechanism (`interactive-widget=resizes-content`, `scroll-margin-block` on fields, `100dvh` on capture) but the phone screenshot does not show a keyboard-open state | responsive doctrine: test at the narrowest width with input active | Capture one phone screenshot with a field focused and the keyboard area reserved. |
| Minor | usability | Focus rings are verified in the forced-state screenshots (buttons, text button, file button, flag, field) but Tab order and `:has(input:focus-visible)` on the file input were not exercised in a live browser | interaction doctrine: "tab through the entire interface to confirm every element is reachable with a visible focus state" | Run a keyboard Tab pass in headless Chrome on the sheet and the capture screen. |

No Critical or Major cross-pillar findings. The surface has a nameable direction: a paper ground, ruled serif legends, one reserved red for flags, and a restrained interaction set. It is not generic.

## Requirement Fulfillment
### DW-5.1
PREMISE:  all semantic aliases resolved (`--background`, `--surface`, `--text`, `--accent-solid`); `--accent-solid` resolves to a muted tone, never the flag red.
EVIDENCE: DESIGN.md Phase 5 resolves `--background` #f6f0e4, `--surface` #fbf8f3, `--text` #2f2e2a, `--accent-solid` #4e6485 (muted blue-black). `--flag` #b3152b is the only red and no alias resolves to it. Screenshot shows the semantic tier swatches rendering these values.
VERDICT:  PASS

### DW-5.2
PREMISE:  every listed component has each applicable state specified (form fields: default, focus, disabled, error; buttons: default, hover, focus, disabled; status line: one state per status value), with any state left out marked N/A and justified.
EVIDENCE: Buttons rendered for primary and secondary (default, hover, focus, disabled) and text. Form fields rendered for default, hover, focus, disabled (with reason), error. Status line rendered for all seven values plus the saved/quiet steps. Loading, file button, confirm and share states also rendered. N/A rows are justified in DESIGN.md (e.g. flag hover N/A for relatives, note hover N/A because it is text).
VERDICT:  PASS

### DW-5.3
PREMISE:  interactive elements pass AA non-text contrast (at least 3:1).
EVIDENCE: Recomputed from hex: input border `--rule` #8c8374 on `--paper-lift` #fbf8f3 = 3.53:1; secondary button border `--rule` on `--paper` = 3.30:1; field hover border `--ink-soft` on `--paper-sunk` = 4.87:1; focus ring `--accent-deep` #232e3f on paper = 12.06:1 and on paper-lift 12.92:1; primary fill `--accent` #4e6485 on paper = 5.31:1. Disabled controls are exempt.
VERDICT:  PASS

### DW-5.4
PREMISE:  the DESIGN.md DNA section is unchanged after Phase 5 (everything above the exact line `<!-- END OF DNA -->` must be identical to git HEAD).
EVIDENCE: Extracted lines 1 through the exact marker line (line 136) from HEAD and from the worktree; `cmp` reports identical (136 lines each). The diff vs HEAD is confined below the marker: one changed line in the Phase 4 section (`min-width: 45rem` changed to `48rem`).
VERDICT:  PASS

### DW-5.5
PREMISE:  the capture-screen variant uses only tokens from the shared set (no new color or type tokens) and has fewer surface treatments than the laptop detail screen: no decorative rules or secondary panels.
EVIDENCE: Capture CSS (`.capture`, `.capture h1`, `.capture .btn`) references only tier 1-3 tokens already in DESIGN.md. Surface-treatment table: capture 5 treatments vs detail 12. Rendered capture screen shows no legend, scan, rule or panel; the only rule is the firm error rule on the message, which is an error state.
VERDICT:  PASS

### DW-5.6
PREMISE:  a token-to-surface map shows each of the 12 page specs and the layout wrapper using only semantic tokens from DESIGN.md, with no one-off colors, sizes or spacing values.
EVIDENCE: Surface map lists the layout wrapper and surfaces 1 through 12 with tier 2 and tier 3 tokens only. components.css has no hex, px, rem or em literals outside the `@media` breakpoints 48rem and 72rem (both named). Sheet-only overrides (`#capture-screen .capture { min-height: 0; padding-inline: 0 }`) are sheet scaffolding, not production surfaces.
VERDICT:  PASS

### DW-5.7
PREMISE:  every text/background pair in the component specs, in each state (disabled is exempt per WCAG), passes AA (4.5:1 body, 3:1 large).
EVIDENCE: Recomputed: ink on paper 11.98, ink-soft on paper 5.28, ink-soft on paper-sunk 4.87, graphite on paper 6.09, accent on paper 5.31, accent on paper-sunk 4.90, accent-deep on paper-sunk 11.13, flag on paper 6.05, flag on paper-sunk 5.58, paper on accent 5.31, paper on accent-deep 12.06. All non-disabled pairs at or above 4.5:1.
VERDICT:  PASS

## Edge cases
- Hover-only affordances must work on touch: PASS. The flag bar opens on selection with no hover; Remove is always visible; hover styles are guarded by `@media (hover: hover)`.
- Keyboard open on phone: PASS by mechanism (interactive-widget meta, scroll-margin on fields, dvh on capture). Coverage gap: no keyboard-open phone capture (see Minor above).
- No red on buttons or removal: PASS. Remove is link-colored text; Keep is the filled accent; the safe action is filled.
- Visible focus rings on every interactive control, including file inputs: PASS on the forced-state screenshots and CSS (`:has(input:focus-visible)`). Live Tab pass not run (Minor above).
- Inline confirmation, no modal: PASS.

## Notes (non-blocking)
- No live browser was run. Tab order and focus on the file input need a keyboard pass to confirm end to end.
- Phone screenshot does not show a keyboard-open state.
- The detector's em-dash hit is copy-style and Minor. It does not map to a DW item.
- Fonts are Georgia and Arial fallbacks in the sheet (Literata and Source Sans 3 not installed). Pixel rendering of the serif voice is therefore not the final face.
- Contrast figures were recomputed independently from the hex values and match the Phase 4 table for the shared pairs.

## Issues (if FAIL)
None blocking.

**Verdict: PASS (with Notes)**

DESIGN-REVIEW PASS. Report written to `.design-foundations/build/2026-12-11-letter-archive-phase-5-review-2.md`.
