const {chromium}=require('../skills/edu-motion-studio/scripts/node_modules/playwright');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const file=name=>pathToFileURL(process.argv[2]+'/'+name+'.html').href;

(async()=>{
  const browser=await chromium.launch({args:['--enable-unsafe-swiftshader']});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:390,height:844}});
    page.setDefaultTimeout(8000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    for(const topic of ['ellipse','contours']){
      await page.goto(file(topic));
      const math=topic==='ellipse';
      const original=await page.locator('#param').inputValue();
      await page.evaluate(()=>window.__study.seekFrame(24));
      assert.equal(await page.locator('#scrub').inputValue(),'24');
      await page.click('.try');
      assert.ok(await page.evaluate(()=>window.__study.active&&!document.body.classList.contains('film')));
      assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
      if(math){
        const before=await page.locator('svg polygon').getAttribute('points');
        await page.focus('#stage');
        await page.keyboard.press('ArrowLeft');
        assert.notEqual(await page.locator('svg polygon').getAttribute('points'),before);
        await page.fill('.answers input','1/0');
        await page.click('.check');
        assert.match(await page.locator('[role=status]').first().textContent(),/分母/);
        await page.fill('.answers input','5');
        await page.click('.check');
        await page.fill('.answers input','20/2');
      }else{
        await page.locator('.answers input').nth(1).check();
        await page.click('.check');
        assert.match(await page.locator('[role=status]').textContent(),/300/);
        await page.fill('#param','300');
        assert.match(await page.locator('#stats').innerText(),/300/);
      }
      await page.click('.check');
      assert.match(await page.locator('[role=status]').first().textContent(),/答對/);
      await page.click('.continue');
      assert.equal(await page.locator('#param').inputValue(),original);
      assert.equal(await page.locator('#scrub').inputValue(),'24');
      await page.evaluate(()=>window.__study.seekFrame(lesson.questions[0].frame-3));
      await page.click('#play');
      await page.waitForFunction(()=>window.__study.active);
      await page.evaluate(()=>window.__seek(8));
      assert.equal(await page.locator('#scrub').inputValue(),'240');
      assert.ok(!await page.locator('.practice').isVisible());
    }
    await page.goto(file('class'));
    const inner=page.frameLocator('iframe');
    await inner.locator('.try').click();
    await inner.locator('.answers input').fill('10');
    await inner.locator('.check').click();
    await page.waitForFunction(()=>document.querySelector('output').textContent.includes('完成 1/2'));
    await page.click('#read');
    await page.waitForFunction(()=>document.querySelector('iframe').contentWindow.document.querySelector('#scrub')?.value==='90');
    await page.evaluate(()=>window.scrollTo(0,document.body.scrollHeight));
    await page.waitForFunction(()=>document.querySelector('iframe').contentWindow.document.querySelector('#scrub')?.value==='630');
    await page.selectOption('select','1');
    await page.reload();
    assert.equal(await page.locator('select').inputValue(),'1');
    assert.match(await page.locator('output').innerText(),/完成 1\/2/);
    await page.addInitScript(()=>{
      window.values=JSON.parse(sessionStorage.getItem('mock')||'{}');
      window.API={LMSInitialize:()=>true,LMSGetValue:k=>values[k]||'',LMSCommit:()=>{sessionStorage.mock=JSON.stringify(values);return true;},LMSFinish:()=>true,
        LMSSetValue:(k,v)=>{window.values[k]=v;return true;}};
    });
    await page.goto(file('index'));
    await inner.locator('.try').click();
    await inner.locator('.answers input').fill('10');
    await inner.locator('.check').click();
    assert.equal(await page.evaluate(()=>values['cmi.core.score.raw']),'50');
    await page.selectOption('select','1');
    await page.reload();
    assert.equal(await page.locator('select').inputValue(),'1');
    assert.match(await page.locator('output').innerText(),/完成 1\/2/);
    await inner.locator('.try').click();
    await inner.locator('.answers input').nth(1).check();
    await inner.locator('#param').fill('300');
    await inner.locator('.check').click();
    assert.equal(await page.evaluate(()=>values['cmi.core.score.raw']),'100');
    assert.equal(await page.evaluate(()=>values['cmi.core.lesson_status']),'completed');
    await page.goto(file('map'));
    const station=await page.locator('h2').innerText();
    await page.click('button:last-child');
    assert.notEqual(await page.locator('h2').innerText(),station);
    await page.evaluate(()=>window.__seek(0));
    assert.equal(await page.locator('h2').innerText(),station);
    assert.deepEqual(errors,[]);
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
