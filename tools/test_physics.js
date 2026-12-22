// Run from the repository root. Exercise the actual page controls and storage shim.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {JSDOM} = require('jsdom');
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function check(name) {
  const key = name+'-progress-v1';
  const html = fs.readFileSync(name+'.html','utf8');
  async function open(saved) {
    const dom = new JSDOM(html, {
      url:'https://example.org/'+name+'.html', runScripts:'dangerously', pretendToBeVisual:true,
      beforeParse(w) { w.localStorage.setItem(key, saved); }
    });
    await wait(50);
    return dom.window;
  }
  let w = await open(JSON.stringify({marks:{6:2},notes:{6:'working'}}));
  const el = selector => w.document.querySelector(selector);
  const click = selector => el(selector).click();
  const choose = (i,n) => { w.Math.random = () => (i+0.5)/n; };
  const lab = [...w.document.querySelectorAll('.labcard p')].map(p=>p.textContent);
  assert.equal(lab.length,40);
  assert.equal(w.document.querySelectorAll('.qcard').length,15);
  const answer = (n,value) => assert.ok(lab[n-1].includes(String(value)),n+' expected '+value);
  click('.labcard input');
  assert.equal(el('#tiers small').textContent,'1 of 10');
  if (name==='electromagnets') {
    const mean = xs=>xs.reduce((x,y)=>x+y)/xs.length;
    const lesson = w.document.querySelectorAll('.lesson')[2].textContent;
    assert.ok(lesson.includes('= '+mean([5,7,6])+' clips'));
    assert.ok(lesson.includes('to '+mean([9,11,10])));
    assert.ok(lesson.includes('require '+2*mean([5,7,6])));
    const sol=w.eval('WORDS[0].sol.join(" ")');
    for (const xs of [[7,11,9],[12,15,18]]) {
      assert.ok(sol.includes(xs.reduce((x,y)=>x+y)+' ÷ 3 = '+mean(xs)));
    }
    assert.ok(sol.includes('is '+2*mean([7,11,9])));
    answer(21,mean([3,8,7]));
    answer(21,Math.max(3,8,7)-Math.min(3,8,7));
    const cases = {
      plotter:[{amps:1,reverse:true},{amps:2,turns:12,iron:true},{amps:1,turns:8,iron:true},{amps:2,reverse:true}],
      bench:[{power:true,supply:true},{power:true},{power:true,supply:true,jam:true},{supply:true}]
    };
    for(const [id,solutions] of Object.entries(cases)) {
      solutions.forEach((settings,i)=>{
        choose(i,4);
        click('#'+id+'Ask');
        const button=el('#'+id+'Quiz [data-check]');
        button.click();
        assert.equal(button.disabled,false);
        for(const [field,value] of Object.entries(settings)) {
          const control=el('#'+field);
          if(value===true) control.click();
          else {
            control.value=value;
            control.dispatchEvent(new w.Event('change'));
          }
        }
        button.click();
        assert.ok(button.disabled);
      });
    }
  } else {
    const out=60/15, back=60/(45-25);
    const values=[80/10,12*5,24/3,54/3.6,7.5*3.6,60,15,25-15,45,null,
      out,back,60-back*10,60+back*10,2*60,2400/480,18/(24/60),72/3.6*45,3000/2.5/60,6*5+2*10,
      '8/3','24/7',25+24/back,5+60/3,(130-50)/(32-12),'30/7',45/(90/60-1),
      '10:33',8*15/(5*4),null,120/3-15-20,60/(120/4-25),2*60/(back+2),
      25+30/back-30/out,null,144/(72/6+72/12),(6+12)/2,300/15*3.6,5*40/(5-3),20/20];
    values.forEach((v,i)=>{if(v!==null) answer(i+1,v);});
    assert.equal(120/45,8/3);
    assert.equal(120/35,24/7);
    assert.equal(900/(600/5+60+300/10),30/7);
    assert.equal(9*60+48+27/36*60,10*60+33);
    ['steady','stop','back','slow'].forEach((journey,i)=>{
      choose(i,4);
      const preset='[data-journey="'+journey+'"]';
      click(preset);
      click('#jPuzzle');
      click('#jCheck');
      assert.equal(el('#jCheck').disabled,false);
      click(preset);
      click('#jCheck');
      assert.ok(el('#jCheck').disabled);
    });
    [72/3.6,15*3.6,30/(20/60),400/50,25*4*60].forEach((value,i)=>{
      choose(i,5);
      click('#svPuzzle');
      el('#svIn').value=value;
      click('#svCheck');
      assert.ok(el('#svCheck').disabled);
    });
  }
  await wait(480);
  const saved=w.localStorage.getItem(key);
  const expected=name==='speed'?9:8;
  assert.equal(JSON.parse(saved).puzzles,expected);
  assert.equal(JSON.parse(w.localStorage.getItem('hub-progress-v1'))[name].marks,2);
  w.close();
  w=await open(saved);
  assert.ok(el('.labcard input').checked);
  assert.equal(el('[data-note="6"]').value,'working');
  assert.equal(el('#s-puzzles').textContent,String(expected));
  w.close();
  console.log(name,expected,'puzzles, arithmetic, ladder, saved work and hub marks OK');
}
check('electromagnets').then(()=>check('speed')).catch(e=>{console.error(e);process.exit(1);});
