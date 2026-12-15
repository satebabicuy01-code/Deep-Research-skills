// Automated Google Maps captures (map/satellite) centred on coordinates; centre marker added later in Python.
const {chromium}=require('playwright');
const jobs=JSON.parse(require('fs').readFileSync(process.argv[2]));
(async()=>{const b=await chromium.launch();let ctx0=null; const ctx=await b.newContext({viewport:{width:2200,height:1200},locale:'en-US',deviceScaleFactor:1});
let p;
for(const j of jobs){ if(p) await p.close(); p=await ctx.newPage(); await ctx.clearCookies();
 const url=j.sat?`https://www.google.com/maps/@${j.lat},${j.lng},${j.m}m/data=!3m1!1e3?hl=en`:`https://www.google.com/maps/@${j.lat},${j.lng},${j.z}z?hl=en`;
 try{await p.goto(url,{timeout:60000});await p.waitForTimeout(8000);
 await p.screenshot({path:j.out,clip:{x:500,y:200,width:1200,height:800}});console.log('ok',j.out);}catch(e){console.log('ERR',j.out,e.message)}}
await b.close();})();
