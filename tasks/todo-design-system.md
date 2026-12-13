# Tasks: design-system

See `tasks/plan-design-system.md`. No existing page, route or template changes in this module.

- [x] T1: Tokens
  - Acceptance: `static/css/tokens.css` holds every primitive, semantic, structural and component token from `DESIGN.md` Phases 3 to 5, with the Georgia/Arial font stacks; `tests/test_design_assets.py` exists and checks the file is served by Flask, and that hex colors appear only in `tokens.css`
  - Verify: `.venv/bin/python -m pytest tests/test_design_assets.py -v`
  - Files: `static/css/tokens.css`, `tests/test_design_assets.py`

- [x] T2: Components
  - Acceptance: `static/css/components.css` built from the Phase 5 components file, using tokens only; every `var(--x)` resolves to a name in `tokens.css`; `--flag` and its companions appear only in `.flag` rules; `@media` uses only `48rem` and `72rem`; no `http(s)://` in either CSS file; no `position: fixed`; the contrast script exits 0; the lint script has no new findings
  - Verify: `.venv/bin/python -m pytest tests/test_design_assets.py -v`; `node .design-foundations/build/2026-12-11-letter-archive-phase-5-contrast.mjs`; `node .design-foundations/build/2026-12-11-letter-archive-phase-5-lint.mjs`
  - Files: `static/css/components.css`, `tests/test_design_assets.py`, path fixes in the two `.mjs` scripts if needed

- [x] T3: Bare shell
  - Acceptance: `templates/shell.html` has the viewport meta from `DESIGN.md`, `<meta name="robots" content="noindex">`, links to the two CSS files, a skip link and a `<main>`; no nav, footer, flash, Bootstrap or other-site URL; a test renders a template that extends it
  - Verify: `.venv/bin/python -m pytest tests/test_design_assets.py -v` (renders through `app.test_request_context`, no new route)
  - Files: `templates/shell.html`, `tests/test_design_assets.py`

- [x] T4: Inline confirm script
  - Acceptance: `static/confirm.js` replaces a trigger with the question, `Yes, <verb>` and `Keep`; focus goes to Keep; Escape or Keep restores the trigger and its focus; the action button disables itself and shows its "-ing" word while it runs; without JavaScript the form still posts; the logic is pure functions that `node --test` can run
  - Verify: `node --test tests/js/`
  - Files: `static/confirm.js`, `tests/js/confirm.test.mjs`

- [x] T5: Component sheet
  - Acceptance: `docs/component-sheet.html` shows every component and state from `DESIGN.md`, loads `../static/css/tokens.css` and `components.css`, and uses `confirm.js`; the Network panel shows no request to another site; keyboard focus rings show on every control; the 14-flag sample paragraph at 375px shows no colliding underlines
  - Verify: open the sheet in Chrome at 375px, 768px and 1280px; `.venv/bin/python -m pytest tests/ -v`
  - Files: `docs/component-sheet.html`

### Checkpoint: module done
- [x] Full suite and `node --test tests/js/` pass
- [x] All seven success criteria in `SPEC-design-system.md` checked off
- [x] `git diff` shows no change to `layout.html`, `index.css` or any owner template
- [ ] Owner reviews the sheet before `owner-ui-refresh` starts

### Verification notes (2026-12-12)
- 184 pytest tests pass and 5 of 5 JS tests pass. The contrast script passes all 67 pairs.
- The lint script has one failure: its "Phase 4 section unchanged" check compares `DESIGN.md` with `HEAD` and expects the 45rem to 48rem edit to still be uncommitted. It is committed, so the check reads 0 differing lines. Not a CSS problem.
- Checked in Chrome from a local server: only same-site requests, Georgia and Arial, no `position: fixed`, a focus ring on all 67 interactive elements, no horizontal scroll at 375px and 768px, reading size 17px then 18px, and a 14-flag paragraph at 375px with no colliding underlines.
- **Open finding:** three text links on the sheet are about 19px tall, below the 44px target (`All letters` and two `Open page larger`). The `.flag--owner` words are 21px tall by design (the flag bar gives the 44px target).

