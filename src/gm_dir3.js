const {chromium}=require('playwright');
const q=process.argv[2]; const out=process.argv[3];
async function scrollAll(p){let last=-1,stable=0;
  for(let i=0;i<100;i++){
    const n=await p.evaluate(()=>{const s=document.querySelector('div.m6QErb.DxyBCb');if(s)s.scrollTop=s.scrollHeight;return document.querySelectorAll('div.Nv2PK[role=article]').length;});
    await p.waitForTimeout(1300);
    if(n===last){stable++; if(stable>=3)break;} else stable=0; last=n;}
}
async function grab(p){return await p.evaluate(()=>[...document.querySelectorAll('div.Nv2PK[role=article]')].map(d=>{
  const name=d.querySelector('.qBF1Pd')?.innerText; const lines=d.innerText.split('\n').map(s=>s.trim()).filter(Boolean);
  return {name,lines:lines.slice(1,6).join(' | ')};}));}
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:1000},locale:'en-US'});
await p.goto('https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(q)+'&hl=en',{timeout:60000});
await p.waitForTimeout(5000);
const va=p.getByText('View all',{exact:true}); if(!(await va.count())){console.log('no directory');await b.close();return;}
await va.first().click(); await p.waitForTimeout(4000);
const chips=await p.evaluate(()=>[...document.querySelectorAll('button')].map(b=>b.innerText).filter(t=>/^[A-Za-z &]+\n\d+$/.test(t)));
console.log('chips',chips.join(' ; ').replace(/\n/g,'='));
const res={chips,all:[]};
await scrollAll(p); res.all=await grab(p);
for(const c of chips){
  const btn=p.locator('button').filter({hasText:c.split('\n')[0]}).first();
  await btn.click(); await p.waitForTimeout(3000); await scrollAll(p);
  res[c.split('\n')[0]]=(await grab(p)).map(x=>x.name);
  await btn.click(); await p.waitForTimeout(3000);
}
require('fs').writeFileSync(out,JSON.stringify(res,null,1));
console.log(q,Object.entries(res).filter(([k])=>k!=='chips').map(([k,v])=>k+':'+v.length).join(', '));
await b.close();})();
