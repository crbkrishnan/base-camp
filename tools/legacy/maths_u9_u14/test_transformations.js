// Drives both machines on transformations.html in jsdom. For each tool it poses puzzles many times, checks the
// puzzle starts unsolved, tries wrong and incomplete answers (which must NOT count), then solves it through the UI
// and checks that S.puzzles rises by exactly one.
// Usage (from the repo root): node tools/legacy/maths_u9_u14/test_transformations.js
const path = require('path');
const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');
const dir = path.resolve(__dirname, '..', '..', '..');
const FILE = 'transformations.html';

const CODE = `
(function(){
  const log = [], fail = m => log.push(m);
  const $ = id => document.getElementById(id);
  const setv = (id, v, ev) => { const e = $(id); e.value = String(v); e.dispatchEvent(new window.Event(ev || 'input', {bubbles:true})); };
  const click = id => $(id).dispatchEvent(new window.MouseEvent('click', {bubbles:true}));

  /* ---------- tool 1: the transformation grid ---------- */
  const seen1 = new Set();
  for(let r = 0; r < 400 && (r < 40 || seen1.size < GEO.tg.length); r++){
    const before = S.puzzles;
    click('tgPuzzle');
    if(!tgTarget){ fail('grid: no puzzle posed'); continue; }
    const i = tgTarget.i; seen1.add(i);
    const P = GEO.tg[i];
    if(same(imgOf(tgTf(), FLAG), tgTarget.pts)) fail('grid puzzle ' + i + ' starts solved');
    const t = parseTf(P.tf);
    // a deliberately wrong attempt first: right type, one number off
    if(t.k === 'T'){ $('tg-mT').click(); setv('tg-a', t.a + 1); setv('tg-b', t.b); }
    else if(t.k === 'R'){ $('tg-mR').click(); setv('tg-cx', t.cx + 1); setv('tg-cy', t.cy); }
    else { $('tg-mM').click(); setv('tg-line', t.k === 'Y' ? 'x' : 'y', 'change'); setv('tg-k', 0.5); }
    if(!tgTarget || S.puzzles !== before) fail('grid puzzle ' + i + ' accepted a wrong move');
    // now solve it
    if(t.k === 'T'){ setv('tg-a', t.a); setv('tg-b', t.b); }
    else if(t.k === 'R'){ setv('tg-cx', t.cx); setv('tg-cy', t.cy); setv('tg-ang', t.ang, 'change'); setv('tg-dir', t.dir, 'change'); }
    else {
      setv('tg-line', ({X:'x', Y:'y', D:'yx', E:'ynx'})[t.k], 'change');
      if(t.k === 'X' || t.k === 'Y') setv('tg-k', t.v);
    }
    if(tgTarget) fail('grid puzzle ' + i + ' (' + P.tf + ') not solved by its own answer');
    if(S.puzzles !== before + 1) fail('grid puzzle ' + i + ': counter went ' + before + ' -> ' + S.puzzles);
  }
  // a rotation puzzle solved by the equivalent turn the other way (270 the other direction) must also count
  for(let r = 0; r < 20; r++){
    click('tgPuzzle');
    const t = parseTf(GEO.tg[tgTarget.i].tf);
    if(t.k !== 'R' || t.ang === 180){ continue; }
    const before = S.puzzles;
    $('tg-mR').click(); setv('tg-cx', t.cx); setv('tg-cy', t.cy);
    setv('tg-ang', 360 - t.ang, 'change'); setv('tg-dir', t.dir === 'cw' ? 'acw' : 'cw', 'change');
    if(tgTarget || S.puzzles !== before + 1) fail('grid: equivalent rotation not accepted for ' + GEO.tg[tgLast].tf);
  }

  /* ---------- tool 2: the describe-it bench ---------- */
  const seen2 = new Set();
  const fill = (tf, opts) => {
    const t = parseTf(tf);
    if(t.k === 'T'){ setv('db-type', 'T', 'change'); setv('db-a', t.a); setv('db-b', t.b); return; }
    if(t.k === 'R'){
      setv('db-type', 'R', 'change');
      let ang = t.ang, d = t.dir;
      if(opts && opts.flip && ang !== 180){ ang = 360 - ang; d = d === 'cw' ? 'acw' : 'cw'; }
      setv('db-ang', ang, 'change'); setv('db-dir', (opts && opts.noDir) ? '' : d, 'change');
      setv('db-cx', t.cx); setv('db-cy', t.cy); return;
    }
    setv('db-type', 'M', 'change');
    setv('db-line', ({X:'x', Y:'y', D:'yx', E:'ynx'})[t.k], 'change');
    if(t.k === 'X' || t.k === 'Y') setv('db-k', t.v);
  };
  for(let r = 0; r < 400 && (r < 60 || seen2.size < GEO.db.length); r++){
    const before = S.puzzles;
    click('dbPuzzle');
    if(!dbTarget){ fail('bench: no puzzle posed'); continue; }
    const i = dbTarget.i; seen2.add(i);
    const P = GEO.db[i], t = parseTf(P.tf);
    if($('db-type').value !== '' || $('db-cx').value !== '' || $('db-a').value !== '') fail('bench puzzle ' + i + ' did not clear the boxes');
    click('db-go');                                       // empty: must refuse
    if(!dbTarget || S.puzzles !== before) fail('bench puzzle ' + i + ' accepted an empty description');
    if(t.k === 'R' && t.ang !== 180){                     // no direction: must refuse
      fill(P.tf, {noDir:true}); click('db-go');
      if(!dbTarget || S.puzzles !== before) fail('bench puzzle ' + i + ' accepted a rotation with no direction');
    }
    // wrong numbers, right type: must refuse
    const wrong = t.k === 'T' ? 'T(' + t.a + ',' + (t.b + 1) + ')' : t.k === 'R' ? 'R(' + (t.cx + 1) + ',' + t.cy + ',' + t.ang + ',' + t.dir + ')'
                : t.k === 'X' ? 'X(' + (t.v + 1) + ')' : t.k === 'Y' ? 'Y(' + (t.v + 1) + ')' : (t.k === 'D' ? 'E' : 'D');
    fill(wrong); click('db-go');
    if(!dbTarget || S.puzzles !== before) fail('bench puzzle ' + i + ' accepted the wrong description ' + wrong);
    // the right answer (rotations sometimes given the other way round, which is equally correct)
    fill(P.tf, {flip: r % 2 === 1}); click('db-go');
    if(dbTarget) fail('bench puzzle ' + i + ' (' + P.tf + ') not accepted');
    if(S.puzzles !== before + 1) fail('bench puzzle ' + i + ': counter went ' + before + ' -> ' + S.puzzles);
  }
  if(seen1.size !== GEO.tg.length) fail('grid: only ' + seen1.size + ' of ' + GEO.tg.length + ' puzzles were posed');
  if(seen2.size !== GEO.db.length) fail('bench: only ' + seen2.size + ' of ' + GEO.db.length + ' puzzles were posed');
  return {log, puzzles:S.puzzles, grid:seen1.size + '/' + GEO.tg.length, bench:seen2.size + '/' + GEO.db.length};
})()`;

(async () => {
  const errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => errors.push(e.message.split('\n')[0]));
  vc.on('error', (...a) => errors.push('console.error: ' + a.join(' ')));
  const dom = new JSDOM(fs.readFileSync(path.join(dir, FILE), 'utf8'),
    { runScripts: 'dangerously', pretendToBeVisual: true, url: 'https://example.org/' + FILE, virtualConsole: vc });
  await new Promise(r => setTimeout(r, 500));
  dom.window.confirm = () => true;
  let res;
  try { res = dom.window.eval(CODE); } catch (e) { errors.push('test: ' + e.message); }
  await new Promise(r => setTimeout(r, 700));      // let any animation frames run, to catch errors in them
  const ok = res && !res.log.length && !errors.length;
  console.log((ok ? 'ok  ' : 'FAIL') + '  ' + FILE + '  puzzles solved=' + (res ? res.puzzles : '?') +
              '  grid puzzles posed ' + (res ? res.grid : '?') + '  bench puzzles posed ' + (res ? res.bench : '?'));
  (res ? res.log : []).slice(0, 12).forEach(m => console.log('     ! ' + m));
  errors.slice(0, 6).forEach(e => console.log('     ! ' + e));
  dom.window.close();
  process.exit(ok ? 0 : 1);
})();
