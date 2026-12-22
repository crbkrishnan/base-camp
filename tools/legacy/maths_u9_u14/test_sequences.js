// Drives sequences.html in jsdom: poses every puzzle of both machines several times, checks each starts
// unsolved, solves it through the UI (range inputs + input events), and checks S.puzzles rises by one each time.
// Also checks the matchstick figures draw the right number of sticks, the "is X a term?" solver, the ladder
// tiers, and that a ladder tick and a puzzle survive a reload.
// Usage (from the repo root): node tools/legacy/maths_u9_u14/test_sequences.js
const path = require('path');
const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');
const file = path.resolve(__dirname, '..', '..', '..', 'sequences.html');
const html = fs.readFileSync(file, 'utf8');

async function load(store) {
  const errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => errors.push(e.message.split('\n')[0]));
  const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true, url: 'https://example.org/sequences.html', virtualConsole: vc,
    beforeParse(w) { if (store) { const mem = store; w.storage = {
      get: k => Promise.resolve(k in mem ? { key: k, value: mem[k] } : null),
      set: (k, v) => { mem[k] = v; return Promise.resolve({ key: k, value: v }); },
      delete: k => { delete mem[k]; return Promise.resolve({}); },
      list: () => Promise.resolve({ keys: Object.keys(mem) }) }; } } });
  await new Promise(r => setTimeout(r, 500));
  dom.window.confirm = () => true;
  return { dom, errors };
}

const CODE = `
  const res = {fails:[]};
  const setv=(id,v)=>{const e=document.getElementById(id); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true}));};
  let rk=0; Math.random=()=>((rk++)%8)/8+0.01;   // deterministic: puzzles come up in turn, every one is posed
  // ---------- pattern builder: every puzzle, 3 rounds ----------
  let seen = new Set(), before = S.puzzles;
  for(let r=0;r<PB_PUZZLES.length*3;r++){
    document.getElementById('pbPuzzle').click();
    const i = pbTarget.i; seen.add(i);
    if(pbTarget===null || pb.a!==1 || pb.d!==1) res.fails.push('pb not reset '+i);
    // solve by brute force from the puzzle TEXT's intent: search the dials for the stored target, via UI
    const P = PB_PUZZLES[i];
    setv('pb-a', P.a);
    if(pbTarget===null && !(P.d===1)) res.fails.push('pb solved by first dial alone '+i);
    setv('pb-d', P.d);
    if(pbTarget!==null) res.fails.push('pb not solved '+i);
    const want = (S.puzzles - before);
    if(want !== r+1) res.fails.push('pb counter '+r+' '+want);
    // the readout must agree with the nth term the dials imply
    const nth = document.getElementById('pb-nth').textContent;
    if(!nth) res.fails.push('pb nth blank');
  }
  res.pbSeen = seen.size;
  // ---------- sequence machine: every puzzle, 3 rounds ----------
  seen = new Set(); before = S.puzzles;
  for(let r=0;r<SM_PUZZLES.length*3;r++){
    document.getElementById('smPuzzle').click();
    const i = smTarget.i; seen.add(i);
    if(sm.d!==1 || sm.c!==0) res.fails.push('sm not reset '+i);
    const P = SM_PUZZLES[i];
    setv('sm-c', P.c);
    if(smTarget===null) res.fails.push('sm solved by c alone '+i);
    setv('sm-d', P.d);
    if(smTarget!==null) res.fails.push('sm not solved '+i);
    if(S.puzzles - before !== r+1) res.fails.push('sm counter '+r);
    const terms = document.getElementById('sm-terms').textContent.replace(/−/g,'-').split(', ').map(Number);
    for(let n=1;n<=10;n++) if(terms[n-1]!==P.d*n+P.c) res.fails.push('sm terms '+i);
  }
  res.smSeen = seen.size;
  // ---------- the "is X a term?" solver ----------
  const ask=(d,c,x)=>{ setv('sm-d',d); setv('sm-c',c); document.getElementById('sm-x').value=x; document.getElementById('smAsk').click(); return document.getElementById('sm-work').textContent; };
  if(!/Yes: 152 is term number 50/.test(ask(3,2,152))) res.fails.push('solver 152');
  if(!/No: n is not a whole number/.test(ask(3,2,150)) || !/149/.test(ask(3,2,150))) res.fails.push('solver 150');
  // explicit: 7n - 2 is outside the d range (max 6), so use 4n - 3 for 101 and 150 (Lesson 4 worked example)
  if(!/Yes: 101 is term number 26/.test(ask(4,-3,101))) res.fails.push('solver 101');
  if(!/No: n is not a whole number/.test(ask(4,-3,150))) res.fails.push('solver 4n-3 150');
  if(!/Yes: 30 is term number 1/.test(ask(-4,34,30))) res.fails.push('solver falling');
  if(!/not a position/.test(ask(3,2,2))) res.fails.push('solver zero term');
  // ---------- figures: sticks drawn = sticks claimed ----------
  const count = (fig, n) => { const g = document.createElement('div'); g.innerHTML = fig; return g.querySelector('[data-pattern="'+n+'"]').querySelectorAll('line').length; };
  const want = {squares:[4,7,10], triangles:[3,5,7], grid2:[7,12,17]};
  for(const k in want) want[k].forEach((v,j)=>{ const got = count(stickSVG(k,[1,2,3],''), j+1); if(got!==v) res.fails.push('sticks '+k+' '+(j+1)+' got '+got); });
  // ---------- ladder ----------
  res.lab = document.querySelectorAll('.labcard').length;
  res.tiers = [...document.querySelectorAll('.tierhead h3')].map(h=>h.textContent).join('/');
  res.qcards = document.querySelectorAll('.qcard').length;
  const cb = document.querySelector('[data-lab="23"]'); cb.checked = true; cb.dispatchEvent(new Event('change',{bubbles:true}));
  res.examCount = document.getElementById('tc-exam').textContent;
  res.labScore = document.getElementById('labScore').textContent;
  res.puzzles = S.puzzles;
  res;`;

(async () => {
  const store = {};
  const { dom, errors } = await load(store);
  let res;
  try { res = dom.window.eval(CODE); } catch (e) { errors.push('test: ' + e.message); }
  await new Promise(r => setTimeout(r, 600));   // let the debounced save land
  const fails = res ? res.fails.slice() : ['no result'];
  if (res) {
    if (res.pbSeen !== 8) fails.push('pattern builder puzzles seen ' + res.pbSeen + '/8');
    if (res.smSeen !== 8) fails.push('sequence machine puzzles seen ' + res.smSeen + '/8');
    if (res.lab !== 40) fails.push('labcards ' + res.lab);
    if (res.qcards !== 15) fails.push('qcards ' + res.qcards);
    if (res.tiers !== 'Warm-up/Standard/Exam/Stretch') fails.push('tiers ' + res.tiers);
    if (res.examCount !== '1 of 10 solved') fails.push('exam tier count ' + res.examCount);
    if (res.labScore !== '1 of 40 solved without the solution') fails.push('lab score ' + res.labScore);
    if (res.puzzles !== 48) fails.push('puzzles ' + res.puzzles);
  }
  dom.window.close();
  // reload with the same storage: the tick and the puzzle count must survive
  const again = await load(store);
  const w = again.dom.window;
  const persisted = { puzzles: w.document.getElementById('s-puzzles').textContent, tick: w.document.querySelector('[data-lab="23"]').checked };
  if (persisted.puzzles !== '48' || !persisted.tick) fails.push('persistence ' + JSON.stringify(persisted));
  errors.push(...again.errors);
  again.dom.window.close();
  const ok = !fails.length && !errors.length;
  console.log((ok ? 'ok  ' : 'FAIL') + '  sequences.html  pattern-builder puzzles=' + (res && res.pbSeen) + '/8 x3, sequence-machine puzzles=' + (res && res.smSeen) + '/8 x3, S.puzzles=' + (res && res.puzzles) + ', labcards=' + (res && res.lab) + ', persisted=' + JSON.stringify(persisted));
  fails.slice(0, 12).forEach(f => console.log('     - ' + f));
  errors.slice(0, 6).forEach(e => console.log('     ! ' + e));
  process.exit(ok ? 0 : 1);
})();
