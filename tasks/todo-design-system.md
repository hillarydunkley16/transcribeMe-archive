# Tasks: design-system

See `tasks/plan-design-system.md`. No existing page, route or template changes in this module.

- [ ] T1: Tokens
  - Acceptance: `static/css/tokens.css` holds every primitive, semantic, structural and component token from `DESIGN.md` Phases 3 to 5, with the Georgia/Arial font stacks; `tests/test_design_assets.py` exists and checks the file is served by Flask, and that hex colors appear only in `tokens.css`
  - Verify: `.venv/bin/python -m pytest tests/test_design_assets.py -v`
  - Files: `static/css/tokens.css`, `tests/test_design_assets.py`

- [ ] T2: Components
  - Acceptance: `static/css/components.css` built from the Phase 5 components file, using tokens only; every `var(--x)` resolves to a name in `tokens.css`; `--flag` and its companions appear only in `.flag` rules; `@media` uses only `48rem` and `72rem`; no `http(s)://` in either CSS file; no `position: fixed`; the contrast script exits 0; the lint script has no new findings
  - Verify: `.venv/bin/python -m pytest tests/test_design_assets.py -v`; `node .design-foundations/build/2026-12-11-letter-archive-phase-5-contrast.mjs`; `node .design-foundations/build/2026-12-11-letter-archive-phase-5-lint.mjs`
  - Files: `static/css/components.css`, `tests/test_design_assets.py`, path fixes in the two `.mjs` scripts if needed

- [ ] T3: Bare shell
  - Acceptance: `templates/shell.html` has the viewport meta from `DESIGN.md`, `<meta name="robots" content="noindex">`, links to the two CSS files, a skip link and a `<main>`; no nav, footer, flash, Bootstrap or other-site URL; a test renders a template that extends it
  - Verify: `.venv/bin/python -m pytest tests/test_design_assets.py -v` (renders through `app.test_request_context`, no new route)
  - Files: `templates/shell.html`, `tests/test_design_assets.py`

- [ ] T4: Inline confirm script
  - Acceptance: `static/confirm.js` replaces a trigger with the question, `Yes, <verb>` and `Keep`; focus goes to Keep; Escape or Keep restores the trigger and its focus; the action button disables itself and shows its "-ing" word while it runs; without JavaScript the form still posts; the logic is pure functions that `node --test` can run
  - Verify: `node --test tests/js/`
  - Files: `static/confirm.js`, `tests/js/confirm.test.mjs`

- [ ] T5: Component sheet
  - Acceptance: `docs/component-sheet.html` shows every component and state from `DESIGN.md`, loads `../static/css/tokens.css` and `components.css`, and uses `confirm.js`; the Network panel shows no request to another site; keyboard focus rings show on every control; the 14-flag sample paragraph at 375px shows no colliding underlines
  - Verify: open the sheet in Chrome at 375px, 768px and 1280px; `.venv/bin/python -m pytest tests/ -v`
  - Files: `docs/component-sheet.html`

### Checkpoint: module done
- [ ] Full suite and `node --test tests/js/` pass
- [ ] All seven success criteria in `SPEC-design-system.md` checked off
- [ ] `git diff` shows no change to `layout.html`, `index.css` or any owner template
- [ ] Owner reviews the sheet before `owner-ui-refresh` starts
