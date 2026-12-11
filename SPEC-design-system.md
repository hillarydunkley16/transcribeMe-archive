# Spec: design-system

Module of `SPEC-letter-archive.md`. Depends on no other module. `owner-ui-refresh`, `uncertain-words` and `share-links` depend on it.

Source of truth for every value, state and word of copy: `DESIGN.md` (locked) and `JOURNEY.md`. This spec does not restate them. It says what gets built from them, where it goes, and how we know it matches.

## Objective

Turn the locked "Kept Margins" design into shipped, reusable files, **without changing any page the owner uses today**:

1. Design tokens as CSS (`tokens.css`).
2. Font stacks that use the fonts already on the reader's device (Georgia for letters and headings, Arial for the interface). No font files are added.
3. The component CSS (buttons, fields, flagged word, note, status line, inline confirm, share controls, shell, capture variant).
4. The **bare shell** template (no nav, footer, flash or Bootstrap) that `share-links` and the phone pages will use.
5. The inline-confirm behavior as a small script (progressive enhancement).
6. A component sheet that loads the shipped CSS, so a person can see every state in a browser.

**Users:** later modules and the people building them. Relatives and the owner see this only through those modules.

**Done looks like:** a blank page built on the shell, using the shipped CSS and fonts, matches the component sheet at phone and laptop widths, passes the contrast and lint checks, and makes no request to any other site.

### Decisions and assumptions (correct me now)

| # | Decision |
|---|---|
| 1 | **No existing page changes in this module.** `layout.html` keeps loading Bootstrap and `index.css`. The new CSS is loaded only by the new shell. Bootstrap and the new `.btn` and `.form-*` names would collide if both loaded together, so `owner-ui-refresh` swaps the owner layout over and removes Bootstrap in one step. |
| 2 | CSS comes from the approved build files: tokens from `DESIGN.md` (Phases 4 and 5) and components from `.design-foundations/build/2026-12-11-letter-archive-phase-5-components.css`. They are copied into `static/css/` and then owned there. The `.design-foundations/` folder stays as the record. |
| 3 | **Default fonts only (owner's choice).** `--font-serif` and `--font-sans` keep the design's fallback stacks, so Georgia and Arial are what renders. Literata and Source Sans 3 are not added. No font files, no `@font-face`, no preload, no font request of any kind. If wanted later, only `tokens.css` and a new `fonts.css` change. |
| 4 | The shell is `templates/shell.html`. It has `<meta name="robots" content="noindex">`, the viewport meta from `DESIGN.md` (`interactive-widget=resizes-content`), and blocks for title, heading and main. It sets `Referrer-Policy: no-referrer` through the routes that use it (the shared link is a credential in the URL). |
| 5 | The inline-confirm script is generic: it reads `data-confirm-*` attributes and works on any form. Without JavaScript the plain form posts. What the server then does without JavaScript is the job of the module that owns the route. |
| 6 | The red `--flag` token is used by `.flag` rules only. A test enforces it. |
| 7 | Sharing and copy-to-clipboard behavior are not here. They belong to `share-links`. |

## Tech Stack

Plain CSS with custom properties, no preprocessor and no build step. Jinja templates (existing). Vanilla JS for the confirm script. Node 18+ only for the existing design check scripts (contrast, lint) and the one JS test runner (`node --test`). No new Python packages.

## Commands

```
Test all:   .venv/bin/python -m pytest tests/ -v
Test one:   .venv/bin/python -m pytest tests/test_design_assets.py -v
JS tests:   node --test tests/js/
Contrast:   node .design-foundations/build/2026-12-11-letter-archive-phase-5-contrast.mjs     # must exit 0
Lint:       node .design-foundations/build/2026-12-11-letter-archive-phase-5-lint.mjs
Run app:    .venv/bin/flask --app app run --debug
View sheet: open docs/component-sheet.html in a browser (loads ../static/css/*.css)
```

If those `.mjs` files read paths that differ from the layout below, fix the paths in the same task. Do not weaken the checks.

## Project Structure

```
static/css/tokens.css        → all custom properties: primitives, semantic aliases, structural, component tiers
static/css/components.css    → every component, written against tokens only (no literal colors or sizes)
static/confirm.js            → inline confirm behavior
templates/shell.html         → the bare layout: head, CSS links, skip link, <main>
docs/component-sheet.html    → every component and state, loading the real CSS
tests/test_design_assets.py  → file, shell and CSS rule checks
tests/js/confirm.test.mjs    → confirm behavior (pure functions, no browser)
```

`static/index.css` and `templates/layout.html` are not touched.

## Code Style

Components read semantic and component tokens, never primitives and never literals. One real example, taken from `DESIGN.md`'s flag style:

```css
.flag {
  color: var(--flag);
  text-decoration-line: underline;
  text-decoration-style: wavy;
  text-decoration-color: var(--flag);
  text-decoration-thickness: var(--flag-thickness);
  text-decoration-skip-ink: none;
  text-underline-offset: var(--flag-offset);
}
```

Rules: `min-width` media queries only, and only the two literals `48rem` and `72rem`. Hover styles only inside `@media (hover: hover)`. Every interactive element gets the shared `:focus-visible` ring. Targets are at least `--size-touch`. No `position: fixed`. Class names follow the BEM-like names in `DESIGN.md` (`.note__meta`, `.btn--primary`).

## Testing Strategy

- **pytest, file and rule checks** (`tests/test_design_assets.py`): `shell.html` renders through a test route with no `<nav>`, no footer, no Bootstrap link, `noindex` present; no `http(s)://` URL in the shell, `components.css` or `tokens.css` (nothing loads from another site); `--flag` and its `--flag-*` companions appear only in `.flag` rules; `components.css` contains no hex color and no raw `px` color values; no `@media` with a literal other than `48rem` and `72rem`.
- **JS test** (`node --test`): the confirm script's pure logic, covering the trigger being replaced by the question and the two buttons, Keep restoring the trigger, Escape restoring it, and the action button disabling itself with the "-ing" word while it runs.
- **Existing design checks:** the contrast script exits 0 and the lint script reports no new findings.
- **Manual, once, in Chrome DevTools or a real phone:** open `docs/component-sheet.html` at 375px, 768px and 1280px. Check the Network panel shows no request to another site, and that text renders in Georgia and Arial, focus rings show on every control by keyboard, and the flag wave clears descenders on a 14-flag paragraph (the Phase 4 sample).
- The full existing suite must still pass, which also proves no owner page changed.

## Boundaries

- **Always:** change a value in `tokens.css` and nowhere else; run the contrast check after any color or token change; keep copy in components exactly as `JOURNEY.md` words it.
- **Ask first:** adding any dependency; editing `DESIGN.md` or `JOURNEY.md`; changing a breakpoint; touching `layout.html`, `index.css` or any owner template (that is `owner-ui-refresh`).
- **Never:** load fonts or CSS from a CDN in the shell; use red for anything except `.flag`; add shadows, cards, gradients, uppercase tracked labels or emoji (the design's own "Never" list); use `position: fixed`; remove Bootstrap here.

## Success Criteria

1. `tokens.css`, `components.css`, `shell.html`, `confirm.js` and `docs/component-sheet.html` exist at the paths above.
2. A page extending `shell.html` renders the paper ground, Georgia and Arial, and a working skip link, at 375px, 768px and 1280px, with zero requests to other sites.
3. `docs/component-sheet.html` shows every component in every state from `DESIGN.md` and loads the shipped CSS and not a copy.
4. The contrast script exits 0 and the lint script has no new findings.
5. The `--flag` color appears only in `.flag` rules (tested).
6. The inline confirm works by mouse and keyboard (Escape and focus rules) and is tested.
7. No owner page, route or template changed. The existing suite passes.

## Open Questions

None. Decided: default fonts, and the component sheet lives at `docs/component-sheet.html`.
