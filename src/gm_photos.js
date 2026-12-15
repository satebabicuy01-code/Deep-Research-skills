// Opens a Google Maps place, opens its photo viewer and saves the first N photos (full screenshots) + contributor/date meta.
// usage: node gm_photos.js "<query>" <outprefix> <N>
const {chromium}=require('playwright');
const [q,out,N]=[process.argv[2],process.argv[3],+(process.argv[4]||4)];
(async()=>{const b=await chromium.launch();
const p=await b.newPage({locale:'en-US',viewport:{width:1280,height:900}});
await p.goto('https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(q)+'&hl=en',{timeout:60000});await p.waitForTimeout(5000);
const h1=await p.evaluate(()=>document.querySelector('h1')?.innerText||null);
const btn=await p.$('button[jsaction*="heroHeaderImage"]')||await p.$('button[aria-label^="Photo of"]');
const meta=[];
if(btn){await btn.click();await p.waitForTimeout(5000);
 for(let i=0;i<N;i++){
  const m=await p.evaluate(()=>{const t=document.body.innerText.split('\n').map(s=>s.trim()).filter(Boolean);const k=t.findIndex(s=>/^(Photo|Video) - /.test(s)||/^(Photo|Video) · /.test(s));return k>=0?t.slice(Math.max(0,k-2),k+1).join(' / '):t.slice(0,6).join(' / ')});
  const f=`${out}_${i}.png`;await p.screenshot({path:f});meta.push({i,file:f,meta:m,url:p.url()});
  await p.keyboard.press('ArrowRight');await p.waitForTimeout(3500);}
}
console.log(JSON.stringify({q,h1,photos:meta}));await b.close();})();
