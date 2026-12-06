const {chromium}=require('playwright');
const [,, M, W]=process.argv;
(async()=>{const b=await chromium.launch();
let pg=await b.newPage({viewport:{width:1920,height:1080}});
await pg.goto('file://'+M+'/Slides.html');await pg.waitForTimeout(300);
const n=await pg.evaluate(()=>document.querySelectorAll('.slide').length);
for(let i=1;i<=n;i++){await pg.goto('file://'+M+'/Slides.html#'+i);await pg.reload();await pg.waitForTimeout(200);await pg.screenshot({path:`${W}/seg/slide${i}.png`});}
console.log(n,'slides');await b.close()})();
