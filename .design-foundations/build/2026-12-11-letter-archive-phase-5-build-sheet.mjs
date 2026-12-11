// Assembles the component sheet from DESIGN.md (token CSS), components.css and sheet.css. Run from project root.
import fs from 'node:fs';
const B='.design-foundations/build/2026-12-11-letter-archive-phase-5';
export const designCss = () => {
  const md = fs.readFileSync('DESIGN.md','utf8');
  const blocks = [...md.matchAll(/```css\n([\s\S]*?)```/g)].map(m=>m[1]);
  // The sheet applies the 48rem pair breakpoint to the reading size (see DESIGN.md, Breakpoints: supersedes 45rem).
  return blocks.join('\n').replace('@media (min-width: 45rem) { :root { --text-reading: var(--text-lg); } }','@media (min-width: 48rem) { :root { --text-reading: var(--text-lg); } }');
};
if (process.argv[1].endsWith('build-sheet.mjs')) {
  const css = designCss()+'\n'+fs.readFileSync(B+'-components.css','utf8')+'\n'+fs.readFileSync(B+'-sheet.css','utf8');
  const html = `<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, interactive-widget=resizes-content"><title>Letter archive: component sheet (Phase 5)</title><style>\n${css}\n</style></head><body>\n${fs.readFileSync(B+'-sheet-body.html','utf8')}</body></html>\n`;
  fs.writeFileSync(B+'-component-sheet.html', html);
  console.log('wrote', B+'-component-sheet.html', html.length,'bytes');
}
