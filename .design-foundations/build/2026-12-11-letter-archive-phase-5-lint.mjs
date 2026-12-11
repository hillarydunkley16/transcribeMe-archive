// Phase 5 lint. DW-5.4 (DNA unchanged), DW-5.5 (capture: shared tokens, fewer treatments), DW-5.6 (map and CSS use only tokens).
import fs from 'node:fs'; import { execSync } from 'node:child_process';
const B='.design-foundations/build/2026-12-11-letter-archive-phase-5';
let fail=0; const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m); if(!c) fail++;};
const md=fs.readFileSync('DESIGN.md','utf8');

// DW-5.4: exact-line compare of everything up to and including the END OF DNA marker, against HEAD
const head=execSync('git show HEAD:DESIGN.md',{encoding:'utf8'}).split('\n');
const endHead=head.findIndex(l=>l.trim()==='<!-- END OF DNA -->');
const now=md.split('\n');
const endNow=now.findIndex(l=>l.trim()==='<!-- END OF DNA -->');
ok(endHead===endNow,`END OF DNA marker at the same line (HEAD ${endHead+1}, now ${endNow+1})`);
let diffs=0; for(let i=0;i<=endHead;i++) if(head[i]!==now[i]) diffs++;
ok(diffs===0,`DNA section lines 1..${endHead+1} identical to HEAD (${diffs} differing lines)`);
// and the Phase 4 section (between marker and "# Phase 5") unchanged
const p5=now.findIndex(l=>l.startsWith('# Phase 5:'));
let d4=0; for(let i=endHead+1;i<p5 && i<head.length;i++) if(head[i]!==now[i] && !(head[i].includes('min-width: 45rem') && now[i].includes('min-width: 48rem'))) d4++;
ok(d4===0 && p5>=head.length-1,`Phase 4 section unchanged except the one approved 45rem to 48rem trigger (${d4} differing lines); Phase 5 starts at line ${p5+1}, appended after HEAD's last line ${head.length}`);

// Token inventory
const css=[...md.matchAll(/```css\n([\s\S]*?)```/g)].map(m=>m[1]).join('\n');
const defined=new Set([...css.matchAll(/(--[\w-]+)\s*:/g)].map(m=>m[1]));
const RAW=['--paper','--paper-sunk','--paper-lift','--ink','--ink-soft','--note-graphite','--accent','--accent-deep','--on-accent','--rule','--rule-faint','--focus-ring'];
const rawRe=new RegExp('('+RAW.map(r=>r.replace(/-/g,'\\-')).join('|')+')(?![\\w-])','g');
const used=t=>[...new Set([...t.matchAll(/(?<![\w-])(--[\w-]+)/g)].map(m=>m[1]))];

// DW-5.6: surface map
const map=fs.readFileSync(B+'-surface-map.md','utf8');
const rows=map.split('\n').filter(l=>/^\| (Layout wrapper|\d+ )/.test(l));
ok(rows.length===13,`surface map has ${rows.length} rows (12 page specs + wrapper = 13)`);
const mapTokens=used(rows.join('\n'));
const undef=mapTokens.filter(t=>!defined.has(t));
ok(undef.length===0,`all ${mapTokens.length} tokens in the map are defined in DESIGN.md${undef.length?': undefined '+undef.join(', '):''}`);
const raw=[...new Set((rows.join('\n').match(rawRe)||[]))];
ok(raw.length===0,`no raw palette name in the map rows${raw.length?': '+raw.join(', '):''}`);
const lit=/#[0-9a-fA-F]{3,8}\b|\b\d+(\.\d+)?(px|rem|em|ch)\b/;
ok(!lit.test(rows.join('\n').replace(/\b(48rem|72rem)\b/g,'')),'no hex, px, rem, em or ch literal in the map rows');

// DW-5.6: component CSS and sheet CSS
for (const f of ['-components.css','-sheet.css']) {
  const src=fs.readFileSync(B+f,'utf8').replace(/\/\*[\s\S]*?\*\//g,'');
  const hex=src.match(/#[0-9a-fA-F]{3,8}\b/g)||[];
  const fn=src.match(/\b(rgb|rgba|hsl|hsla|oklch|color-mix)\(/g)||[];
  // unit literals outside @media preludes
  const noMedia=src.replace(/@media[^{]*\{/g,'{');
  const units=noMedia.match(/(?<![\w-])\d*\.?\d+(px|rem|em|ch|vw|vh|dvh|svh|lvh|ms|s)\b/g)||[];
  const mediaLits=[...src.matchAll(/@media[^{]*\(\s*min-width\s*:\s*([^)]+)\)/g)].map(m=>m[1].trim());
  const pct=(noMedia.match(/(?<![\w-])(?!100%)\d*\.?\d+%/g)||[]);
  const ar=(noMedia.match(/aspect-ratio\s*:\s*(?!\s)(?!var\()[^;]+;/g)||[]);
  const badMedia=mediaLits.filter(v=>!['48rem','72rem'].includes(v));
  const maxw=/max-width\s*:[^)]*\)\s*\{/.test(src.match(/@media[^{]*/g)?.join('')||'') ;
  const rawUse=[...new Set(src.match(rawRe)||[])];
  const undefUse=used(src).filter(t=>!defined.has(t) && !/^--(btn-|status-color)/.test(t));
  ok(hex.length===0&&fn.length===0,`${f.slice(1)}: no hex or color functions`);
  ok(units.length===0,`${f.slice(1)}: no px/rem/em/ch/ms literals outside @media${units.length?' ('+units.join(', ')+')':''}`);
  ok(pct.length===0,`${f.slice(1)}: no percentage literals except 100%${pct.length?' ('+pct.join(', ')+')':''}`);
  ok(ar.length===0,`${f.slice(1)}: aspect-ratio only via a token${ar.length?' ('+ar.join(', ')+')':''}`);
  ok(badMedia.length===0,`${f.slice(1)}: @media min-width literals are only 48rem and 72rem`);
  ok(!maxw,`${f.slice(1)}: no max-width media queries (mobile-first)`);
  ok(rawUse.length===0,`${f.slice(1)}: no raw palette names${rawUse.length?' ('+rawUse.join(', ')+')':''}`);
  ok(undefUse.length===0,`${f.slice(1)}: every var() is defined in DESIGN.md${undefUse.length?' (undefined '+undefUse.join(', ')+')':''}`);
}
const comp=fs.readFileSync(B+'-components.css','utf8');
ok(!/outline\s*:\s*(none|0)\b/.test(comp),'components.css: no outline removal (focus rings stay)');
ok(!/position\s*:\s*fixed/.test(comp),'components.css: no position: fixed (keyboard on phone)');
ok(!/var\(--flag\)/.test(comp),'components.css: the reserved red var(--flag) is never used by a component (only the Phase 4 .flag class carries it)');

// DW-5.5: capture variant
const caps=comp.split('\n').filter(l=>/\.capture/.test(l)).join('\n');
ok(!/(?<![\w-])--capture-[\w-]*\s*:/.test(css+comp),'no --capture-* tokens exist (capture uses the shared set)');
const newInCapture=used(caps).filter(t=>!defined.has(t));
ok(newInCapture.length===0,'capture CSS references only tokens defined in the shared set');
const p5css=css.slice(css.indexOf('/* New structural primitives'));
const newTokens=[...p5css.matchAll(/(--[\w-]+)\s*:/g)].map(m=>m[1]);
const newColorType=newTokens.filter(t=>/^--(text|font|color|leading)-/.test(t) && !['--text-muted','--text-note'].includes(t));
ok(newColorType.length===0,'Phase 5 adds no type-size or font tokens (semantic color aliases only; structural primitives are weights, motion, sizes)');
const sheet=fs.readFileSync(B+'-component-sheet.html','utf8');
const sect=id=>{const m=sheet.match(new RegExp('<section id="'+id+'">([\\s\\S]*?)</section>'));return m?m[1]:''};
const T={ 'Flat ground':()=>true,'Filled accent button':s=>/btn--primary/.test(s),'Outlined button':s=>/class="btn( |")/.test(s)||/class="btn btn--lg"/.test(s),
 'Firm error rule':s=>/msg--error|field--error|status--failed/.test(s),'Hover and pressed tint':s=>/class="btn/.test(s),
 'Legend rule':s=>/class="legend"/.test(s),'Scan frame':s=>/class="scan"/.test(s),'Scan/text split':s=>/page-row__text/.test(s),
 'Margin track':s=>/page-row__track/.test(s),'Field fill and border':s=>/class="(input|textarea|select)/.test(s),'Note margin line':s=>/class="note"/.test(s),'Flag wave':s=>/class="flag/.test(s)};
// the capture section's own heading is sheet chrome, not part of the variant
const cap=sect('capture-screen').replace(/<h2 class="legend">[\s\S]*?<\/h2>/,'');
const det=sect('detail-screen').replace(/<h2 class="legend">[\s\S]*?<\/h2>/,'');
const cnt=s=>Object.entries(T).filter(([k,f])=>f(s)).map(([k])=>k);
const cc=cnt(cap), dc=cnt(det);
console.log('  capture treatments ('+cc.length+'): '+cc.join(', ')); console.log('  detail treatments ('+dc.length+'): '+dc.join(', '));
ok(cc.length<dc.length,`capture has fewer surface treatments than the laptop detail screen (${cc.length} < ${dc.length})`);
ok(!['Legend rule','Scan frame','Scan/text split','Margin track','Note margin line','Flag wave','Field fill and border'].some(k=>cc.includes(k)),'capture has no decorative rules, frames, notes or secondary panels');
ok(/\.file-btn:is\(\.is-focus, :has\(input:focus-visible\)\)/.test(comp),'file button shows a focus ring when its input is focus-visible');
const fbs=[...sheet.matchAll(/<label class="btn[^"]*file-btn[^"]*"[^>]*>[\s\S]*?<\/label>/g)].map(m=>m[0]);
ok(fbs.length>=5 && fbs.every(x=>/<input class="sr-only"/.test(x) && !/ hidden[ >]/.test(x)),`all ${fbs.length} file buttons wrap a real, non-hidden, focusable input (.sr-only)`);
console.log(fail?`\n${fail} lint failure(s)`:'\nAll lint checks pass'); process.exit(fail?2:0);

