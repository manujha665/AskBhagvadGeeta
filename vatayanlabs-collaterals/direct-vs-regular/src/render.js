const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:1200}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file:///home/user/AskBhagvadGeeta/vatayanlabs-collaterals/direct-vs-regular/src/collaterals.html');
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const ids=await p.$$eval('section.s',ns=>ns.map(n=>n.id));
for(const id of ids){await p.locator('#'+id).screenshot({path:'images/'+id+'.png'});
 const ov=await p.$eval('#'+id,n=>{const r=n.getBoundingClientRect();let bad=[];n.querySelectorAll('*').forEach(c=>{const q=c.getBoundingClientRect();if(q.width&&(q.right>r.right+1||q.bottom>r.bottom+1))bad.push(c.tagName+'.'+c.className)});return bad.slice(0,4)});
 console.log(id, ov.length?'OVERFLOW '+ov.join(','):'ok');}
console.log(await p.evaluate(()=>getComputedStyle(document.querySelector('h1')).fontFamily), await p.evaluate(()=>document.fonts.check('800 40px Inter')));
await b.close()})();
