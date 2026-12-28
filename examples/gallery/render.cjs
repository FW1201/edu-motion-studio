// Render real lesson frames at fixed timestamps. Run from the repository root.
const {chromium}=require('../../skills/edu-motion-studio/scripts/node_modules/playwright');
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url');
const {execFileSync}=require('node:child_process');
const dir=path.resolve(process.argv[2]);
const jobs={
  cover:[1800,900,1,1],
  wave:[864,432,96,16],
  seeds:[1600,800,1,1],
  vox:[832,468,48,10],
  puppet:[832,468,84,12]
};
(async()=>{
 const browser=await chromium.launch();
 try{
  for(const [name,[width,height,count,fps]] of Object.entries(jobs)){
    if(process.argv[3]&&process.argv[3]!==name)continue;
    const out=path.join(dir,name+'-frames');
    fs.mkdirSync(out,{recursive:true});
    const page=await browser.newPage({viewport:{width,height},offline:true});
    page.on('pageerror',console.error);
    const file=path.join(dir,name+'.html');
    if(['cover','wave','seeds'].includes(name)) fs.copyFileSync(path.join(__dirname,name+'.html'),file);
    await page.goto(pathToFileURL(file).href);
    await page.waitForFunction(()=>window.__ready);
    await page.evaluate(()=>document.fonts.ready);
    for(let i=0;i<count;i++){
      const t=i/fps;
      await page.evaluate(t=>window.__seek(t),name==='vox'?(t<2?2.2:Math.min(6.6,4.5+t-2)):t);
      await page.screenshot({path:path.join(out,String(i).padStart(3,'0')+'.png')});
    }
    await page.close();
    execFileSync('ffmpeg',['-loglevel','error','-y','-framerate',String(fps),'-i',path.join(out,'%03d.png'),
        '-frames:v',String(count),'-c:v',count===1?'libwebp':'libwebp_anim','-loop','0','-quality',count===1?'95':'82',path.join(__dirname,name+'.webp')]);
    console.log(name);
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
