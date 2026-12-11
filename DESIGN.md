# Design: Kept Margins
**Date:** 2026-12-11 · **Status:** locked (user-confirmed 2026-12-11)
**Archetype:** Sage, with Caregiver warmth in one dimension (the ground and the notes) · **Register:** calm structure · expressive at: the letter page, the notes section (both low amplitude)
**Grounding:** a 19th-century letter-book's ruled pages with marginal folios + an Ordnance Survey map frame's legend titles
**DNA:** Editorial Minimalism + interface type voice from Swiss / International (the sans role: one family, strict scale, flush-left) · **Dominant axis:** composition
**Composition:** Marginalia (dealer hand 5 of 5: family editorial-minimalism, discipline marginalia, variance 5, seed `letter-archive|2026-12-11|0|pin:chroma=muted,family=editorial-minimalism`, ledger `.design-foundations/used-dna.json`)
**Pins:** family = editorial-minimalism and chroma = muted (from the user's confirmed choices and taste pins). Dealt hue blue 257.6 (muted) is a Phase 4 input, not a value.

Constraints:
- Muted palette. The only exception is the red uncertain-word flag; no other saturated or bright accents.
- Calm layout with generous space and a clear hierarchy.

> Phase 4 appends type and color below the DNA. Phase 5 appends token tiers and components. Once this file is locked, nothing above the line `<!-- END OF DNA -->` changes without the user editing it first.

## Direction
A restrained, old, well-kept book. The letters are the subject, and the interface reads like the ruled apparatus of a letter-book: page folios, quiet section titles on a hairline, generous margins. It serves one owner who captures and corrects transcriptions, and relatives who arrive from a link to read and leave a note. The collision fits because a letter-book is the real object this archive replaces, and a map frame's legend gives each section a calm title without a box around it. It is not a scrapbook: no stamps, tape, torn edges, paper textures or handwriting fonts.

## Signature move
**Legend headings.** Each section heading sits on a full-width 1px hairline, and the rule breaks around the heading text like a legend on a map frame. The rule starts with a short stub on the left (`--space-5`), then a gap (`--space-3`), the heading text, another gap (`--space-3`), and the rule runs on to the right edge. Flush-left, never centered. Used for section-level headings only: each page of a letter ("Page 2 of 5"), "Notes", and the main heading of each owner screen's sections (library, details sections, upload review, share link). Not used on the capture screen (7, 8), on form labels, or more than once per section. The paper ground shows through the gap. There is no background box and no fill.

## Expressive moments
- **The letter page (screens 2 and 9).** The dial goes up slightly: the scan sits beside the transcription in serif reading type, with the legend heading as folio and the widest margins in the app. Nothing animates.
- **The notes section (screen 10).** Notes read like pencil notes in a margin: muted italic serif, name and date beneath in small sans, a 1px hairline on the left in the rule color, and nothing else (no card, fill, radius or color).
- Everything else holds the structure register: library, forms, login, register, apology, share controls, bad-link page, and the whole capture flow.

## Composition (Marginalia)
- **Two tracks on wide screens.** A primary column (the reading content) and a narrow active margin. The margin is working space: it holds short apparatus such as a page's autosave status, a page's flag count (owner only), "Open page larger", dates and the "Shared" marker. It never holds notes (they come after the last page, by the user's decision), primary actions or anything a relative needs in order to understand the page.
- **On letter pages,** each page is one row: the scan and the transcription side by side (the kept layout), with the margin beside them on wide screens. A 1px hairline separates scan from text.
- **Below the wide breakpoint,** the margin track folds away: its items move inline as a small sans line above the block they describe. Nothing is removed, only moved (JOURNEY Conventions). On phone everything is one column.
- **Asymmetric and flush-left.** Reading text is left-aligned. Nothing is centered except the capture screen's narrow column on laptop (JOURNEY screen 7).
- **No cards.** Grouping comes from space and hairlines. Nothing sits inside a box with a border, shadow and radius, and nothing is nested.
- **Scans of varying paper tone.** A scan is shown as-is, never tinted, filtered, duotoned or blended. It sits flat on the ground inside a 1px hairline frame with radius 0 and no shadow, so a bright white scan and a dark brown scan both read as an object placed on the page. The frame belongs to the scan; the text column has none.
- **The capture screen (7, 8)** uses the same ground, ink, spacing and radius tokens with nothing else: one sans column, no legend headings, no margin track, no decorative rules, actions at the end of the content within thumb reach.

## Type roles (names and scale in Phase 4)
- **Serif (book voice):** letter transcriptions, letter and section headings, note text. The serif carries the heirloom feel and appears only where reading happens.
- **Sans (interface voice):** navigation, buttons, form labels and inputs, status lines, margin apparatus, note attribution, table headers and cells in the library, and every word on the capture screen. One quiet family, a strict scale, flush-left.
- Rule: a word is serif if it belongs to a letter or names a section of one; otherwise it is sans. There is no third family and no monospace.

## Surface
- One flat, slightly warm cream ground for every screen, including the bare shared layout and the capture screen, with no texture, grain, gradient, paper image or vignette.
- Ink text, near-black and slightly warm, never pure black on pure white.
- One muted accent (from the dealt blue-black ink seed) for links and the primary action. Phase 4 sets the values; the accent stays muted.
- No shadows, glows, blur or translucency. Depth comes only from rules and space.

## The reserved red
**Rule: the flag red marks uncertain words in a transcription, and nothing else.**
- Every flagged word carries the red **and** a wavy underline, so the flag reads without color. The underline is the cue; the red reinforces it.
- It applies the same way for the owner (screen 2) and relatives (screen 9), and at any density, from one flag to dozens. There is no banner, badge or summary in red.
- Permitted exception: the one-line key on the shared view (screen 9) may show the flag treatment on its sample word, because the sample *is* an uncertain-word flag.
- **Never red:** buttons, links, focus rings, errors and error rules, Delete, Remove, Turn off, confirmation prompts, the flag count, the "Next uncertain word" button, search highlights, status lines, the "Shared" marker, icons, the brand, hover or selected states, borders, and backgrounds.
- Destructive actions stay muted and go through the inline confirm (Remove / Keep, Turn off / Keep, Delete / Keep), with Keep focused. Errors use a plain text label and the 2px firm rule in ink.
- The red must stay distinct from brick, rust and terracotta, and no other saturated or bright hue may appear anywhere (Constraints). Phase 4 sets its value and checks it at 4.5:1 on the cream.

## Space, shape, rules

```css
:root {
  /* Spacing: 2:3 progression from 1rem (the book-page ratio).
     Tight steps (1-3) inside a group, large steps (6-8) between groups. */
  --space-1: 0.25rem;   /*  4px  hairline gaps, icon-to-label */
  --space-2: 0.5rem;    /*  8px  label to field, name to date */
  --space-3: 0.75rem;   /* 12px  legend gap, inline control gaps */
  --space-4: 1rem;      /* 16px  base: paragraph gap, field to field */
  --space-5: 1.5rem;    /* 24px  legend stub, block padding */
  --space-6: 2.25rem;   /* 36px  between groups inside a section */
  --space-7: 3.375rem;  /* 54px  between sections, between letter pages */
  --space-8: 5rem;      /* 80px  page top and bottom margins on wide screens */

  /* Radius: book corners are square. */
  --radius-none: 0;      /* pages, scans, notes, sections, rules, tables */
  --radius-control: 2px; /* inputs, buttons, the focus ring; nothing else */

  /* Rules: solid only. Color comes from the Phase 4 rule token. */
  --rule-style: solid;
  --rule-hair: 1px;      /* legends, scan frame, scan/text split, table rows, note margin line */
  --rule-firm: 2px;      /* error state and focus ring only */
  --focus-offset: 2px;
}
```

- No shadow tokens exist, on purpose. If a component seems to need one, it needs a rule or more space.
- The 720px / 768px breakpoint difference in JOURNEY.md is settled in Phase 5, along with the width of the margin track and the wide breakpoint at which it appears.

## Motion
- State changes only: hover and pressed tints, focus, the "Saving... / Saved" status, the inline confirm swap. Opacity or color only, 150ms, ease-out.
- Nothing enters, slides, scales or reveals on scroll, and there is no bounce or ambient motion.
- `prefers-reduced-motion: reduce` removes every transition.

## Never (this DNA's tells at risk)
- No terracotta, brick, rust or amber accent: that would complete the cream+serif+terracotta cluster.
- No second accent hue, and no red outside the reserved-red rule.
- No cards, nested boxes or shadows. Notes are not boxes with a thick colored left border: their rule is a 1px hairline in the rule color, with no fill and no radius.
- No paper texture, stamps, tape, torn edges, script or handwriting fonts (scrapbook).
- No centered reading text and no centered legend headings.
- No uppercase letter-spaced eyebrow labels above headings.
- No monospace, not even for dates or tokens.
- No zero-padded decorative section numbers. "Page 2 of 5" is a real folio, not decoration.
- No dark mode by default.

## AI-tells check (DW-3.3)
Checked against `references/visual/ai-tells.md` (Last reviewed 2026-07): the detection checklist, the checkable signatures and the Fable 5 fingerprint. Result: **no hits.**

| Tell | Status | Why |
|------|--------|-----|
| Inter / Roboto / Open Sans / system-ui primary; Space Grotesk | Clear | No font named in this phase. Phase 4 must keep this row clear. |
| Monospace as technical shorthand | Clear | Monospace is banned (Never). |
| Icon tile above every heading | Clear | Headings are legend headings on a rule. There are no icons. |
| All text centered / no asymmetry | Clear | Flush-left, two-track asymmetric composition. |
| Cyan or teal on dark; neon on dark; dark-default glow | Clear | The ground is light cream, the accent seed is a muted blue-black, and nothing glows. |
| Purple-to-blue gradient; purple-indigo-violet triplet | Clear | The palette has no gradients and no purple. |
| Gray text on colored backgrounds | Clear | One cream ground. Ink is tinted to it (Phase 4). |
| Pure #000 / #fff throughout | Clear | Warm near-black ink on cream (Surface). |
| Gradient text | Clear | No gradients. |
| Everything in cards; nested cards (Fable 5 top tell) | Clear | No cards. Grouping by space and hairlines. |
| Identical icon + heading + text card grid | Clear | No card grid exists in any page spec. |
| Big-number metric hero | Clear | None. The flag count is a plain sans line. |
| Same spacing everywhere | Clear | 2:3 progression, tight within groups, large between. |
| Glassmorphism, blur, glow borders | Clear | No translucency or blur. |
| Rounded box with a thick colored border on one side | Clear | The note rule is a 1px hairline in the rule color, with no box, fill or radius. |
| Decorative sparklines | Clear | No charts (data-viz stage dropped). |
| Identical drop shadows; uniform 0.1-opacity shadow | Clear | No shadows at all. |
| Bounce or elastic easing; everything fades in from below; hover on everything | Clear | State-only motion, no entrances. Hover only on controls. |
| Unmodified Tailwind / shadcn tokens | Clear | Radius 0 / 2px (not 0.5rem). Spacing 2:3 progression (not 4px-linear). There is no shadow scale. |
| Cream + serif + terracotta cluster | Clear | Cream and serif are present, but there is no terracotta or warm accent. The accent seed is a cool blue-black ink, and the only saturated color is the semantic flag red, kept distinct from brick and rust. |
| Dark + acid-green or vermilion cluster | Clear | Light ground. The red is not an accent or brand color. |
| Copy tells (em-dash overuse, buzzwords, aphoristic cadence, "X theater", decorative numbering, generic hero template) | Clear | Checked on this file with `detect.mjs`. There is no hero or marketing copy in any page spec. |
| Hero eyebrow chip | Clear | No eyebrow labels (Never). |
| No stated direction ("clean and modern") | Clear | Direction: "restrained old letter-book". Signature: legend headings. |

## Open questions
- Breakpoints: 720px vs 768px, and the wide breakpoint for the margin track (Phase 5).
- How a flag clears once the owner confirms a word (Phase 5 component spec).
- Flags depend on per-word confidence data the app does not store yet (build dependency, not design).

<!-- END OF DNA -->

# Phase 4: Type and color
**Date:** 2026-12-11 · Appended below the DNA. Phase 5 appends token tiers and components below this section.

## Fonts
- **Serif (book voice): Literata** (SIL OFL). Built for long on-screen reading, with a large x-height and a real italic (notes use it; no faux italic). Weights used: 400, 600; italic 400.
- **Sans (interface voice): Source Sans 3** (SIL OFL). Humanist like Literata, so the pair is harmony, not the uncanny middle. Weights used: 400, 600.
- Two families, no monospace, real weights only. Not Inter, Roboto, Open Sans, system-ui or Space Grotesk.
- **Loading:** self-host WOFF2 (latin subset, variable files) in `static/fonts/`, declared with `@font-face` and `font-display: swap`, with the roman serif preloaded. Self-hosting means a relative's phone makes no request to a font CDN. A Google Fonts `<link>` for the same two families is the fallback if self-hosting is not wanted.
- **Fallbacks** are chosen for similar structure: Georgia (the screen-tuned serif) and Arial.

## Type and color tokens

```css
:root {
  /* Families */
  --font-serif: "Literata", Georgia, "Iowan Old Style", "Times New Roman", serif;
  --font-sans: "Source Sans 3", "Helvetica Neue", Arial, sans-serif;

  /* Scale: hand-set for screen, about 1.2 apart above base. rem, so it follows the user's setting. */
  --text-xs: 0.8125rem;   /* 13px  margin apparatus, note attribution (floor) */
  --text-sm: 0.9375rem;   /* 15px  note text, status lines, table cells */
  --text-base: 1rem;      /* 16px  forms, buttons, navigation, capture screen text */
  --text-md: 1.0625rem;   /* 17px  transcription on phone */
  --text-lg: 1.125rem;    /* 18px  transcription on wide screens */
  --text-xl: 1.375rem;    /* 22px  legend headings */
  --text-2xl: 1.625rem;   /* 26px  screen headings on phone, capture "Sent" */
  --text-3xl: 2rem;       /* 32px  letter title on phone */
  --text-4xl: 2.5rem;     /* 40px  letter title on wide screens */

  --text-reading: var(--text-md);  /* the transcription token; 17px on phone */

  /* Line height */
  --leading-reading: 1.65;  /* transcription: room for the flag underline */
  --leading-note: 1.5;
  --leading-ui: 1.45;
  --leading-heading: 1.25;
  --measure-reading: 62ch;

  /* Ground and ink (flat, warm; seed hue 257.6 for the accent, hue 85 for paper and ink, both muted) */
  --paper: #f6f0e4;        /* the ground, every screen */
  --paper-sunk: #efe7d6;   /* hover and pressed tint on controls */
  --paper-lift: #fbf8f3;   /* form fields */
  --ink: #2f2e2a;          /* body, headings, transcription */
  --ink-soft: #66635c;     /* status lines, margin apparatus, attribution, placeholder */
  --note-graphite: #575a60; /* note text, like pencil */
  --accent: #4e6485;       /* links, primary action fill, "reviewed" */
  --accent-deep: #232e3f;  /* hover, focus ring */
  --on-accent: var(--paper);

  /* Rules: one mid-tone so a frame reads against a white scan and a dark brown scan */
  --rule: #8c8374;         /* frame, legends, scan/text split, input border, note margin line */
  --rule-faint: #d5cdbd;   /* table row separators only; decorative, never a frame or input border */
  --focus-ring: var(--accent-deep);

  /* Status (text color, always with a text label; never red) */
  --status-draft: var(--note-graphite);
  --status-reviewed: var(--accent);
  --status-saving: var(--ink-soft);

  /* The reserved red (see "The reserved red" above) */
  --flag: #b3152b;
  --flag-thickness: 1.5px;
  --flag-offset: 0.28em;
}
@media (min-width: 48rem) { :root { --text-reading: var(--text-lg); } } /* 768px; settled in Phase 5 (was 45rem) */
```

## Type roles

| Role | Family | Token | Notes |
|------|--------|-------|-------|
| Transcription | serif 400 | `--text-reading` (17px phone, 18px wide), leading 1.65 | ragged right, no justification, paragraph gap `--space-4`, max `--measure-reading` |
| Letter title | serif 600 | `--text-3xl` phone, `--text-4xl` wide, leading 1.25 | flush-left |
| Legend heading | serif 600 | `--text-xl` | sits on the legend rule; no uppercase |
| Screen heading (owner screens) | serif 600 | `--text-2xl` | |
| Note text | serif italic 400, `--note-graphite` | `--text-sm` (15px), leading 1.5 | minimum 14px |
| Note attribution (name, date) | sans 400, `--ink-soft` | `--text-xs` (13px) | minimum 13px |
| Margin apparatus, status lines | sans 400, `--ink-soft` | `--text-xs` or `--text-sm` | |
| Table cells; table headers | sans 400; sans 600 | `--text-sm` | headers not uppercase |
| Navigation, forms, buttons | sans 400 / 600 | `--text-base` | |
| Capture screen | sans | `--text-base` body, `--text-lg` buttons, `--text-2xl` message | one column |

## Color roles
- **Ground:** `--paper`, flat, one tone on every screen. Cream is warm but low in chroma, so it sits quietly beside a white scan and a brown one.
- **Accent:** `--accent` (muted blue-black ink) for links, the primary button fill (text `--on-accent`) and the "reviewed" status. Hover moves to `--accent-deep`. Links carry a solid 1px underline; wavy is reserved for flags.
- **Neutrals:** `--ink`, `--ink-soft`, `--note-graphite`. Status is a text label in a quiet color, never a fill and never red. Errors are a plain text label with the 2px `--rule-firm` in `--ink`.
- **Destructive actions** use `--ink` text on `--paper`, no red, through the inline confirm.
- **The only warm, saturated value is `--flag`.** It is a cool-leaning crimson with no orange in it, kept clear of brick, rust and terracotta.

## The flag style

```css
.flag {
  color: var(--flag);
  text-decoration-line: underline;
  text-decoration-style: wavy;
  text-decoration-color: var(--flag);
  text-decoration-thickness: var(--flag-thickness);
  text-underline-offset: var(--flag-offset);
  text-decoration-skip-ink: none;
}
```
- Each flagged word is its own element. The space between two neighbours is outside both, so two flags read as two waves and the count stays honest.
- The underline is the cue, the red reinforces it: it reads in grayscale and for color-blind readers, and the straight underline on links keeps the two apart by shape.
- At 1.65 leading and a 0.28em offset the wave clears descenders and the next line's ascenders, so a paragraph with many flags (tested at 14) does not collide.
- No weight change, background, border or icon on a flag.

## Contrast (WCAG 2.x, text 4.5:1, rule and focus 3:1)
Generated ramps: `node palette.mjs --seed 257.6 --chroma muted --harmony mono --scheme light` (accent) and `--seed 85` (paper and ink), both exit 0. Project pairs: `.design-foundations/build/2026-12-11-letter-archive-phase-4-contrast.mjs` (28 pairs, all pass).

| Pair (every text token on every surface it is used on; rule and focus are non-text) | Ratio | Target |
|------|-------|-------|
| --ink on --paper | 11.98 | 4.5 |
| --ink on --paper-sunk | 11.05 | 4.5 |
| --ink on --paper-lift | 12.83 | 4.5 |
| --ink-soft on --paper | 5.28 | 4.5 |
| --ink-soft on --paper-sunk | 4.87 | 4.5 |
| --ink-soft on --paper-lift | 5.66 | 4.5 |
| --note-graphite on --paper | 6.09 | 4.5 |
| --note-graphite on --paper-sunk | 5.62 | 4.5 |
| --note-graphite on --paper-lift | 6.53 | 4.5 |
| --accent on --paper | 5.31 | 4.5 |
| --accent on --paper-sunk | 4.90 | 4.5 |
| --accent on --paper-lift | 5.69 | 4.5 |
| --accent-deep on --paper | 12.06 | 4.5 |
| --accent-deep on --paper-sunk | 11.13 | 4.5 |
| --accent-deep on --paper-lift | 12.92 | 4.5 |
| --flag on --paper | 6.05 | 4.5 |
| --flag on --paper-sunk | 5.58 | 4.5 |
| --flag on --paper-lift | 6.48 | 4.5 |
| --on-accent (paper) on --accent (primary button fill) | 5.31 | 4.5 |
| --on-accent (paper) on --accent-deep (button hover) | 12.06 | 4.5 |
| --rule vs --paper (frame, legend, split) | 3.30 | 3 |
| --rule vs --paper-lift (input border) | 3.53 | 3 |
| --rule vs --paper-sunk (control border on hover) | 3.04 | 3 |
| --rule vs white scan (frame edge) | 3.74 | 3 |
| --rule vs dark-brown scan (frame edge) | 3.66 | 3 |
| --focus-ring (--accent-deep) vs --paper | 12.06 | 3 |
| --focus-ring vs --paper-lift | 12.92 | 3 |
| --flag wavy underline vs --paper (non-text) | 6.05 | 3 |

Status tokens are aliases (`--status-draft` = `--note-graphite`, `--status-reviewed` = `--accent`, `--status-saving` = `--ink-soft`), so their rows are the ones above.

# Phase 5: Design system
**Date:** 2026-12-11 · Appended below Phase 4. Tier 1 (primitives) is Phase 3 and 4 above and is not edited. This section adds tier 2 (semantic), the few new structural primitives, tier 3 (component), and the component specs.
Component CSS: `.design-foundations/build/2026-12-11-letter-archive-phase-5-components.css`. Token-to-surface map: `.design-foundations/build/2026-12-11-letter-archive-phase-5-surface-map.md`. Component sheet: `.design-foundations/build/2026-12-11-letter-archive-phase-5-component-sheet.html`.

## Tiers (design-systems: extend, never replace)
- **Tier 1, primitives:** `--paper`, `--ink`, `--accent`, `--rule`, spacing, type scale, etc. (Phases 3 and 4). Never used directly by a component or a page.
- **Tier 2, semantic:** the role a value plays. Consumers read these.
- **Tier 3, component:** scope-specific values that point at tier 2 only. Restyling a component means editing tier 3.
- `--flag` (with `--flag-thickness`, `--flag-offset`) is the one reserved semantic and stays as Phase 4 defined it. No alias, component token or state other than a flagged word may resolve to it.

## Breakpoints and layout (settles the Phase 3 and 4 open questions)
| Name | Value | What changes | Why this value |
|---|---|---|---|
| base | 0 up | One column, margin items inline above their block, 17px reading | Mobile-first. Nothing removed, only stacked. |
| **pair** | **48rem (768px)** | Scan beside transcription (scan `clamp(--size-scan-min, 32%, --size-scan)`), 18px reading, split hairline, wider shell padding | Measured in headless Chrome (fallback serif, 18px): at 768px the text is 441px, about 54 characters per line; at 720px it would be single column anyway because the scan needs 14rem plus a 45-character column. This is the first width where an image and a readable column fit side by side. 720px had no content reason and JOURNEY screens 9 and 10 already said 768. |
| **wide** | **72rem (1152px)** | Margin track (`--size-track`, 11rem) appears as a third column | At 1152 the content is 1080px: scan 320, gap 24, text 536 (511px of text after the split padding, about 63 characters measured), gap 24, track 176. Below this, adding the track would push the text under 50 characters. |

- Min-width queries only. The two values above are the only literals allowed in `@media` (custom properties cannot be used there). `@media (hover: hover)` guards every hover style.
- Phase 4's reading-size query was 45rem; it now reads 48rem so reading size and the side-by-side layout change together (value `--text-lg` unchanged).
- No `position: fixed` bars. Heights use `dvh`. Viewport meta `width=device-width, initial-scale=1, interactive-widget=resizes-content`. Shell padding honors `env(safe-area-inset-left/right/bottom)`.

## Token tiers

```css
:root {
  /* New structural primitives (no new color, no new type size) */
  --weight-regular: 400;
  --weight-strong: 600;
  --motion-state: 150ms;
  --motion-ease: ease-out;
  --size-touch: 2.75rem;      /* 44px: every interactive target */
  --size-scan: 20rem;         /* scan column, max */
  --size-scan-min: 14rem;     /* scan column, min */
  --size-track: 11rem;        /* the margin track, wide only */
  --size-form: 28rem;         /* narrow column: forms, login, capture */
  --size-page: 72rem;         /* shell max width, padding included (= the wide breakpoint) */
  --size-editor-min: 12rem;   /* transcription editor min height */
  --size-scan-share: 32%;     /* scan column share of the row, between --size-scan-min and --size-scan */
  --size-viewport: 100dvh;    /* capture screen min height (dynamic, keyboard-safe) */
  --ratio-scan: 3 / 4;        /* reserved scan frame ratio (and sheet stand-ins) */

  /* Tier 2: semantic aliases (roles, not values) */
  --background: var(--paper);
  --surface: var(--paper-lift);          /* form fields, read-only link field */
  --surface-tint: var(--paper-sunk);     /* hover, pressed, search match */
  --text: var(--ink);
  --text-muted: var(--ink-soft);
  --text-note: var(--note-graphite);
  --accent-solid: var(--accent);         /* primary fill. Muted blue-black ink; never the flag red */
  --accent-solid-hover: var(--accent-deep);
  --on-accent-solid: var(--on-accent);
  --link: var(--accent);
  --link-hover: var(--accent-deep);
  --border: var(--rule);                 /* frame, legend, input, button, note line */
  --border-strong: var(--ink-soft);      /* hover border (keeps hover off the 3.04:1 pair) */
  --border-faint: var(--rule-faint);     /* table row separators only */
  --border-error: var(--ink);            /* with --rule-firm; never red */
  --focus: var(--focus-ring);

  /* Tier 3: component tokens */
  --button-height: var(--size-touch);
  --button-height-lg: calc(var(--size-touch) + var(--space-3));
  --button-pad-x: var(--space-5);
  --button-radius: var(--radius-control);
  --button-primary-bg: var(--accent-solid);
  --button-primary-fg: var(--on-accent-solid);
  --button-primary-border: var(--accent-solid);
  --button-primary-bg-hover: var(--accent-solid-hover);
  --button-primary-border-hover: var(--accent-solid-hover);
  --button-secondary-bg: var(--background);
  --button-secondary-fg: var(--text);
  --button-secondary-border: var(--border);
  --button-secondary-bg-hover: var(--surface-tint);
  --button-secondary-border-hover: var(--border-strong);
  --button-text-fg: var(--link);
  --button-text-fg-hover: var(--link-hover);
  --button-text-bg-hover: var(--surface-tint);
  --button-disabled-bg: var(--background);
  --button-disabled-fg: var(--text-muted);
  --button-disabled-border: var(--border);

  --field-bg: var(--surface);
  --field-fg: var(--text);
  --field-border: var(--border);
  --field-border-hover: var(--border-strong);
  --field-border-error: var(--border-error);
  --field-placeholder: var(--text-muted);
  --field-disabled-bg: var(--surface-tint);
  --field-disabled-fg: var(--text-muted);

  --flag-bg-hover: var(--surface-tint);
  --flag-ring: var(--focus);

  --note-rule: var(--border);
  --note-fg: var(--text-note);
  --note-meta: var(--text-muted);

  --status-saved: var(--text);           /* "Saved", for about 4s, then --status-quiet */
  --status-quiet: var(--text-muted);
  --status-failed: var(--text);          /* with the firm ink rule */

  --confirm-gap: var(--space-3);
  --share-gap: var(--space-4);
  --shell-pad-x: var(--space-4);
}
@media (min-width: 48rem) { :root { --shell-pad-x: var(--space-5); } }
@media (min-width: 72rem) { :root { --shell-pad-x: var(--space-6); } }
```

Resolved (DW-5.1): `--background` #f6f0e4 · `--surface` #fbf8f3 · `--text` #2f2e2a · `--accent-solid` #4e6485 (muted blue-black ink; the only red in the system is `--flag` #b3152b, and the resolver script fails if anything else resolves to it).

## Component specs
Shared rules: focus is `outline: var(--rule-firm) solid var(--focus)` with `outline-offset: var(--focus-offset)` on `:focus-visible` for every interactive element (3:1 or better on every surface, see contrast table). Hover styles only inside `@media (hover: hover)`. Pressed (`:active`) uses the hover look. State changes: color only, `--motion-state` `--motion-ease`; none under `prefers-reduced-motion: reduce`. Every target is `--size-touch` (44px) tall except inline words (see flagged word).

### Buttons (`.btn`, variants `--primary`, `--secondary`, `--text`)
| State | Primary | Secondary | Text (Remove, Turn off link, Not you?) |
|---|---|---|---|
| default | fill `--button-primary-bg`, text `--button-primary-fg`, weight strong | fill `--button-secondary-bg`, text `--button-secondary-fg`, 1px `--button-secondary-border` | no fill, text `--button-text-fg`, solid underline |
| hover | fill and border `--button-primary-bg-hover` | fill `--button-secondary-bg-hover`, border `--button-secondary-border-hover` | fill `--button-text-bg-hover`, text `--button-text-fg-hover` |
| focus | 2px `--focus` ring, 2px offset | same | same |
| pressed | as hover | as hover | as hover |
| disabled | `--button-disabled-*`: no fill, muted text, `--button-disabled-border`, `cursor: not-allowed`, no hover; always with a visible reason line and `aria-disabled` | same | same |
| loading | Label swaps to a verb-ing word ("Adding", "Creating", "Uploading"), disabled look, `aria-busy`. No spinner. | n/a: secondary buttons never start a long action | n/a: instant actions |
- **File button (`.btn.file-btn`, capture camera and upload file pickers):** a label styled as a secondary button around a real `<input type=file>` that is visually hidden (`.sr-only`: opacity 0, 4px box, never `display: none` or `hidden`), so it stays in the tab order and carries the button role for assistive tech (native file-input semantics, name from the label text). States: default = secondary default; hover = secondary hover; **focus** = the 2px `--focus` ring on the label when the input has `:focus-visible` (`.file-btn:has(input:focus-visible)`); pressed = hover look; disabled = input `disabled` plus label `aria-disabled="true"` and the disabled look with a reason line. Space or Enter on the focused input opens the picker.
- No button is ever red; destructive actions are secondary or text buttons behind the inline confirm.

### Form fields (`.field` wrapping `.field__label`, `.input` / `.select` / `.textarea`, `.field__hint`, `.field__error`)
Label always visible above the field (never a placeholder alone); placeholder is `--field-placeholder` and for format hints only. 16px text (`--text-base`) so phone browsers do not zoom. Covers: username, password, sender, recipient, date, tags, status select, note textarea, name field, details fields, search.
| State | Spec |
|---|---|
| default | fill `--field-bg`, 1px `--field-border`, `--radius-control`, text `--field-fg` |
| hover | border `--field-border-hover` (pointer only) |
| focus | 2px `--focus` ring, 2px offset; the border stays |
| disabled | fill `--field-disabled-bg`, text `--field-disabled-fg`, `cursor: not-allowed`; reason in `.field__hint` |
| error | border becomes `--rule-firm` in `--field-border-error` (padding compensated, no shift); message under the field starts with the plain label "Error:" and is linked by `aria-describedby`, field has `aria-invalid`; validate on blur, then on input; focus moves to the first invalid field on submit |
| read-only | as default; selects all on focus (share link) |
- **Transcription editor (`.textarea--reading`):** serif `--text-reading`, `--leading-reading`, min height `--size-editor-min`, same states. It needs a visible border (it is a control); the shared view's transcription is plain text with no border. Placeholder "Not transcribed yet" reads as "not yet", never as an error. Inline flags inside the editor use the flagged-word component; if the editor cannot show them, fall back to JOURNEY's "Words to check" list.
- Phone: full width. Keyboard open: the focused field scrolls into view above the keyboard (scroll padding), no fixed bars. Enter in the note box adds a line; Enter in the name field moves to the note box.

### Flagged word (`.flag`; owner editor adds `.flag--owner`)
| State | Relative (screen 9), static | Owner (screen 2), in the editor |
|---|---|---|
| default | Phase 4 flag style: `--flag` text and wavy underline. Key sentence shows one sample once. | same |
| hover | n/a: static text, no interaction for relatives | fill `--flag-bg-hover` (pointer only; adds nothing the bar does not give) |
| focus / selected | n/a: not focusable | 2px `--flag-ring`, 1px offset; the flag bar opens under the editor |
| pressed | n/a | as selected |
| cleared | n/a: relatives see only remaining flags | plain `--text`; count drops; status "Word checked. N uncertain words left." |
| disabled | n/a: a flag is information, not a control | n/a |
- **Clearing rule:** a flag clears when the owner edits the word, or presses "Mark checked" in the flag bar. Nothing else clears it; Reviewed does not.
- **Flag bar (`.flag-bar`):** appears under the editor when a flagged word is selected: the word, a secondary button "Mark checked", and "Next uncertain word". Always visible when needed, 44px targets, no hover. This is what makes flags usable on touch, where an inline word is below 44px.

### Note with attribution (`.note`)
Text `.note__text` serif italic `--text-sm`, `--note-fg`; `.note__meta` sans `--text-xs`, `--note-meta`, name then date; the container has only a 1px `--note-rule` left rule, no fill, radius, border box or color accent.
| State | Spec |
|---|---|
| default | as above |
| hover / pressed | n/a: a note is text, not a control |
| focus | n/a for the note; its Remove control carries its own focus ring |
| owner (details) | `.note__actions` holds a Remove text button, always visible, 44px |
| remove confirm | the Remove control is replaced in place by the inline confirm (below) |
| removed | the note disappears, status "Note removed", focus moves to the Notes heading |
| remove failed | note returns with `.msg--error`: "Error: couldn't remove this note. Try again." |
| empty list | "No notes yet." in `--text-muted`, a quiet invitation to add one |

### Status line (`.status`, one modifier per value)
Sans, always a text label. Never a fill, never red.
| Value | Where | Color token | Weight / extras |
|---|---|---|---|
| Draft ("Transcribed by software; not yet checked" for relatives) | index, details, screen 9 | `--status-draft` | regular |
| Reviewed ("Checked by the owner") | index, details, screen 9 | `--status-reviewed` | strong |
| Not transcribed yet | screen 9, index snippet | `--status-saving` (muted) | regular |
| Saving | under each editor, Update details | `--status-saving` | regular |
| Saved | under each editor | `--status-saved` for about 4s, then `--status-quiet` | color step only |
| Not saved (failed) | under each editor, Update details, note post | `--status-failed`, label "Not saved", 2px `--border-error` rule on the start edge | role=alert, stays visible |
| Shared / Not shared | details, index, share page | `--status-saving` (muted) | regular |
| Copied, Note added, Word checked | role=status, announced | `--status-saved` | text only |
- Hover, focus, pressed: n/a, a status line is not interactive.

### Inline confirm (`.confirm`): Remove / Keep, Turn off / Keep, Delete / Keep
One pattern, no modal and no browser dialog. The trigger (text button) is replaced in place by: a question (`.confirm__q`, `--text`), then `Yes, <verb>` (secondary) and `Keep` (primary). Focus goes to Keep; Escape or Keep restores the trigger and its focus; the action button runs the action. Wording is final (Phase 6, see JOURNEY.md); the pattern is fixed (`Yes, delete`, `Yes, remove`, `Yes, turn off`). Never red: the safe action is the filled one.
| State | Spec |
|---|---|
| trigger | text button, link color |
| confirming | question and two buttons replace the trigger; both 44px; stack on phone, one row from the pair breakpoint |
| working | action button disabled and reads "Removing" / "Turning off" / "Deleting" |
| failed | trigger returns with `.msg--error` |
| hover / focus / pressed / disabled | inherit the button states |
- Needs JavaScript, like the other owner tools. Without it the plain form posts and the server asks again on a page; the spec does not change.

### Share-link controls (`.share`, screen 11)
Link in a read-only field (field states), `Copy link` (secondary), `Share` (secondary, hidden unless the device supports it), created date (muted), `Turn off link` (text button into the inline confirm), set apart by `--space-6`. Phone: all full width; pair and up: field and Copy on one row.
| State | Spec |
|---|---|
| not shared | sentence and primary `Create link` |
| no pages | `Create link` disabled with the reason line |
| creating | button disabled "Creating" |
| shared | field, Copy link, Share, date, Turn off link |
| copied | button text becomes "Copied" for about 3s, role=status |
| copy failed | field selected; line "Couldn't copy automatically. The link is selected, so you can copy it by hand." |
| turn off confirm | inline confirm |
| turned off | "The link is turned off." plus primary `Create a new link` |
| error | `.msg--error` above the buttons |
| hover / focus / disabled | button and field states |

### Shared-view layout shell (`.shell`, the bare layout)
No nav, footer, flash or login prompt. `.shell`: max `--size-page`, flush-left, padding `--shell-pad-x` (and `env()` safe areas), top padding `--space-6` (phone) and `--space-8` (wide). Content in order: heading, explanatory line, status line, "N pages" and Jump to notes, key, page rows, notes. Each page row (`.page-row`): legend heading, margin items (`.page-row__track`), scan (`.scan`), transcription (`.page-row__text`).
| State | Spec |
|---|---|
| phone | one column; track items inline above the block, small sans |
| pair (48rem) | scan beside text; split hairline on the text column; track inline above the row |
| wide (72rem) | track becomes a third column (`--size-track`) |
| image failed | alt text plus a visible line with the same words under the frame, in `--text-muted`; transcription stays |
| bad link (12) and server error | same shell, text only, generous top space |
| hover / focus | only the scan link (focus ring) and Jump to notes; the magnifier is hover-only and optional (tap opens the image) |
| loading, empty | image reserves its height (aspect ratio); "This letter has no pages yet." in `--text-muted` |
- The owner wrapper (`.nav`, flash) uses the same tokens: brand sans strong, links 44px, current page = strong weight plus visually hidden "(current page)"; flash line has no fill, errors use `.msg--error` (firm ink rule and plain label).

### Capture variant (screens 7 and 8, `.capture`)
The plainer variant of the same system: only shared tokens, no `--capture-*` tokens, no new color or type. One sans column (`--size-form`, centered from the pair breakpoint), `--space-5` rhythm, buttons full width at `--button-height-lg` with `--text-lg`, message heading `--text-2xl` (Phase 4 role table). **No** legend heading, scan frame, split rule, margin track, note line, field panel, secondary panel or decorative rule. Its states: camera (`.file-btn`, secondary, large; default, focus, disabled as above), Send (primary, large; disabled with count line "No photos yet."), sending (disabled "Sending N photos", role=status), error (`.msg--error` above the form), message screens (heading and one paragraph, no controls).
- Surface treatments, capture vs laptop detail (DW-5.5): capture uses 5 (flat ground, filled button, outlined button, firm error rule, hover/pressed tint); the laptop detail screen uses 12 (adds legend rule, scan frame, scan/text split, margin track, field fill and border, note margin line, flag wave).

## Contrast (Phase 5)
Every text and non-text pair in every state, resolved from this file by `.design-foundations/build/2026-12-11-letter-archive-phase-5-contrast.mjs` (exit 0; report in the Phase 5 discovery file). New in Phase 5: `--border-strong` hover borders, ring on tint, flag on tint, text button on tint, search match, error rule.
