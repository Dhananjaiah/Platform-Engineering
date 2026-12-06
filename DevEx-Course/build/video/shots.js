const {chromium}=require('playwright');
const M='/home/user/platform-engineering/DevEx-Course/Module01-Platform-Mindset/';
(async()=>{const b=await chromium.launch();
let pg=await b.newPage({viewport:{width:1920,height:1080}});
await pg.goto('file://'+M+'Slides.html');await pg.waitForTimeout(300);
const n=await pg.evaluate(()=>document.querySelectorAll('.slide').length);
for(let i=1;i<=n;i++){await pg.goto('file://'+M+'Slides.html#'+i);await pg.reload();await pg.waitForTimeout(250);await pg.screenshot({path:`seg/slide${i}.png`});}
pg=await b.newPage({viewport:{width:1500,height:900}});
await pg.goto('file://'+M+'demo.html');await pg.waitForTimeout(500);
const steps=await pg.$$('section.step');
for(let i=0;i<steps.length;i++){await steps[i].screenshot({path:`seg/step${i+1}.png`});}
console.log(n,steps.length);await b.close()})();
