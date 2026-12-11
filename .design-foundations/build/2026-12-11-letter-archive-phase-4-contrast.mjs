// Phase 4 contrast matrix. Same WCAG 2.x formula as palette.mjs. Exit 2 on any failure.
const lin=x=>{x/=255;return x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4};
const lum=h=>{const n=parseInt(h.slice(1),16);return 0.2126*lin(n>>16)+0.7152*lin((n>>8)&255)+0.0722*lin(n&255)};
const cr=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05)};
const C={paper:'#f6f0e4',sunk:'#efe7d6',lift:'#fbf8f3',scanWhite:'#ffffff',scanBrown:'#3b2a1e',
 ink:'#2f2e2a',inkSoft:'#66635c',graphite:'#575a60',link:'#4e6485',deep:'#232e3f',flag:'#b3152b',rule:'#8c8374'};
// [label, fg, bg, target]  4.5 = text, 3 = non-text UI / large
const N={ink:'--ink',inkSoft:'--ink-soft',graphite:'--note-graphite',link:'--accent',deep:'--accent-deep',flag:'--flag',paper:'--paper',sunk:'--paper-sunk',lift:'--paper-lift'};
// Full matrix: every text token on every surface token (text target 4.5).
const P=[];
for(const f of ['ink','inkSoft','graphite','link','deep','flag'])
  for(const b of ['paper','sunk','lift']) P.push([`${N[f]} on ${N[b]}`,f,b,4.5]);
P.push(
 ['--on-accent (paper) on --accent (primary button fill)','paper','link',4.5],
 ['--on-accent (paper) on --accent-deep (button hover)','paper','deep',4.5],
 ['--rule vs --paper (frame, legend, split)','rule','paper',3],
 ['--rule vs --paper-lift (input border)','rule','lift',3],
 ['--rule vs --paper-sunk (control border on hover)','rule','sunk',3],
 ['--rule vs white scan (frame edge)','rule','scanWhite',3],
 ['--rule vs dark-brown scan (frame edge)','rule','scanBrown',3],
 ['--focus-ring (--accent-deep) vs --paper','deep','paper',3],
 ['--focus-ring vs --paper-lift','deep','lift',3],
 ['--flag wavy underline vs --paper (non-text)','flag','paper',3],
);
let fail=0;
for(const [l,f,b,t] of P){const r=cr(C[f],C[b]);const ok=r>=t;if(!ok)fail++;
 console.log(`${ok?'PASS':'FAIL'}  ${l}: ${r.toFixed(2)}:1 (target ${t}:1)  [${C[f]} on ${C[b]}]`);}
console.log(fail?`\n${fail} pair(s) below target`:`\nAll ${P.length} pairs pass`);
process.exit(fail?2:0);
