const {chromium}=require('playwright');
const jobs=JSON.parse(require('fs').readFileSync(process.argv[2]));
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1400,height:900},locale:'en-US',deviceScaleFactor:2});
for(const j of jobs){const p=await ctx.newPage();
 try{await p.goto(j.url,{timeout:60000});await p.waitForTimeout(j.wait||7000);
 // hide UI chrome
 await p.addStyleTag({content:'#omnibox-container,#gb,.app-viewcard-strip,.scene-footer-container,#vasquette .Hk4XGb,.ZiieLd,div[role=navigation],.yHc72,.Ldcx4d,.qhqMqd,.app-horizontal-widget-holder{display:none!important}'}).catch(()=>{});
 await p.waitForTimeout(1500);
 await p.screenshot({path:j.out}); console.log('ok',j.out,p.url().slice(0,90));}catch(e){console.log('ERR',j.out,e.message)}
 await p.close();}
await b.close();})();
