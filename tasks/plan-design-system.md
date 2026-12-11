# Plan: design-system

Implements `SPEC-design-system.md`. Five tasks, tracked in `tasks/todo-design-system.md`. Module of `SPEC-letter-archive.md`.

## Architecture decisions

- **Nothing existing changes.** The new CSS loads only from the new shell and the component sheet. `layout.html`, `index.css` and Bootstrap are untouched until `owner-ui-refresh`.
- **Tokens, then components, then pages.** Components read tokens only, so tokens come first and a test can forbid literals in components.
- **Rules as tests.** The design's hard rules (red only for flags, two breakpoint literals, no other-site URLs) become pytest checks on the CSS text, so later modules cannot quietly break them.
- **Default fonts.** No font files. The stacks already name Georgia and Arial.
- **The sheet is the proof.** `docs/component-sheet.html` loads the shipped CSS, so what the reviewer sees is what ships.

## Dependency graph

```
T1 tokens.css + test scaffold
  └─ T2 components.css + rule tests + contrast/lint
       ├─ T3 shell.html
       ├─ T4 confirm.js + JS tests
       └─ T5 component sheet + manual check   (needs T3 and T4)
```

T3 and T4 do not need each other.

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Existing `.mjs` check scripts read paths that differ from the new layout | Med | T2 fixes the paths and does not weaken the checks. |
| Build CSS uses a token that is not in `DESIGN.md` | Med | T2 resolves every `var(--x)` against `tokens.css` with a test. An unresolved name fails. |
| New `.btn` and Bootstrap `.btn` clash | High if loaded together | They never load together in this module (decision 1). |
| Georgia and Arial change wrapping and flag spacing from the design's measurements | Low | T5 manual check at 375px with the 14-flag sample. Adjust `--flag-offset` only if the wave collides. |

## Verification stance

Every task runs `.venv/bin/python -m pytest tests/ -v` and, where it adds JS, `node --test tests/js/`. T2 also runs the contrast and lint scripts. T5 is checked in a browser. Nothing here deploys or touches data.
