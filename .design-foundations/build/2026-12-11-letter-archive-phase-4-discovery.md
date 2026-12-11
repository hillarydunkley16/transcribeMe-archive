# Discovery + Design: Phase 4 - Type and color

## Artifacts Found / Current State
- DESIGN.md: locked (Phase 3). DNA above `<!-- END OF DNA -->` (line 136). Spacing, radius and rule-width tokens exist; the rule *color*, focus color, all fonts, sizes and colors are deferred to this phase by name ("the Phase 4 rule token", "Phase 4 sets the values").
- JOURNEY.md: page specs for 12 screens. Note text is 15px (screen 10), attribution 13px.
- App currently uses Bootstrap defaults (`static/index.css`); the app's templates are not touched by this phase.
- Phase 3 token probe html exists; no type or palette artifacts yet.

## Gaps
1. No fonts, type scale, line heights or color tokens exist.
2. The Phase 3 spec says the rule color must read against both a white and a dark-brown scan. That needs one mid-tone rule, not a light hairline.
3. `palette.mjs` neutrals for the blue seed (hue 257.6) are cool grays (`#fcfdfd`...). The DNA says warm cream ground and warm near-black ink. The generator's warm run (hue 85, same muted chroma) gives the paper and ink. The accent comes from the 257.6 run, so the seed stays the blue-black ink.
4. The wavy underline must hold up when a paragraph has many flags (adjacent flagged words, neighbouring lines).
5. Fonts are not installed here, so the mock renders with the fallback stack. Said plainly in the report.

## Gate Status
DESIGN.md locked: yes (Status line, user-confirmed 2026-12-11). JOURNEY.md present. Prerequisites met. Phase 4 appends below the marker only.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-4.1 | contrast recorded for every text/background pair, all AA | COVERED | `palette.mjs` runs for seed 257.6 muted (accent) and seed 85 muted (paper, ink): exit 0, reports pasted. Plus `.design-foundations/build/2026-12-11-letter-archive-phase-4-contrast.mjs`, same WCAG 2.x formula, over every project text/bg pair and the rule against white and brown scans; exits non-zero on any fail. |
| DW-4.2 | red 4.5:1 on paper; underline distinguishable without color | COVERED | Contrast script row for flag on paper, paper-sunk and paper-lift. Mock rendered a second time in grayscale (`#gray`): the wavy underline still reads, and differs from the solid link underline. |
| DW-4.3 | `--text-xs` to `--text-4xl` | COVERED | Token block in DESIGN.md; grep; the mock `:root` uses the same values. |
| DW-4.4 | transcription 17-18px at phone, leading >= 1.5; note >= 14, attribution >= 13 | COVERED | Computed style read in the render (headless Chrome `--dump-dom` with a script that writes computed sizes into the DOM) at 390px and at 1200px. |
| DW-4.5 | 10+ flags legible, underline distinct, no collision between lines | COVERED | Mock with 14 flags (two adjacent pairs and one run of three), screenshots at 1200 and 390 plus a zoom crop; geometry check on underline reach vs next-line ascent. |
| DW-4.6 | DNA section unchanged | COVERED | `diff <(git show HEAD:DESIGN.md) DESIGN.md` shows added lines only, and a byte compare of lines 1-136. |
**All items COVERED:** YES (6 DW-IDs in the dispatch, 6 in the table).

## Design Decisions
**Fonts (typography ch.3, appendix A).**
- Serif: **Literata** (SIL OFL, Google Fonts / fontsource). Designed for long on-screen reading (Google Play Books), sturdy vertical stress and a large x-height, so it does not suffer the Garamond-on-screen problem the doctrine flags. It has a real italic, which the notes need (no faux italic). Fallback: Georgia (the doctrine's screen serif), then "Iowan Old Style", "Times New Roman", serif.
- Sans: **Source Sans 3** (SIL OFL). Humanist, like Literata's structure, so the pair is harmony and not the uncanny middle. Fallback: "Helvetica Neue", Arial, sans-serif. Arial is the doctrine's readable screen sans; `system-ui` is not used (ai-tells row stays clear). Not Inter, Roboto, Open Sans or Space Grotesk.
- Two families only, no monospace. Real weights only (variable files), no faux bold or italic.
- Loading: self-host WOFF2 (latin subset) under `static/fonts/`, `@font-face` with `font-display: swap`, preload the roman serif. Self-hosting avoids a third-party request from a relative's phone to a font CDN. If self-hosting is not wanted, a Google Fonts `<link>` for the same two families works but is a third-party call. (This phase does not touch app files; Phase 6 or the build lists the wiring.)

**Scale.** Nine tokens, hand-set for screen, about 1.2 apart above base: 13, 15, 16, 17, 18, 22, 26, 32, 40px, in rem. Floor of 13px meets the attribution minimum; 15px is the note text.
- `--text-reading` is the transcription token: 17px on phone (`--text-md`), 18px from 45rem (`--text-lg`). Line height 1.65.
- Ragged right, no justification, paragraph gap `--space-4`, measure about 62ch.

**Palette.** Seed hue 257.6 (muted blue-black ink) for the accent; warm paper and ink from the same generator at hue 85 and the same muted chroma, so the ground stays warm without a hand-picked cream.
- Paper `#f6f0e4`, paper-sunk `#efe7d6` (hover tint), paper-lift `#fbf8f3` (fields). One flat ground, all from the generator's warm accent steps 2-4.
- Ink `#2f2e2a` (near-black, warm), ink-soft `#66635c`, note-graphite `#575a60` (cool pencil, hand-tuned and checked), link/accent `#4e6485`, accent-deep `#232e3f` (hover, focus ring).
- Rule `#8c8374`: one mid-tone for frame, legends, split, input borders and note margin line. 3.30:1 on paper, 3.74:1 on a white scan, 3.66:1 on a dark brown scan, so the frame reads on both sides of the line. `--rule-faint` `#d5cdbd` is decorative (table row separators only; not used for frames or inputs).
- Status tokens are text colors from the same family (draft = graphite, reviewed = link blue, saving = ink-soft), always with a text label. No green, amber or red status.
- Flag red `#b3152b`: crimson, cool-leaning, with no orange component, so it stays away from brick, rust and terracotta (all orange-leaning). 6.05:1 on paper. It is the only warm, high-chroma value in the palette; the accent blue is low chroma.
- Flag style: red text plus a 1.5px wavy underline in the same red, offset 0.28em so it sits below descenders, `text-decoration-skip-ink: none`, each flagged word its own span so the space between neighbours is not underlined. Links use a solid 1px underline in the accent, so wavy and straight differ by shape.

**Tools:** `palette.mjs` for the ramps and its contrast report; my pair script uses the same WCAG formula for the project's own pairs. Mock hand-built for the fidelity needed (scan placeholders, grayscale hash), since `prototype` is for page specs and this phase's mock is a type and color probe.

## Recommendation
BUILD

## Evidence (run after production)

### DW-4.1 palette.mjs reports (exit 0 both)
```
/* Contrast report (WCAG 2.x)
   PASS  [light] neutral-11 on neutral-2: 5.68:1 (target 4.5:1)
   PASS  [light] neutral-12 on neutral-2: 12.91:1 (target 7:1)
   PASS  [light] neutral-12 on neutral-3: 12:1 (target 4.5:1)
   PASS  [light] accent-11 on neutral-2: 5.68:1 (target 4.5:1)
   PASS  [light] accent-11 on accent-2: 5.68:1 (target 4.5:1)
   PASS  [light] accent-on-solid on accent-9: 4.91:1 (target 4.5:1)
*/
exit 0 (seed 257.6, accent)
/* Contrast report (WCAG 2.x)
   PASS  [light] neutral-11 on neutral-2: 5.68:1 (target 4.5:1)
   PASS  [light] neutral-12 on neutral-2: 12.91:1 (target 7:1)
   PASS  [light] neutral-12 on neutral-3: 12:1 (target 4.5:1)
   PASS  [light] accent-11 on neutral-2: 5.69:1 (target 4.5:1)
   PASS  [light] accent-11 on accent-2: 5.69:1 (target 4.5:1)
   PASS  [light] accent-on-solid on accent-9: 9.68:1 (target 4.5:1)
*/
exit 0 (seed 85, paper and ink)
```

Project pair matrix (`2026-12-11-letter-archive-phase-4-contrast.mjs`, full text-token x surface-token matrix, exit 0):
```
PASS  --ink on --paper: 11.98:1 (target 4.5:1)  [#2f2e2a on #f6f0e4]
PASS  --ink on --paper-sunk: 11.05:1 (target 4.5:1)  [#2f2e2a on #efe7d6]
PASS  --ink on --paper-lift: 12.83:1 (target 4.5:1)  [#2f2e2a on #fbf8f3]
PASS  --ink-soft on --paper: 5.28:1 (target 4.5:1)  [#66635c on #f6f0e4]
PASS  --ink-soft on --paper-sunk: 4.87:1 (target 4.5:1)  [#66635c on #efe7d6]
PASS  --ink-soft on --paper-lift: 5.66:1 (target 4.5:1)  [#66635c on #fbf8f3]
PASS  --note-graphite on --paper: 6.09:1 (target 4.5:1)  [#575a60 on #f6f0e4]
PASS  --note-graphite on --paper-sunk: 5.62:1 (target 4.5:1)  [#575a60 on #efe7d6]
PASS  --note-graphite on --paper-lift: 6.53:1 (target 4.5:1)  [#575a60 on #fbf8f3]
PASS  --accent on --paper: 5.31:1 (target 4.5:1)  [#4e6485 on #f6f0e4]
PASS  --accent on --paper-sunk: 4.90:1 (target 4.5:1)  [#4e6485 on #efe7d6]
PASS  --accent on --paper-lift: 5.69:1 (target 4.5:1)  [#4e6485 on #fbf8f3]
PASS  --accent-deep on --paper: 12.06:1 (target 4.5:1)  [#232e3f on #f6f0e4]
PASS  --accent-deep on --paper-sunk: 11.13:1 (target 4.5:1)  [#232e3f on #efe7d6]
PASS  --accent-deep on --paper-lift: 12.92:1 (target 4.5:1)  [#232e3f on #fbf8f3]
PASS  --flag on --paper: 6.05:1 (target 4.5:1)  [#b3152b on #f6f0e4]
PASS  --flag on --paper-sunk: 5.58:1 (target 4.5:1)  [#b3152b on #efe7d6]
PASS  --flag on --paper-lift: 6.48:1 (target 4.5:1)  [#b3152b on #fbf8f3]
PASS  --on-accent (paper) on --accent (primary button fill): 5.31:1 (target 4.5:1)  [#f6f0e4 on #4e6485]
PASS  --on-accent (paper) on --accent-deep (button hover): 12.06:1 (target 4.5:1)  [#f6f0e4 on #232e3f]
PASS  --rule vs --paper (frame, legend, split): 3.30:1 (target 3:1)  [#8c8374 on #f6f0e4]
PASS  --rule vs --paper-lift (input border): 3.53:1 (target 3:1)  [#8c8374 on #fbf8f3]
PASS  --rule vs --paper-sunk (control border on hover): 3.04:1 (target 3:1)  [#8c8374 on #efe7d6]
PASS  --rule vs white scan (frame edge): 3.74:1 (target 3:1)  [#8c8374 on #ffffff]
PASS  --rule vs dark-brown scan (frame edge): 3.66:1 (target 3:1)  [#8c8374 on #3b2a1e]
PASS  --focus-ring (--accent-deep) vs --paper: 12.06:1 (target 3:1)  [#232e3f on #f6f0e4]
PASS  --focus-ring vs --paper-lift: 12.92:1 (target 3:1)  [#232e3f on #fbf8f3]
PASS  --flag wavy underline vs --paper (non-text): 6.05:1 (target 3:1)  [#b3152b on #f6f0e4]

All 28 pairs pass
```

### DW-4.2 / 4.5 render evidence
- `2026-12-11-letter-archive-phase-4-flagged-paragraph.html` with screenshots (headless Chrome): `...flagged-paragraph.png` (1200px), `...-phone.png` (500px, the headless minimum width; below the 720px breakpoint so the phone rules apply), `...-gray.png` (grayscale: wavy underline still reads, and differs from the solid link underline), `...-zoom.png` (2x crop).
- 25 flagged words: 15 in one paragraph on the white-scan page (includes "Mrs. Pettibone", two flags on consecutive lines), 10 on the brown-scan page including a run of four neighbours ("please do not fret"), each its own wave.
- Visual check: waves sit below descenders, do not touch the next line's ascenders (line pitch about 30px at 18px/1.65; wave bottom about 8px below baseline, next-line ascent about 13px above its baseline), neighbours read as separate waves, hairline frame and left rule read against both the white and the dark brown scan.
- Fonts not installed here: the render uses the fallback stack (Georgia, Arial). Literata and Source Sans 3 metrics are close (large x-height) but the screenshot is not in them.

### DW-4.4 computed styles (script writes them into the DOM, read with `--dump-dom`)
- width 500: `transcription=17px leading=1.65 note=15px attribution=13px flags=25`
- width 1200: `transcription=18px leading=1.65 note=15px attribution=13px flags=25`

### DW-4.6
`diff <(git show HEAD:DESIGN.md) DESIGN.md`: only additions (`136a137,257`, 0 removed lines); `head -136 DESIGN.md` is byte-identical to `git show HEAD:DESIGN.md`.
