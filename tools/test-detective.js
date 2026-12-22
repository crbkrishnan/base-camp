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
    assert.equal(w.document.querySelectorAll('details').length, 5);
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
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
