# Discovery + Design: Phase 3 - Design DNA and lock

## Artifacts Found / Current State
- DESIGN.md: absent. This phase creates it (status proposed, awaiting user confirmation).
- JOURNEY.md: Job, Journey, IA, Flows F1-F4, Page specs for 12 screens + wrapper (Phases 1-2, review PASS). Its Conventions already fix the red rule in prose ("Red. Used only for uncertain words... Every flagged word also carries a wavy underline") and the bare shared layout.
- Brief and plan: user-fixed feel (restrained old well-kept book, not a scrapbook), references (Seward, Transkribus: calm layout, muted colors), serif/sans role split, flat warm cream with no texture, red only for uncertain words with a wavy underline, muted actions with confirmation.
- Wireframe mock (layout reference only) in `.design-foundations/mock/`.
- Composition dealer run: `dealer.mjs --project letter-archive --date 2026-12-11 --pin family=editorial-minimalism --pin chroma=muted --used .design-foundations/used-dna.json` (exit 0). Ledger written to `.design-foundations/used-dna.json`.

## Gaps
1. No DESIGN.md, no spacing, radius or rule system. The app uses Bootstrap defaults (rounded cards, 0.375rem radius, shadows on some components).
2. Two breakpoints appear in JOURNEY.md (about 720px in Conventions, 768px in the bare layout and screen 9). Not a DNA item; carried to Phase 5, which sets the value. DESIGN.md names it as an open question.
3. Notes use "a thin left rule". A thick colored one-side border on a rounded box is an ai-tells Detail Tell, so the rule style must pin it down (hairline, rule color, no fill, no radius).
4. Cream + serif sits next to the cream+serif+terracotta escape-hatch cluster. The guard is that no terracotta, brick or rust accent exists; the only warm saturated color is the semantic flag red.

## Gate Status
- DESIGN.md: does not exist; this phase produces it. It is not locked by this phase. Lock needs user confirmation via the orchestrator (DW-3.1).
- JOURNEY.md: present with page specs (the Design-stage gate is met).
- Prerequisites met (Phase 2 committed).

## Pins (from the plan Constraints and the user-confirmed assumptions; non-interactive dispatch, so no new questions)
- `chroma=muted`: taste pin 1 (muted palette, red the only exception).
- `family=editorial-minimalism`: user-confirmed choices pick this family's documented position on every axis it covers: warm paper ground (flat cream), near-black ink, one muted accent, serif reading type, rules and hairlines in place of cards, almost no motion. Archetype derivation agrees (below). A pinned family rides all five hands; disciplines, hues and signatures were dealt.
- Not pinned, so dealt: discipline, hue, signature. Hue is recorded as a Phase 4 input only (no hex in this phase).

## Archetype
- Primary **Sage** (truth, understanding): the app's job is an honest reading of a letter. It shows what the software was unsure of and says plainly whether the owner has checked it. Visual gravity: muted palette, serif, no decoration.
- Secondary **Caregiver**, affecting one dimension only: warmth of the ground and the tone of the notes (a family keeping something safe). It adds no rounded forms and no soft color.
- Editorial Minimalism is a primary family for Sage. Content pressure (long-form reading) also points to Editorial Minimalism.

## Diverge: the five dealt hands, with critique
Grounding pairs are disjoint (ten references). Structural inversion: hand 3 (strict center) against hands 1 and 5 (asymmetric two-track).

| # | Name | Grounding | Discipline (variance) | Hue | Signature | Critique verdict |
|---|------|-----------|----------------------|-----|-----------|------------------|
| 1 | Folio Split | Seward archive's image-beside-text page + a museum object label's quiet caption rank | Split Stage (6) | amber 67.6 | rubber-stamp status marks in margins | Strongest: the split is the kept side-by-side layout, and two grounds (scan against paper) handle varying scan tones. Weakest: the stamp signature reads as scrapbook, which the user ruled out, and stamps add marks with no job. Amber sits next to the terracotta cluster. Tells: cream+serif+warm accent cluster risk (Medium). |
| 2 | Broadside Press | a newspaper broadside's display type + a printer's type-specimen sheet | Editorial Spread (7) | cyan 205 | box-drawing borders | Strongest: clear hierarchy. Weakest: oversized display type breaks "calm, restrained", and box-drawing reads as a terminal. Cyan on a muted page is close to the AI dashboard hue. Tells: mono or technical shorthand risk; display-led hero. Not fit for the register. |
| 3 | Chapel Center | a hymnal title page + a gallery wall label | Monolith Center (1) | pink 342 | one diagonal per view | Strongest: very calm. Weakest: a strict central axis fights the side-by-side layout and the left-aligned reading column. The diagonal has no job in a letter reader. Tells: "everything centered" (Medium). Not fit. |
| 4 | Ruled Ledger | Transkribus Sites' flat muted chrome + a Swiss railway timetable's grid metering | Swiss Modular (3) | lime 120 | visible baseline ruler | Strongest: works on the index table, forms and capture screen. Weakest: the visible baseline ruler is a technical device, at odds with an old book. Lime fails the green guard (no content cue). Tells: none on structure; hue guard fails. |
| 5 | Kept Margins | a 19th-century letter-book's ruled pages with marginal folios + an Ordnance Survey map frame's legend titles | Marginalia (5) | blue 257.6 | headings interrupt their top rule like a map-frame legend | Strongest: "the margin is working space, not padding" is the old-book page. Section headings on a broken hairline are quiet, have a job (they mark page and section boundaries) and need no extra color. The narrow margin track drops away on phone, so the capture screen stays plain. Weakest: the three-track laptop row (margin, scan, text) needs width; the margin must be optional below a wide breakpoint. It must not hold notes, which the user placed after the last page. Tells: none found (scan below). |

Distinctiveness check for hand 5: the nearest generic cluster is "cream + serif editorial blog". It moves away from that through the dealt Marginalia track, the legend-rule headings, a cool ink-blue seed instead of a warm accent, and zero radius with no shadows. With the logo removed, the broken-rule headings and folio margin are recognizable.

## Converge
Recommendation: **hand 5, Kept Margins**, taken whole with no edits to the hand. Reasons:
- It serves every screen. Hand 1's split describes only screens 2 and 9.
- Its dealt signature fits the restrained register without a swap. Hand 1 would need a signature swap, which is the user's to make, not the model's.
- A blue-black ink seed keeps the flag red as the only warm, saturated color on the page. An amber or brick accent would compete with it.

Runner-up for the user: hand 1, Folio Split, if they prefer the split line as the identity. It needs a signature swap; the stamp signature conflicts with "not a scrapbook". Presented in the report to the orchestrator; a rejected hand is re-dealt with `--reroll 1`, never edited.

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-3.1 | DESIGN.md locked (token block present + user-confirmed) | COVERED (ready to lock, pending user confirmation) | Token-applied evidence: DESIGN.md token block parses as CSS with spacing, radius and rule tokens only (no hex, no font names, checked by grep). The tokens are wired into a probe `.html` `:root` and used by a specimen. `Status: proposed, awaiting user confirmation`. The user confirmation is obtained by the orchestrator. |
| DW-3.2 | DESIGN.md states the red-only-for-uncertain-words rule | COVERED | DESIGN.md `## The reserved red` states the rule, its non-color cue, the full never-list, and the one permitted legend exception. Grep evidence. |
| DW-3.3 | DNA checked against the ai-tells list with no hits | COVERED | A manual pass over every Detection Checklist item, Checkable Signature and Fable 5 fingerprint item, recorded as a table in DESIGN.md. Plus `detect.mjs` on the token probe `.html` and on the DESIGN.md prose (token block stripped so `--token` names are not counted as dashes): 0 findings expected. |
**All items COVERED:** YES (3 DW-IDs in the dispatch, 3 in the table). Contrast: N/A this phase (no palette values; Phase 4 runs palette.mjs).

## Design Decisions
- **Spacing:** a 2:3 (1.5) progression from 1rem, the classical book-page ratio (the Van de Graaf / 2:3 page canon). Steps: 0.25, 0.5, 0.75, 1, 1.5, 2.25, 3.375, 5 rem. Tight steps inside groups, large steps between them (foundations Principle 3; ai-tells "same spacing everywhere"). Differs from the Tailwind and shadcn 4px-linear defaults.
- **Radius:** 0 everywhere a book has corners (pages, scans, notes, rules, sections). 2px only on controls (inputs, buttons), so touch targets do not look sharp-edged. No pills. Differs from shadcn `--radius: 0.5rem`.
- **Rules:** solid only. 1px hairline for structure (section legends, split between scan and text, table rows, the note margin line). 2px firm rule only for error states and the focus ring (JOURNEY "errors use a plain text label and a heavier rule"). No shadows anywhere, so depth comes from rules and space (flat surface, user pin).
- **Red:** stated as a rule with a never-list. No hex (Phase 4).
- **Type:** roles only. A book serif for letter content and headings; a quiet sans for interface, forms, labels, apparatus and the whole capture screen. No font names (Phase 4).
- **Surface:** flat, slightly warm cream, no texture, no gradient, no paper image. Scans are never tinted or filtered. They sit flat on the ground inside a hairline frame, so a white scan and a brown scan both read as objects on the page.
- **Capture screen:** structure register only, with no signature, no margin track and no decorative rules. It shares the ground, ink, spacing and radius tokens.
- **Motion:** state-only, short opacity changes, nothing enters or moves on scroll. Reduced motion removes all transitions.
- No existing tool replaces this work. palette.mjs is Phase 4; the prototype skill is for the later mock line. `dealer.mjs` and `detect.mjs` are used as above.

## Recommendation
BUILD
