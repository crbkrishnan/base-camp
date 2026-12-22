const {JSDOM} = require('jsdom');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
const cases = {
  exothermic: [[[1,1,0],[0,2,1],[2,0,0]], [[1,2],[2,0],[1,1]]],
  endothermic: [[[1,1,0],[0,2,1],[2,0,0]], [[1,1],[0,1],[1,0]]],
  combustion: [[[0,0,1],[0,1,1],[1,0,1]], [[1,0,1],[0,0,1],[2,0,1]]]
};

async function test(name, goals) {
  const html = fs.readFileSync(path.join(__dirname, '..', name + '.html'), 'utf8');
  const open = (saved = {}) => new JSDOM(html, {
    url: 'https://basecamp.test/' + name + '.html', runScripts: 'dangerously',
    beforeParse(win) { Object.assign(win.localStorage, saved); }
  }).window;
  let win = open();
  const get = selector => win.document.querySelector(selector);
  try {
    await pause(20);
    let score = 0;
    for (const [i, rounds] of goals.entries()) {
      const lab = get('#lab' + (i + 1));
      for (const goal of rounds) {
        lab.querySelector('.set').click();
        const inputs = lab.querySelectorAll('select');
        const check = lab.querySelector('.check');
        inputs[0].selectedIndex = (goal[0]+1) % inputs[0].length;
        inputs[0].dispatchEvent(new win.Event('change', {bubbles:true}));
        check.click();
        assert.equal(check.disabled, false);
        goal.forEach((value, j) => {
          inputs[j].selectedIndex = value;
          inputs[j].dispatchEvent(new win.Event('change', {bubbles:true}));
        });
        check.click();
        assert(check.disabled);
        check.click();
        assert.equal(+get('#s-puzzles').textContent, ++score);
      }
    }
    get('[data-lesson]').click();
    const answer = get('[data-note="6"]');
    answer.value = 'working';
    answer.dispatchEvent(new win.Event('input', {bubbles:true}));
    for (const q of win.eval('MCQS')) get('[data-mcq="'+q.n+'"] [data-i="'+q.a+'"]').click();
    for (const q of win.eval('[...SHORTS,...WORDS]')) get('[data-mark="'+q.n+'"][data-v="'+q.m+'"]').click();
    await pause(1000);
    const saved = {...win.localStorage};
    assert.equal(JSON.parse(saved['hub-progress-v1'])[name].marks, 30);
    win.close();
    win = open(saved);
    await pause(20);
    assert.equal(get('#s-marks').textContent, '30/30');
    assert.equal(get('#s-puzzles').textContent, '6');
    assert.equal(get('[data-note="6"]').value, 'working');
    assert(get('[data-lesson]').checked);
    console.log(name, 'ok');
  } finally {
    win.close();
  }
}
Promise.all(Object.entries(cases).map(([name, goals]) => test(name, goals)))
  .catch(error => {console.error(error); process.exitCode = 1;});
