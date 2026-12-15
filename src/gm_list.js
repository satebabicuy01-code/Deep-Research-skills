const {chromium}=require('playwright');
const q=process.argv[2]; const out=process.argv[3]; const center=process.argv[4]||'';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:1000},locale:'en-US'});
let url='https://www.google.com/maps/search/'+encodeURIComponent(q)+(center?'/@'+center+',14z':'')+'?hl=en';
await p.goto(url,{timeout:60000}); await p.waitForTimeout(5000);
let last=-1,st=0; for(let i=0;i<40;i++){const n=await p.evaluate(()=>{const s=document.querySelector('div[role=feed]');if(s)s.scrollTop=s.scrollHeight;return document.querySelectorAll('div.Nv2PK').length;});await p.waitForTimeout(1300);if(n===last){if(++st>=3)break;}else st=0;last=n;}
const items=await p.evaluate(()=>[...document.querySelectorAll('div.Nv2PK')].map(d=>{const a=d.querySelector('a.hfpxzc');const h=a?.href||'';const m=h.match(/!3d(-?[\d.]+)!4d(-?[\d.]+)/);
 return {name:a?.getAttribute('aria-label'),lat:m?+m[1]:null,lng:m?+m[2]:null,rating:d.querySelector('.MW4etd')?.innerText,reviews:d.querySelector('.UY7F9')?.innerText,info:d.innerText.split('\n').slice(1,5).join(' | '),href:h.split('?')[0]};}));
if(!items.length){const t=await p.evaluate(()=>document.querySelector('div[role=main]')?.innerText.slice(0,800));console.log('SINGLE',p.url(),t?.replace(/\n+/g,' | '));}
require('fs').writeFileSync(out,JSON.stringify(items,null,1));
console.log(q,items.length); for(const x of items.slice(0,40))console.log(' -',x.name,'|',x.rating,x.reviews,'|',x.lat,x.lng,'|',(x.info||'').slice(0,90));
await b.close();})();
