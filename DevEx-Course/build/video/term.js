const {chromium}=require('playwright');const fs=require('fs');
const frames=JSON.parse(fs.readFileSync(process.argv[2]));
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1920,height:1080}});
for(const f of frames){await pg.setContent(f.html);await pg.screenshot({path:f.png});}
await b.close();console.log(frames.length,'frames')})();
