// Opens every link in data/shot_links.json in headless Chromium and records what loaded.
const {chromium}=require('playwright'); const fs=require('fs');
const links=JSON.parse(fs.readFileSync(process.argv[2]));
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader']});const res=[];
for(const L of links){const p=await b.newPage({viewport:{width:1280,height:900},locale:'en-US'});
 let r={id:L.id,url:L.url};
 try{const resp=await p.goto(L.url,{timeout:60000,waitUntil:'domcontentloaded'});r.status=resp?resp.status():null;
  await p.waitForTimeout(L.url.includes('google.com/maps')?6000:2500);
  r.final=p.url();
  r.h1=await p.evaluate(()=>{const h=[...document.querySelectorAll('h1')].map(e=>e.innerText.trim()).filter(Boolean);return h.join(' | ').slice(0,150)});
  r.title=(await p.title()).slice(0,120);
  r.feed=await p.evaluate(()=>[...document.querySelectorAll('a.hfpxzc')].slice(0,3).map(a=>a.getAttribute('aria-label')).join(' | '));
 }catch(e){r.error=String(e).slice(0,200)}
 console.log(JSON.stringify(r));res.push(r);await p.close();}
fs.writeFileSync(process.argv[3],JSON.stringify(res,null,1));await b.close();})();
