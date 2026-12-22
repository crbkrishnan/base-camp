// Run from the site root with node tools/test-detective.js
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { JSDOM } = require('jsdom');
const html = fs.readFileSync('detective.html', 'utf8');
const key = 'reading-detective-v1';
let w;
async function open(saved) {
  w = new JSDOM(html, {
    url: 'https://example.org/detective.html',
    runScripts: 'dangerously',
    beforeParse(win) {
      if (saved) win.localStorage.setItem(key, saved);
    },
  }).window;
  w.confirm = () => true;
  await new Promise((resolve) => setImmediate(resolve));
}
const el = (q) => w.document.querySelector(q);
const click = (a) => {
  const b = el('[data-action="' + a + '"]');
  assert(b, a);
  b.click();
};
const type = (name, v) => {
  const t = el('[data-field="' + name + '"]');
  t.value = v;
  t.dispatchEvent(new w.Event('input', { bubbles: true }));
};
const contains = (text) => assert(el('section').textContent.includes(text), text);
async function run() {
  await open();
  for (const [index, answers] of [
    [0, '1021201'],
    [1, '2010212'],
  ]) {
    click('pick0');
    click('back');
    for (const n of answers) click('pick' + n);
    click('review');
    contains('Write your idea');
    type('draft', '<img src=x> A clue matters.');
    click('review');
    assert(!el('section img'));
    el('[data-check="0"]').click();
    click('finish');
    contains('7 of 7');
    contains('1/3');
    click('mode1');
    click('view0');
    click(index ? 'clue1' : 'clue0');
    contains('You picked');
    click(index ? 'clue0' : 'clue2');
    for (let i = 0; i < 4; i++) click('hint');
    assert(!el('[data-action=hint]'));
    type('text', 'My reasoning');
    click('compare');
    contains('Hints used · 4');
    click('revise');
    assert.equal(el('textarea').value, 'My reasoning');
    click('mode2');
    for (let j = 0; j < 5; j++) {
      type('q', 'What is clue ' + j + '?');
      type('answer', 'Here is my answer.');
      type('quote', 'unrelated');
      click('check');
      contains('exact words');
      type('quote', index ? 'quiet lunch' : 'single ticket');
      click('check');
      contains('Wording check');
      type('answer', 'Edited answer');
      assert(!el('[data-action=keep]'));
      click('check');
      click('keep');
    }
    assert.equal(w.document.querySelectorAll('section details').length, 5);
    await new Promise((resolve) => setImmediate(resolve));
    const saved = w.localStorage.getItem(key);
    w.close();
    await open(saved);
    contains('Your five questions');
    click('edit2');
    assert.equal(el('textarea').value, 'What is clue 2?');
    click('mode0');
    contains('7 of 7');
    click('other');
  }
  select(0);
  click('retry');
  for (let i = 0; i < 7; i++) click('pick0');
  type('draft', 'Try again');
  click('review');
  click('finish');
  contains('2 of 7');
  el('#reset').click();
  contains('Step 1 of 8');
  await new Promise((resolve) => setImmediate(resolve));
  w.close();
  console.log('Passed both passages, marking, tutor, hints, setter, edits, saved state, retake and reset.');
}
const select = (i) => {
  el('#passage').value = String(i);
  el('#passage').dispatchEvent(new w.Event('change', { bubbles: true }));
};
function complete(keys) {
  for (const k of keys) click('pick' + k);
  type('draft', 'The clue suggests a change.');
  click('review');
  click('finish');
}
async function reload() {
  await new Promise((resolve) => setImmediate(resolve));
  const saved = w.localStorage.getItem(key);
  w.close();
  await open(saved);
}
async function progression() {
  await open();
  const data = w.eval('cases');
  assert.equal(data.length, 6);
  for (const c of data) {
    assert.equal(c.items.length, 7);
    assert.equal(c.starters.length, 5);
    assert.equal(c.hints.length, 4);
    for (const [question, opts, k, why] of c.items) {
      assert(question && why && opts[k]);
      assert.equal(new Set(opts).size, 3);
    }
    assert(c.lines.join(' ').includes(c.clues[c.best].replace(/[“”]/g, '')), c.title);
  }
  complete('1021201');
  click('recommend');
  assert.equal(el('#passage').value, '1');
  complete('2010212');
  assert.match(el('#path').textContent, /Stretch/);
  await reload();
  click('recommend');
  assert.equal(el('#passage').value, '4');
  const trials = [
    [4, '2011201', 2, 'curtains'],
    [5, '1202012', 0, 'fence'],
    [2, '0212012', 1, 'towards'],
    [3, '1021200', 0, 'paper'],
  ];
  for (const [i, keys, best, clue] of trials) {
    select(i);
    click('mode0');
    complete(keys);
    contains('7 of 7');
    click('mode1');
    click('view1');
    click('clue' + ((best + 1) % 3));
    contains('You picked');
    click('clue' + best);
    type('text', clue + ' suggests something.');
    click('compare');
    contains('How does your conclusion');
    click('mode2');
    type('q', 'What is the clue?');
    type('answer', 'Evidence');
    type('quote', clue);
    click('check');
    contains('Wording check');
  }
  assert.match(el('#path').textContent, /6\/6 complete/);
  assert(!el('[data-action=recommend]'));
  el('#reset').click();
  complete('0000000');
  click('recommend');
  complete('0000000');
  assert.match(el('#path').textContent, /Supported/);
  contains('Second look');
  click('correct0');
  contains('Try again.');
  click('correct2');
  contains('That fits.');
  contains('2 of 7');
  assert.match(el('#path').textContent, /Supported/);
  click('mode1');
  contains('Start with a direct answer');
  click('mode0');
  click('retry');
  complete('2010212');
  assert.match(el('#path').textContent, /Supported/);
  assert.match(el('#path').textContent, /2\/6 complete/);
  click('recommend');
  assert.equal(el('#passage').value, '2');
  el('#reset').click();
  complete('1021201');
  click('recommend');
  click('mode1');
  click('view0');
  click('rethink');
  click('mode0');
  complete('2010212');
  assert.match(el('#path').textContent, /practised first/);
  assert.match(el('#path').textContent, /won’t move you up/);
  el('#reset').click();
  complete('1021201');
  click('other');
  click('pick2');
  await new Promise((resolve) => setImmediate(resolve));
  const old = JSON.parse(w.localStorage.getItem(key));
  old.records = old.records.slice(0, 2);
  delete old.records[0].first;
  w.close();
  await open(JSON.stringify(old));
  contains('Step 2 of 8');
  assert.match(el('#path').textContent, /1\/6 complete/);
  select(0);
  contains('7 of 7');
  select(5);
  contains('Step 1 of 8');
  await reload();
  assert.match(el('#path').textContent, /1\/6 complete/);
  w.close();
  console.log(
    'Six passages, guided attempts, level changes, first scores, completion, migration and reload passed.'
  );
}

run()
  .then(progression)
  .catch((e) => {
    console.error(e);
    process.exitCode = 1;
  });
