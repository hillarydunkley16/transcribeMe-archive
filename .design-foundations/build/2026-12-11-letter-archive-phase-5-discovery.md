# Discovery + Design: Phase 5 - Design system

## Artifacts Found / Current State
- DESIGN.md: DNA locked above `<!-- END OF DNA -->` (line 136 at HEAD). Phase 4 appended type, palette, flag style and 28 contrast pairs below the marker. Phase 4 tokens are the **primitive tier** already (`--paper`, `--ink`, `--accent`, `--rule`, spacing, type scale). No semantic or component tier exists yet.
- JOURNEY.md: 12 page specs plus the layout wrapper, with component behaviour described in prose (confirm pair, status words, notes, share controls, capture screens).
- Fonts: Literata and Source Sans 3 are not installed. A search found only `SourceSans3-Italic.ttf` inside a macOS private framework (italic only, not redistributable) and a Source Sans Pro 2018 build in a browser extension (wrong family version). Neither used. **Renders use the Georgia / Arial fallbacks**, as in Phase 4.
- `scripts/palette.mjs` and the Phase 4 pair script are present.

## Gaps
1. No semantic aliases (`--background`, `--surface`, `--text`, `--accent-solid`) and no component tokens.
2. No component state specs (hover, pressed, disabled, error) and no focus ring definition beyond a color.
3. Carried questions: breakpoint (720 vs 768), margin-track width and wide breakpoint, how a flag clears, confirm wording, thin `--rule` margin on `--paper-sunk` (3.04:1).
4. The flags editor surface is a build dependency (per-word confidence not stored); the spec must cover both an inline editor and the fallback.
5. Phase 4's reading-size query fires at 45rem (720px). This phase settles the pair breakpoint at 48rem. See Phase 4 findings.

## Gate Status
DESIGN.md locked: yes. JOURNEY.md present: yes. Prerequisites met. Appending below the Phase 4 section only.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-5.1 | semantic aliases resolved; `--accent-solid` muted, never flag red | COVERED | Resolver script follows every `var()` chain in the assembled DESIGN.md CSS to a hex value, prints the four required aliases, asserts `--accent-solid` = `#4e6485` and that no token except the `--flag` family resolves to `#b3152b`. |
| DW-5.2 | each applicable state per component; N/A justified | COVERED | State tables in DESIGN.md (buttons, fields, flag, note, status, confirm, share, shell, capture) and every state rendered on the component sheet (forced-state classes mirror `:hover` and `:focus-visible`). |
| DW-5.3 | interactive elements >= 3:1 non-text | COVERED | Pair script non-text rows: input border, button borders (default and hover), primary fill, focus ring on each surface, error rule, note margin line, scan frame. |
| DW-5.4 | DNA section unchanged | COVERED | Exact-line diff of `git show HEAD:DESIGN.md` lines 1..136 against the working file (cmp). |
| DW-5.5 | capture variant uses shared tokens only; fewer surface treatments than laptop detail | COVERED | Lint: capture CSS defines no `--capture-*` tokens and no new color or type token; a treatment counter over the sheet's capture and detail sections (count and list printed). |
| DW-5.6 | each of 12 specs + wrapper maps to semantic tokens only | COVERED | Surface map file (13 rows) plus a lint script: every token in the map is defined in DESIGN.md and none is a raw palette name; `components.css` and the sheet CSS contain no hex, no px, no rem/em literal, only the two named breakpoints in `@media`. |
| DW-5.7 | every text/bg pair in every state passes AA | COVERED | Extended pair script (resolves tokens from DESIGN.md itself, no copied hex), pasted below; `palette.mjs` re-run for both ramps. |
**All items COVERED:** YES (7 DW-IDs in the dispatch, 7 in the table).

## Design Decisions
Doctrine applied: design-systems (extend, never replace; three tiers; alias tier isolates consumers), interaction (all states, 3:1 focus ring 2px+, inline confirm not modal, disabled explains why, label above input, validate on blur), responsive (mobile-first min-width only, content-driven breakpoints, hover queries, no hidden content, 44px targets).

1. **Tiers.** Tier 1 primitives = Phase 3 and 4 tokens (unchanged). Tier 2 semantic aliases name the role (`--background`, `--surface`, `--surface-tint`, `--text`, `--text-muted`, `--text-note`, `--accent-solid`, `--accent-solid-hover`, `--link`, `--border`, `--border-strong`, `--border-error`, `--focus`). Tier 3 component tokens (`--button-*`, `--field-*`, `--note-*`, `--flag-*`, `--status-*`, `--share-*`) point at tier 2 only. Components and page surfaces consume tiers 2 and 3, never a raw palette name. `--flag` stays as the one reserved semantic. New primitives are structural only: weights, motion duration, sizes (no new color or type size).
2. **Breakpoints (settled).** Pair breakpoint **48rem (768px)**; wide breakpoint **72rem (1152px)**; margin track **11rem**. Reasoning (content-driven, from the layout arithmetic): measured in headless Chrome with the fallback serif at 18px: at 768px the text is 441px, 54 characters per line; at 1000px it is capped by the 62ch measure at 73 characters; at 1152px the content is 1080px, scan 320, gap 24, text 536 (511px of text after the split padding, 63 characters), gap 24, track 176. Below 768 a side-by-side row would leave fewer than 45 characters, so it stays one column. 768 also matches JOURNEY screen 9 and 10, and 720 had no content reason. Media queries are min-width only and the two values are the only literals allowed in `@media` (CSS custom properties cannot be used inside media queries, so they are documented as named constants). Below 48rem everything is one column.
3. **Flag clearing (decided).** A flag clears in exactly two ways, owner only: (a) editing any character inside the flagged word, (b) pressing "Mark checked" in the flag bar that appears under the editor when a flagged word is selected (tap, click, Enter or arrow focus; no hover). Cleared words become plain ink, the count drops, and the status line says "Word checked. N uncertain words left." (role=status). Clearing autosaves with the page. Flags are not restored by the app; setting a letter to Reviewed does not require zero flags and does not clear them silently. Relatives only ever see the flags that remain. The flag bar and "Next uncertain word" are 44px targets, so a 30px inline word is never the only way to act (word targets are inline text, exempt from WCAG 2.5.8 spacing, and covered by the bar).
4. **Confirm wording unified.** One pattern: question line, then `Yes, <verb>` (secondary button) and `Keep` (primary button, focused). Verbs: `Yes, delete`, `Yes, remove`, `Yes, turn off`. Keep is the filled button so the safe action is the emphasised one; no red anywhere. Copy stays placeholder (Phase 6), the pattern is fixed here. JOURNEY screens 1 and 11 currently say "Delete and Keep" and "Turn off and Keep"; Phase 6 aligns them.
5. **Thin `--rule` margin.** The secondary-button and field hover border moves to `--border-strong` (`--ink-soft`, 4.87:1 on `--paper-sunk`), so no hover state relies on the 3.04:1 pair. The default border stays `--rule`.
6. **Disabled.** One look: `--background` fill, `--text-muted`, `--border`, `cursor: not-allowed`, no hover. The disabled primary loses its fill so it reads as inert. Because disabled secondary differs from enabled secondary by text tone only, a visible reason line is mandatory (interaction.md), and the spec requires `aria-disabled` plus the line in `aria-describedby`. WCAG exempts disabled; the pair is still computed and passes.
7. **Errors.** Field error = firm 2px `--border-error` (ink) border, a plain text label "Error:" in the message under the field (`aria-describedby`, `aria-invalid`), never red. Padding is compensated so the field does not move. Validate on blur, then on input after the first error.
8. **"Saved" fade.** JOURNEY says Saved "fades to quiet". Opacity fade would drop contrast below AA, so it steps from `--text` to `--text-muted` after about 4 seconds (color only, 150ms).
9. **Hover only inside `@media (hover: hover)`** so touch never sticks a hover state; no affordance exists only on hover (the Remove control, flag bar, share buttons are always visible). The image magnifier stays hover-only and is not needed: tap opens the full image.
10. **Keyboard on phone.** Inputs are 16px (`--text-base`) so iOS does not zoom; no `position: fixed` bars; `html { scroll-padding-block-end }` and field `scroll-margin` keep the focused field above the keyboard; heights use `dvh` not `vh`; viewport meta `interactive-widget=resizes-content`; shell padding honors `env(safe-area-inset-*)`.
11. **Capture variant.** The same `.btn`, `.msg` and tokens, with only layout modifiers (full width, `--button-height-lg`, `--text-lg` per Phase 4's role table). No new tokens. Surface treatments: ground, filled button, outlined button, error rule, hover tint (5) against the detail screen's 12 (ground, legend rule, scan frame, scan/text split, margin track, field fill and border, note margin line, flag wave, firm error rule, filled and outlined buttons, hover tint).
12. **Phase 4 findings.** No Phase 4 token value is wrong. One trigger is stale: Phase 4's `@media (min-width: 45rem)` for `--text-reading` should be `48rem`. The value is not touched here; the component sheet applies 48rem, and the appended section states that implementers use 48rem. Recommend a one-line edit to Phase 4's text after user sign-off (not a plan change: UPDATE_PLAN not needed).
13. **Tools.** `palette.mjs` for both ramps (no new palette; re-run for continuity); the sheet is built by a script that reads the token CSS out of DESIGN.md so the sheet cannot drift from the file; hand-built HTML because `prototype` produces page mocks, not a state matrix.

## Recommendation
BUILD

## Evidence (run after production)

Files: DESIGN.md (appended, Phase 5 from line 281), `.design-foundations/build/2026-12-11-letter-archive-phase-5-components.css`, `.design-foundations/build/2026-12-11-letter-archive-phase-5-surface-map.md`, `.design-foundations/build/2026-12-11-letter-archive-phase-5-component-sheet.html` (built by `.design-foundations/build/2026-12-11-letter-archive-phase-5-build-sheet.mjs` from DESIGN.md's own CSS blocks), screenshots `.design-foundations/build/2026-12-11-letter-archive-phase-5-sheet-laptop.png` (1200px) and `.design-foundations/build/2026-12-11-letter-archive-phase-5-sheet-phone.png` (390px, via a 390px iframe because headless Chrome's minimum window width is 500px).

- **Fonts:** Literata and Source Sans 3 are not installed and no redistributable local copy exists; the sheet renders with the Georgia and Arial fallbacks (self-hosted WOFF2 is still the Phase 4 plan).
- **palette.mjs:** `--seed 257.6 --chroma muted --harmony mono --scheme light` exit 0; `--seed 85 --chroma muted --harmony mono --scheme light` exit 0 (no palette change this phase, run for continuity).
- **Breakpoint measurement** (headless Chrome, fallback serif): 390 single column 17px; 720 single column; 768 pair, text 441px = 54 characters, 18px; 1000 text 598px = 73 characters (capped by the 62ch measure); 1152 wide, track column present, text 511px = 63 characters; 1280 same; no horizontal overflow at any width; smallest `.btn` height 44.0px.
- **Not verifiable here:** `:active` pressed (documented as the hover look), real touch, the on-screen keyboard, and `prefers-reduced-motion` (rule present, not exercised).

### DW-5.4 / 5.5 / 5.6 lint report
```
PASS END OF DNA marker at the same line (HEAD 136, now 136)
PASS DNA section lines 1..136 identical to HEAD (0 differing lines)
PASS Phase 4 section unchanged (0 differing lines); Phase 5 starts at line 281, appended after HEAD's last line 280
PASS surface map has 13 rows (12 page specs + wrapper = 13)
PASS all 77 tokens in the map are defined in DESIGN.md
PASS no raw palette name in the map rows
PASS no hex, px, rem, em or ch literal in the map rows
PASS components.css: no hex or color functions
PASS components.css: no px/rem/em/ch/ms literals outside @media
PASS components.css: @media min-width literals are only 48rem and 72rem
PASS components.css: no max-width media queries (mobile-first)
PASS components.css: no raw palette names
PASS components.css: every var() is defined in DESIGN.md
PASS sheet.css: no hex or color functions
PASS sheet.css: no px/rem/em/ch/ms literals outside @media
PASS sheet.css: @media min-width literals are only 48rem and 72rem
PASS sheet.css: no max-width media queries (mobile-first)
PASS sheet.css: no raw palette names
PASS sheet.css: every var() is defined in DESIGN.md
PASS components.css: no outline removal (focus rings stay)
PASS components.css: no position: fixed (keyboard on phone)
PASS components.css: the reserved red var(--flag) is never used by a component (only the Phase 4 .flag class carries it)
PASS no --capture-* tokens exist (capture uses the shared set)
PASS capture CSS references only tokens defined in the shared set
PASS Phase 5 adds no type-size or font tokens (semantic color aliases only; structural primitives are weights, motion, sizes)
  capture treatments (5): Flat ground, Filled accent button, Outlined button, Firm error rule, Hover and pressed tint
  detail treatments (12): Flat ground, Filled accent button, Outlined button, Firm error rule, Hover and pressed tint, Legend rule, Scan frame, Scan/text split, Margin track, Field fill and border, Note margin line, Flag wave
PASS capture has fewer surface treatments than the laptop detail screen (5 < 12)
PASS capture has no decorative rules, frames, notes or secondary panels

All lint checks pass
```

### DW-5.1 / 5.3 / 5.7 contrast report
```
DW-5.1 semantic aliases
  --background -> #f6f0e4
  --surface -> #fbf8f3
  --text -> #2f2e2a
  --accent-solid -> #4e6485
  tokens resolving to the flag red (#b3152b): --flag
PASS only --flag resolves to the flag red; --accent-solid is muted
  --accent-solid channel spread 55 (muted < 60): PASS

Pairs (text 4.5:1, non-text 3:1)
PASS  text --text on --background: 11.98:1 (target 4.5:1)  [#2f2e2a on #f6f0e4]
PASS  text --text on --surface: 12.83:1 (target 4.5:1)  [#2f2e2a on #fbf8f3]
PASS  text --text on --surface-tint: 11.05:1 (target 4.5:1)  [#2f2e2a on #efe7d6]
PASS  text --text-muted on --background: 5.28:1 (target 4.5:1)  [#66635c on #f6f0e4]
PASS  text --text-muted on --surface: 5.66:1 (target 4.5:1)  [#66635c on #fbf8f3]
PASS  text --text-muted on --surface-tint: 4.87:1 (target 4.5:1)  [#66635c on #efe7d6]
PASS  text --link on --background: 5.31:1 (target 4.5:1)  [#4e6485 on #f6f0e4]
PASS  text --link on --surface: 5.69:1 (target 4.5:1)  [#4e6485 on #fbf8f3]
PASS  text --link on --surface-tint: 4.90:1 (target 4.5:1)  [#4e6485 on #efe7d6]
PASS  text --link-hover on --background: 12.06:1 (target 4.5:1)  [#232e3f on #f6f0e4]
PASS  text --link-hover on --surface: 12.92:1 (target 4.5:1)  [#232e3f on #fbf8f3]
PASS  text --link-hover on --surface-tint: 11.13:1 (target 4.5:1)  [#232e3f on #efe7d6]
PASS  note text --text-note on --background: 6.09:1 (target 4.5:1)  [#575a60 on #f6f0e4]
PASS  note text --text-note on --surface-tint: 5.62:1 (target 4.5:1)  [#575a60 on #efe7d6]
PASS  note attribution --note-meta on --background: 5.28:1 (target 4.5:1)  [#66635c on #f6f0e4]
PASS  note text --note-fg on --background: 6.09:1 (target 4.5:1)  [#575a60 on #f6f0e4]
PASS  button primary default/focus: 5.31:1 (target 4.5:1)  [#f6f0e4 on #4e6485]
PASS  button primary hover/pressed: 12.06:1 (target 4.5:1)  [#f6f0e4 on #232e3f]
PASS  button secondary default/focus: 11.98:1 (target 4.5:1)  [#2f2e2a on #f6f0e4]
PASS  button secondary hover/pressed: 11.05:1 (target 4.5:1)  [#2f2e2a on #efe7d6]
PASS  button text default/focus: 5.31:1 (target 4.5:1)  [#4e6485 on #f6f0e4]
PASS  button text hover/pressed: 11.13:1 (target 4.5:1)  [#232e3f on #efe7d6]
PASS  button disabled (exempt, informational): 5.28:1 (target 4.5:1)  [#66635c on #f6f0e4]
PASS  field text, default/hover/focus/error: 12.83:1 (target 4.5:1)  [#2f2e2a on #fbf8f3]
PASS  field placeholder: 5.66:1 (target 4.5:1)  [#66635c on #fbf8f3]
PASS  field label, hint, error message on page: 11.98:1 (target 4.5:1)  [#2f2e2a on #f6f0e4]
PASS  field hint on page: 5.28:1 (target 4.5:1)  [#66635c on #f6f0e4]
PASS  field disabled (exempt, informational): 4.87:1 (target 4.5:1)  [#66635c on #efe7d6]
PASS  flag word on --background (static, editor, hover/selected): 6.05:1 (target 4.5:1)  [#b3152b on #f6f0e4]
PASS  flag word on --surface (static, editor, hover/selected): 6.48:1 (target 4.5:1)  [#b3152b on #fbf8f3]
PASS  flag word on --surface-tint (static, editor, hover/selected): 5.58:1 (target 4.5:1)  [#b3152b on #efe7d6]
PASS  status --status-draft on --background: 6.09:1 (target 4.5:1)  [#575a60 on #f6f0e4]
PASS  status --status-reviewed on --background: 5.31:1 (target 4.5:1)  [#4e6485 on #f6f0e4]
PASS  status --status-saving on --background: 5.28:1 (target 4.5:1)  [#66635c on #f6f0e4]
PASS  status --status-saved on --background: 11.98:1 (target 4.5:1)  [#2f2e2a on #f6f0e4]
PASS  status --status-quiet on --background: 5.28:1 (target 4.5:1)  [#66635c on #f6f0e4]
PASS  status --status-failed on --background: 11.98:1 (target 4.5:1)  [#2f2e2a on #f6f0e4]
PASS  status --status-draft on --surface (under editor): 6.53:1 (target 4.5:1)  [#575a60 on #fbf8f3]
PASS  status --status-saving on --surface: 5.66:1 (target 4.5:1)  [#66635c on #fbf8f3]
PASS  search match --text on --surface-tint: 11.05:1 (target 4.5:1)  [#2f2e2a on #efe7d6]
PASS  NT secondary button border vs page: 3.30:1 (target 3:1)  [#8c8374 on #f6f0e4]
PASS  NT secondary hover border vs hover fill: 4.87:1 (target 3:1)  [#66635c on #efe7d6]
PASS  NT secondary hover border vs page: 5.28:1 (target 3:1)  [#66635c on #f6f0e4]
PASS  NT primary fill vs page: 5.31:1 (target 3:1)  [#4e6485 on #f6f0e4]
PASS  NT primary hover fill vs page: 12.06:1 (target 3:1)  [#232e3f on #f6f0e4]
PASS  NT field border vs field fill: 3.53:1 (target 3:1)  [#8c8374 on #fbf8f3]
PASS  NT field border vs page: 3.30:1 (target 3:1)  [#8c8374 on #f6f0e4]
PASS  NT field hover border vs field fill: 5.66:1 (target 3:1)  [#66635c on #fbf8f3]
PASS  NT field hover border vs page: 5.28:1 (target 3:1)  [#66635c on #f6f0e4]
PASS  NT field error border vs field fill: 12.83:1 (target 3:1)  [#2f2e2a on #fbf8f3]
PASS  NT field error border vs page: 11.98:1 (target 3:1)  [#2f2e2a on #f6f0e4]
PASS  NT error/failed rule vs page: 11.98:1 (target 3:1)  [#2f2e2a on #f6f0e4]
PASS  NT disabled field border vs disabled fill (exempt): 3.04:1 (target 3:1)  [#8c8374 on #efe7d6]
PASS  NT focus ring vs --background: 12.06:1 (target 3:1)  [#232e3f on #f6f0e4]
PASS  NT focus ring vs --surface: 12.92:1 (target 3:1)  [#232e3f on #fbf8f3]
PASS  NT focus ring vs --surface-tint: 11.13:1 (target 3:1)  [#232e3f on #efe7d6]
PASS  NT flag ring vs --background: 12.06:1 (target 3:1)  [#232e3f on #f6f0e4]
PASS  NT flag ring vs --surface: 12.92:1 (target 3:1)  [#232e3f on #fbf8f3]
PASS  NT flag ring vs --surface-tint: 11.13:1 (target 3:1)  [#232e3f on #efe7d6]
PASS  NT flag wavy underline vs --background: 6.05:1 (target 3:1)  [#b3152b on #f6f0e4]
PASS  NT flag wavy underline vs --surface: 6.48:1 (target 3:1)  [#b3152b on #fbf8f3]
PASS  NT flag wavy underline vs --surface-tint: 5.58:1 (target 3:1)  [#b3152b on #efe7d6]
PASS  NT note margin line vs page: 3.30:1 (target 3:1)  [#8c8374 on #f6f0e4]
PASS  NT legend and split rule vs page: 3.30:1 (target 3:1)  [#8c8374 on #f6f0e4]
PASS  NT scan frame vs white scan: 3.74:1 (target 3:1)  [#8c8374 on #ffffff]
PASS  NT scan frame vs dark brown scan: 3.66:1 (target 3:1)  [#8c8374 on #3b2a1e]
PASS  NT scan frame vs page: 3.30:1 (target 3:1)  [#8c8374 on #f6f0e4]

All 67 pairs and the alias checks pass
```

## Findings carried forward
- Phase 4's `@media (min-width: 45rem)` reading-size trigger should be 48rem; DESIGN.md Phase 5 states the supersession. No token value is wrong, so no UPDATE_PLAN.
- Scan frame plus the 24px-away split hairline reads as a double rule at 1200px; check in the mock whether the split should sit against the frame.
- Disabled secondary differs from enabled secondary by text tone only (WCAG-exempt); the mandatory reason line carries the meaning.
- JOURNEY screens 1 and 11 say "Delete / Keep" and "Turn off / Keep"; Phase 6 aligns them to "Yes, <verb>" / Keep.
- Per-word flags still depend on confidence data the app does not store (build dependency).

## Status: DONE
