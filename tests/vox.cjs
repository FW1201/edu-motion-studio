const {chromium}=require('../skills/edu-motion-studio/scripts/node_modules/playwright');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');

(async()=>{
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({offline:true,viewport:{width:960,height:540}});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    await page.goto(pathToFileURL(process.argv[2]).href);
    await page.waitForFunction(()=>window.__ready);
    assert.equal(await page.evaluate(()=>window.__duration),27);
    for(const size of [{width:960,height:540},{width:390,height:844}]){
      await page.setViewportSize(size);
      const frame=t=>page.evaluate(t=>window.__seek(t),t);
      await frame(1.9);
      assert.equal(await page.locator('#ring').isVisible(),false);
      assert.match(await page.locator('h1').textContent(),/比較陡/);
      await frame(6);
      const pose=()=>page.evaluate(()=>[...document.querySelectorAll('main *')].map(el=>[
        el.style.cssText, el.getBoundingClientRect().toJSON(), el.textContent
      ]));
      const first=await pose(), path=process.argv[2]+'.'+size.width;
      await page.screenshot({path:path+'.first.png'});
      for(const [t,x] of [[6,.22],[16,.79],[27,.22]]){
        await frame(t);
        assert.ok(await page.locator('#ring').isVisible());
        const [ring,photo,box]=await Promise.all(['#ring','img','#window'].map(s=>page.locator(s).boundingBox()));
        assert.ok(Math.abs((ring.x+.5*ring.width-photo.x)/photo.width-x)<.002);
        assert.ok(ring.x>=box.x&&ring.x+ring.width<=box.x+box.width);
      }
      await frame(6);
      assert.deepEqual(await pose(),first,'seek must restore every layer');
      await page.screenshot({path:path+'.replay.png'});
      assert.equal(await page.locator('nav').isVisible(),false);
    }
    assert.deepEqual(errors,[]);
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
