const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all([[390,844,'light'],[390,844,'dark'],[1440,900,'light'],[1440,900,'dark']].map(async([w,h,c])=>{const x=await b.newContext({viewport:{width:w,height:h},colorScheme:c,ignoreHTTPSErrors:false});const p=await x.newPage();
try{const r=await p.goto('https://github.com/arnenoori/gto-poker-bot',{waitUntil:'load',timeout:45000});console.log(w,c,r.status(),await p.title(),await p.evaluate(()=>document.documentElement.scrollHeight));
await p.waitForTimeout(1500);await p.screenshot({path:`gh-${w}-${c}.png`,fullPage:true})}catch(e){console.log(w,c,e.message.slice(0,200))}}));await b.close()})()
