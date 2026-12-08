// Regression check: choosing a community board shows every upcoming meeting of that board at full size and
// clickable, whatever filters are on (topics, ZIP radius, Hot only). Broke once when the Hot only check was
// placed ahead of the board check in visible().
// Usage: node build.js && python3 -m http.server 8765 -d public &  then  node tools/ui-checks/board-overrides-filters.js [url]
const {chromium}=require('playwright');const U=process.argv[2]||'http://localhost:8765/';
const FAKE={generated_at:'test',items:[]};
(async()=>{const b=await chromium.launch();let bad=0;
for(const sc of ['topics','topics+zip','zip-0.5mi','hotonly']){const p=await b.newPage({viewport:{width:1300,height:900}});
 await p.goto(U,{waitUntil:'networkidle'});
 if(sc==='hotonly'){// make one meeting Hot so the Hot only button appears
  const m=await p.evaluate(()=>{const x=MEETINGS.find(m=>m.d>=new Date().toISOString().slice(0,10)&&m.items.length);return{cb:x.cb,d:x.d,t:x.items[0]}});
  FAKE.items=[{item_id:'t',cb:m.cb,meeting_date:m.d,title:m.t,level:'hot',label:'High public interest',score:70,reasons:[]}];
  await p.route('**/hot_items.json',r=>r.fulfill({contentType:'application/json',body:JSON.stringify(FAKE)}));await p.goto(U,{waitUntil:'networkidle'})}
 await p.fill('#zip2',sc.includes('zip')?'11211':'');if(sc.includes('topics')){await p.click('#tiles button >> nth=1');await p.click('#tiles button >> nth=4')}
 await p.click('#go');await p.waitForTimeout(800);
 if(sc==='zip-0.5mi')await p.selectOption('#rad','0.5');
 if(sc==='hotonly'){await p.click('#hotonly');await p.waitForTimeout(300)}
 for(const cb of [301,308,101]){
  await p.evaluate(c=>{const f=[...document.querySelectorAll('#map path')].find(x=>x.__data__&&x.__data__.code===c);f.dispatchEvent(new MouseEvent('click',{bubbles:true}))},cb);await p.waitForTimeout(800);
  const r=await p.evaluate(cb=>{const t=new Date().toISOString().slice(0,10);const ps=[...document.querySelectorAll('rect.pin')].filter(e=>e.__data__.cb===cb&&e.__data__.d>=t);
   return{n:ps.length,dim:ps.filter(e=>e.style.opacity==='0.25'||+e.dataset.r<9).length,rows:document.querySelectorAll('#side .mt').length}},cb);
  let opens=true;if(r.n){const c=await p.evaluate(cb=>{const e=[...document.querySelectorAll('rect.pin')].find(x=>x.__data__.cb===cb&&x.style.opacity==='1');const q=e.getBoundingClientRect();return[q.x+q.width/2,q.y+q.height/2]},cb);
   await p.mouse.click(...c);await p.waitForTimeout(400);opens=await p.$eval('#pop',e=>!e.hidden);await p.keyboard.press('Escape')}
  const ok=r.dim===0&&r.rows===r.n&&opens;if(!ok)bad++;console.log(ok?'ok  ':'FAIL',sc,cb,JSON.stringify(r),'pin opens pop:',opens);
  await p.evaluate(c=>{const f=[...document.querySelectorAll('#map path')].find(x=>x.__data__&&x.__data__.code===c);f.dispatchEvent(new MouseEvent('click',{bubbles:true}))},cb);await p.waitForTimeout(300)}
 await p.close()}
await b.close();process.exit(bad?1:0)})();
