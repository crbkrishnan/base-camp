// Run from the repository root with node tools/test_musculoskeletal.js.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {JSDOM} = require('jsdom');
const html = fs.readFileSync('musculoskeletal.html','utf8');
const wait = ms => new Promise(resolve=>setTimeout(resolve,ms));
const key = 'musculoskeletal-progress-v1';

async function open(saved){
  const dom = new JSDOM(html,{
    runScripts:'dangerously',pretendToBeVisual:true,url:'https://example.org/musculoskeletal.html',
    beforeParse(w){ if(saved) w.localStorage.setItem(key,saved); }
  });
  await wait(80);
  return dom.window;
}

async function check(){
  let w=await open();
  const el=selector=>w.document.querySelector(selector);
  const all=selector=>[...w.document.querySelectorAll(selector)];
  const click=selector=>el(selector).click();
  const select=(id,index,total)=>{
    w.Math.random=()=>(index+0.5)/total;
    click('#'+id+'Ask');
    const button=el('#'+id+'Quiz button');
    button.click();
    assert.equal(button.disabled,false,'Unsolved at start');
    return button;
  };
  const solve=button=>{
    button.click();
    assert.ok(button.disabled,'Puzzle solved');
    button.click(); // a second click must not earn another point
  };
  const pull=(name,n=1)=>{
    el('#muscle').value=name;
    el('#muscle').dispatchEvent(new w.Event('change'));
    for(let i=0;i<n;i++) click('#pull');
  };
  assert.equal(all('.vid').length,6);
  assert.equal(all('.lesson').length,6);
  assert.equal(all('.lesson figure').length,1);
  assert.equal(all('.qcard').length,15);
  assert.equal(all('.labcard').length,40);
  assert.equal(all('.paper').length,4);
  const boneKeys=all('#boneKeys button');
  assert.equal(boneKeys.length,12);
  boneKeys.forEach((key,i)=>{
    const button=select('bone',i,12);
    boneKeys[(i+1)%12].click();
    button.click();
    assert.ok(!button.disabled);
    key.click();
    assert.ok(el('#boneFact').textContent.startsWith(key.textContent));
    assert.ok(el('#skeletonView [stroke="#af362d"]'));
    solve(button);
  });
  const actions=[
    ()=>pull('Biceps',2),
    ()=>pull('Triceps',3),
    ()=>{click('#cut');pull('Biceps');},
    ()=>{click('#cut');pull('Triceps');},
    ()=>{pull('Biceps');pull('Triceps');},
    ()=>{pull('Triceps');pull('Biceps');}
  ];
  actions.forEach((action,i)=>{
    const button=select('arm',i,6);
    action();
    const expected=[90-2*15,90+3*15,90,90,90,90][i];
    assert.ok(el('#armView').textContent.includes(expected+'°'));
    solve(button);
  });
  assert.equal(el('#s-puzzles').textContent,'18');
  pull('Triceps',10);
  assert.ok(el('#armView').textContent.includes('165°'));
  pull('Biceps',12);
  assert.ok(el('#armView').textContent.includes('45°'));
  const answers=all('.labcard p').map(p=>p.textContent);
  const values=[91,95,93];
  for(const [i,x] of [[18,130-80],[25,(150-70)/2],[26,values.reduce((a,b)=>a+b)/3],
    [26,Math.max(...values)-Math.min(...values)],[34,160-100+2*(140-100)],[34,160-100]]){
    assert.ok(answers[i-1].includes(x+'°'));
  }
  assert.ok(all('.lesson')[4].textContent.includes((140-90)+'°'));
  const changes=[155-95,125-95];
  const marks=all('#w13 li');
  [...changes,changes[0]+changes[1]].forEach((n,i)=>assert.ok(marks[i].textContent.includes(n+'°')));
  [1,2,0,3,1].forEach((v,i)=>click('[data-mcq="'+(i+1)+'"] [data-i="'+v+'"]'));
  for(let n=6;n<=15;n++) click('[data-mark="'+n+'"][data-v="'+(n<=10?2:3)+'"]');
  click('.labcard input');
  click('[data-lesson="0"]');
  el('[data-note="6"]').value='heart and lungs';
  el('[data-note="6"]').dispatchEvent(new w.Event('input',{bubbles:true}));
  await wait(600);
  const saved=w.localStorage.getItem(key);
  const row=JSON.parse(w.localStorage.getItem('hub-progress-v1')).musculoskeletal;
  assert.deepEqual([row.subject,row.marks,row.puzzles,row.lessons],['biology',30,18,1]);
  w.close();
  w=await open(saved);
  assert.ok(el('.labcard input').checked);
  assert.equal(el('#tiers small').textContent,'1 of 10');
  assert.equal(el('[data-note="6"]').value,'heart and lungs');
  assert.equal(el('#s-puzzles').textContent,'18');
  assert.ok(el('#s-marks').textContent.startsWith('30'));
  w.close();
  console.log('12 bone puzzles, 6 elbow puzzles, arithmetic, 40 ladder cards, /30 scoring, hub and reload OK');
}
check().catch(error=>{console.error(error);process.exit(1);});
