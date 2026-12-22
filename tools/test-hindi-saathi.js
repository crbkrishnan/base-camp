// Run from the site root with node tools/test-hindi-saathi.js.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const { JSDOM } = require('jsdom');
const html = fs.readFileSync('hindi-saathi.html', 'utf8');
const key = 'hindi-saathi-v1';
const errors = [];
let w;
const get = selector => w.document.querySelector(selector);
const data = () => JSON.parse(w.localStorage.getItem(key));
function click(action) {
  const el = get('[data-do="'+action+'"]');
  assert(el && !el.disabled, action);
  el.click();
  assert.deepEqual(errors, []);
}
function input(id, value) {
  const el = get('#'+id);
  el.value = value;
  el.dispatchEvent(new w.Event(el.tagName==='SELECT'?'change':'input', {bubbles:true}));
  assert.deepEqual(errors, []);
}
async function open(hash, saved, audio) {
  w?.close();
  w = new JSDOM(html, {
    runScripts:'dangerously', url:'https://example.org/hindi-saathi.html#'+hash,
    beforeParse(win) {
      win.addEventListener('error', e => errors.push(e.message));
      if (saved) win.localStorage.setItem(key, saved);
      if (audio) {
        win.SpeechSynthesisUtterance = class { constructor(text){ this.text=text; } };
        win.speechSynthesis = {
          getVoices:()=>[{lang:'hi-IN',localService:false},{lang:'hi-IN',localService:true}],
          speak:u=>audio.push(u), cancel(){}
        };
      }
    }
  }).window;
  await new Promise(resolve=>setTimeout(resolve,10));
  assert.deepEqual(errors, []);
}
(async()=>{
  await open('write');
  click('next');
  assert(get('#feedback').textContent);
  click('key:क');
  click('key:ि');
  assert.equal(get('#part').value,'कि');
  click('erase');
  assert.equal(get('#part').value,'क');
  input('part','पढ़ाई <img src=x>');
  assert(!get('#preview img'));
  click('next');
  input('part','मैंने बच्चों को खेलते देखा।');
  click('next');
  input('part','खेल ज़रूरी है।');
  click('next');
  assert.match(get('#feedback').textContent,/क्यों/);
  input('part','खेल ज़रूरी है क्योंकि इससे मन हल्का होता है।');
  click('next');
  click('mode:read');
  await open('write', w.localStorage.getItem(key));
  assert.match(get('#preview').textContent,/मन हल्का/);
  assert.equal(data().drafts['essay-0'].step,3);
  for (const [g,count] of Object.entries({essay:5,article:5,formal:7,friend:7,story:6})) {
    input('genre',g);
    input('topic','2');
    input('own','खेल दिवस');
    for(let i=0;i<count;i++){
      input('part',i===0&&count===7?'school@example.org':'मेरा विचार है कि खेल ज़रूरी है।');
      if(g==='formal'&&i===3){
        input('part','तुम मेले की अनुमति दो।');
        click('probe');
        assert.match(get('#feedback').textContent,/आदर/);
        input('part','मैं मेले की अनुमति चाहती हूँ।');
      }
      if(g==='story'&&i===3){
        click('probe');
        assert.match(get('#feedback').textContent,/संवाद/);
      }
      click('next');
      if(get('#feedback')?.textContent)click('next');
    }
    assert.equal(w.document.querySelectorAll('[data-check]').length,4);
    if(count===7)assert.match(get('#preview').textContent,/प्रति: school@example.org\nविषय:/);
    get('[data-check]').click();
    click('step:1');
    input('part','संशोधन');
    assert.equal(data().drafts[g+'-2'].checks.length,0);
  }
  await open('formal',w.localStorage.getItem(key));
  assert.equal(get('#genre').value,'formal');
  click('mode:read');
  for(let b=0;b<4;b++){
    input('book',String(b));
    for(let i=0;i<5;i++){
      click('question:'+i);
      click('think');
      assert(get('#guess'));
      input('guess','मुझे लगता है कि यह बात सही है।');
      click('think');
      const best=w.eval('book().questions[questionIndex()][1]');
      click('clue:'+(best===1?2:1));
      assert(!get('#reason'));
      click('clue:'+best);
      click('compare');
      assert(!get('#work').textContent.includes('एक सम्भव उत्तर'));
      input('reason','उसके व्यवहार से पता चलता है कि वह सोच रही थी।');
      click('compare');
      assert(get('#work').textContent.includes('एक सम्भव उत्तर'));
    }
  }
  click('mode:sounds');
  click('ladder');
  assert.match(get('#notice').textContent,/आवाज़/);
  assert.equal(w.eval('pairs.length'),24);
  for(let id=0;id<48;id++){
    const q=w.eval('item('+id+')');
    assert(q.line.includes('___')&&q.right!==q.other);
  }
  const right=()=>Number(data().round.flip);
  const missed=data().round.queue[0];
  click('pick:'+(1-right()));
  assert.equal(data().round.queue.length,7);
  click('pick:'+right());
  click('nextWord');
  assert(data().stats[missed].miss);
  input('focus','दोबारा');
  assert.equal(data().round.queue[0],missed);
  click('pick:'+right());
  click('nextWord');
  assert.equal(data().stats[missed].miss,false);
  input('focus','मात्रा');
  assert(w.eval("state.round.queue.every(id=>item(id).type==='मात्रा')"));
  input('focus','अक्षर');
  assert(w.eval("state.round.queue.every(id=>item(id).type==='अक्षर')"));
  click('buildMode');
  for(let i=0;i<10;i++){
    assert(w.eval('buildWords[state.build.pos][0]+buildWords[state.build.pos][1]===buildWords[state.build.pos][5]'));
    const solution=Number(data().build.flip);
    click('build:'+(1-solution));
    assert(!data().build.done);
    click('build:'+solution);
    assert(data().build.done);
    click('advanceBuild');
  }
  const spoken=[];
  await open('aloud',w.localStorage.getItem(key),spoken);
  input('book','0');
  click('piece:0');
  assert(spoken[0].voice.localService);
  for(let p=0;p<2;p++){
    for(let line=1;line<7;line++)click('line:1');
    click('rate:2');
  }
  assert.equal(data().pass,2);
  assert(!get('article .big').textContent.includes('/'));
  click('listen');
  assert(spoken.at(-1).text.includes('तारा'));
  click('rate:2');
  assert.equal(data().logs[0].length,3);
  click('mode:read');
  assert(get('#work').textContent.includes('एक सम्भव उत्तर'));
  w.confirm=()=>true;
  click('reset');
  assert.deepEqual(data().drafts['essay-0'].parts,[]);
  console.log('Hindi Saathi OK · 5 writing paths, 20 questions, 10 matra builds, 48 word prompts, retries, 3 reading passes, audio fallback, reload and reset');
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>w?.close());
