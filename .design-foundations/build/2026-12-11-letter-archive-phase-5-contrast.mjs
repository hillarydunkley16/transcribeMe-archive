// Phase 5: resolves every token from DESIGN.md itself (no copied hex), checks DW-5.1 aliases and every
// text/background and non-text pair in the component specs, per state. Same WCAG 2.x formula as palette.mjs
// and the Phase 4 script. Exit 2 on any failure (disabled rows are informational: WCAG exempts them).
import fs from 'node:fs';
const md = fs.readFileSync('DESIGN.md','utf8');
const css = [...md.matchAll(/```css\n([\s\S]*?)```/g)].map(m=>m[1]).join('\n');
const tok = {};
for (const m of css.matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)) tok[m[1]] = m[2].trim().replace(/\s*\/\*.*$/,'');
export const resolve = (n, seen=[]) => {
  let v = tok[n]; if (v === undefined) throw new Error('undefined token '+n);
  const m = v.match(/^var\((--[\w-]+)\)$/);
  return m ? resolve(m[1], [...seen,n]) : v;
};
const lin=x=>{x/=255;return x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4};
const lum=h=>{const n=parseInt(h.slice(1),16);return 0.2126*lin(n>>16)+0.7152*lin((n>>8)&255)+0.0722*lin(n&255)};
const cr=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05)};
let fail = 0;

// ---- DW-5.1 aliases
console.log('DW-5.1 semantic aliases');
for (const n of ['--background','--surface','--text','--accent-solid']) console.log(`  ${n} -> ${resolve(n)}`);
const FLAG = resolve('--flag');
if (resolve('--accent-solid') === FLAG) { console.log('FAIL --accent-solid resolves to the flag red'); fail++; }
const flagUsers = Object.keys(tok).filter(n => { try { return resolve(n)===FLAG; } catch { return false; } });
const okFlag = new Set(['--flag']);
const bad = flagUsers.filter(n => !okFlag.has(n));
console.log(`  tokens resolving to the flag red (${FLAG}): ${flagUsers.join(', ')}`);
if (bad.length) { console.log('FAIL tokens other than --flag resolve to the flag red:', bad.join(', ')); fail++; } else console.log('PASS only --flag resolves to the flag red; --accent-solid is muted');
const a = resolve('--accent-solid'); // muted check: low chroma
const [r,g,b2] = [1,3,5].map(i=>parseInt(a.slice(i,i+2),16));
const chroma = Math.max(r,g,b2)-Math.min(r,g,b2);
console.log(`  --accent-solid channel spread ${chroma} (muted < 60): ${chroma<60?'PASS':'FAIL'}`); if (chroma>=60) fail++;

// ---- pairs
const SCAN = { '#scan-white':'#ffffff', '#scan-brown':'#3b2a1e' };
const val = n => n.startsWith('#') ? (SCAN[n]||n) : resolve(n);
// [state/where, fg, bg, target, exempt?]
const T = 4.5, N = 3;
const P = [];
const add = (l,f,b,t,ex=false)=>P.push([l,f,b,t,ex]);
// Text on each surface it is used on
for (const f of ['--text','--text-muted','--link','--link-hover']) for (const b of ['--background','--surface','--surface-tint']) add(`text ${f} on ${b}`,f,b,T);
for (const b of ['--background','--surface-tint']) add(`note text --text-note on ${b}`,'--text-note',b,T);
add('note attribution --note-meta on --background','--note-meta','--background',T);
add('note text --note-fg on --background','--note-fg','--background',T);
// Buttons
add('button primary default/focus','--button-primary-fg','--button-primary-bg',T);
add('button primary hover/pressed','--button-primary-fg','--button-primary-bg-hover',T);
add('button secondary default/focus','--button-secondary-fg','--button-secondary-bg',T);
add('button secondary hover/pressed','--button-secondary-fg','--button-secondary-bg-hover',T);
add('button text default/focus','--button-text-fg','--background',T);
add('button text hover/pressed','--button-text-fg-hover','--button-text-bg-hover',T);
add('button disabled (exempt, informational)','--button-disabled-fg','--button-disabled-bg',T,true);
// Fields
add('field text, default/hover/focus/error','--field-fg','--field-bg',T);
add('field placeholder','--field-placeholder','--field-bg',T);
add('field label, hint, error message on page','--text','--background',T);
add('field hint on page','--text-muted','--background',T);
add('field disabled (exempt, informational)','--field-disabled-fg','--field-disabled-bg',T,true);
// Flag
for (const b of ['--background','--surface','--surface-tint']) add(`flag word on ${b} (static, editor, hover/selected)`,'--flag',b,T);
// Status
for (const s of ['--status-draft','--status-reviewed','--status-saving','--status-saved','--status-quiet','--status-failed']) add(`status ${s} on --background`,s,'--background',T);
add('status --status-draft on --surface (under editor)','--status-draft','--surface',T);
add('status --status-saving on --surface','--status-saving','--surface',T);
add('search match --text on --surface-tint','--text','--surface-tint',T);
// Non-text (3:1)
add('NT secondary button border vs page','--button-secondary-border','--background',N);
add('NT secondary hover border vs hover fill','--button-secondary-border-hover','--button-secondary-bg-hover',N);
add('NT secondary hover border vs page','--button-secondary-border-hover','--background',N);
add('NT primary fill vs page','--button-primary-bg','--background',N);
add('NT primary hover fill vs page','--button-primary-bg-hover','--background',N);
add('NT field border vs field fill','--field-border','--field-bg',N);
add('NT field border vs page','--field-border','--background',N);
add('NT field hover border vs field fill','--field-border-hover','--field-bg',N);
add('NT field hover border vs page','--field-border-hover','--background',N);
add('NT field error border vs field fill','--field-border-error','--field-bg',N);
add('NT field error border vs page','--field-border-error','--background',N);
add('NT error/failed rule vs page','--border-error','--background',N);
add('NT disabled field border vs disabled fill (exempt)','--field-border','--field-disabled-bg',N,true);
for (const b of ['--background','--surface','--surface-tint']) add(`NT focus ring vs ${b}`,'--focus',b,N);
for (const b of ['--background','--surface','--surface-tint']) add(`NT flag ring vs ${b}`,'--flag-ring',b,N);
for (const b of ['--background','--surface','--surface-tint']) add(`NT flag wavy underline vs ${b}`,'--flag',b,N);
add('NT note margin line vs page','--note-rule','--background',N);
add('NT legend and split rule vs page','--border','--background',N);
add('NT scan frame vs white scan','--border','#scan-white',N);
add('NT scan frame vs dark brown scan','--border','#scan-brown',N);
add('NT scan frame vs page','--border','--background',N);

console.log('\nPairs (text 4.5:1, non-text 3:1)');
for (const [l,f,b,t,ex] of P) {
  const x = cr(val(f), val(b)); const ok = x >= t;
  const tag = ok ? 'PASS' : (ex ? 'INFO' : 'FAIL'); if (!ok && !ex) fail++;
  console.log(`${tag}  ${l}: ${x.toFixed(2)}:1 (target ${t}:1)  [${val(f)} on ${val(b)}]`);
}
console.log(fail ? `\n${fail} failure(s)` : `\nAll ${P.length} pairs and the alias checks pass`);
process.exit(fail ? 2 : 0);
