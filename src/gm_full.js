const {chromium}=require('playwright');
const qs=JSON.parse(require('fs').readFileSync(process.argv[2]));const out=process.argv[3];
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1280,height:1000},locale:'en-US'});const res=[];
for(const q of qs){const p=await ctx.newPage();
try{await p.goto('https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(q)+'&hl=en',{timeout:60000});await p.waitForTimeout(5000);
 for(let i=0;i<6;i++){await p.evaluate(()=>{const s=document.querySelector('div.m6QErb.DxyBCb');if(s)s.scrollTop=s.scrollHeight;});await p.waitForTimeout(700);}
 const u=p.url();const m=u.match(/!3d(-?[\d.]+)!4d(-?[\d.]+)/)||u.match(/@(-?[\d.]+),(-?[\d.]+)/);
 const t=await p.evaluate(()=>document.querySelector('div[role=main]')?.innerText||'');
 res.push({q,url:u.split('?')[0],lat:m?+m[1]:null,lng:m?+m[2]:null,text:t});
 console.log('##',q,'|',m?m[1]+','+m[2]:'', '|',t.split('\n').filter(Boolean).slice(0,4).join(' / '));
}catch(e){console.log('ERR',q,e.message)} await p.close();}
require('fs').writeFileSync(out,JSON.stringify(res,null,1));await b.close();})();
