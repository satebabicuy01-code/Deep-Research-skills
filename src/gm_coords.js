const {chromium}=require('playwright');
const qs=JSON.parse(require('fs').readFileSync(process.argv[2]));const out=process.argv[3];
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1280,height:900},locale:'en-US'});const res=[];
const p=await ctx.newPage();
for(const q of qs){try{await p.goto('https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(q)+'&hl=en',{timeout:60000});await p.waitForTimeout(4500);
 const u=p.url();let m=u.match(/!3d(-?[\d.]+)!4d(-?[\d.]+)/);let name=null,cat=null,rating=null;
 if(m){const t=await p.evaluate(()=>document.querySelector('div[role=main]')?.innerText||'');const L=t.split('\n').map(s=>s.trim()).filter(Boolean);name=L[1];rating=L[2];cat=L[3];}
 else{const f=await p.evaluate(()=>{const a=document.querySelector('a.hfpxzc');return a?{h:a.href,n:a.getAttribute('aria-label')}:null});if(f){m=f.h.match(/!3d(-?[\d.]+)!4d(-?[\d.]+)/);name=f.n;}}
 res.push({q,name,lat:m?+m[1]:null,lng:m?+m[2]:null,rating,cat});console.log(q,'=>',name,m?m[1]+','+m[2]:'NONE',cat||'');
}catch(e){console.log('ERR',q)}}
require('fs').writeFileSync(out,JSON.stringify(res,null,1));await b.close();})();
