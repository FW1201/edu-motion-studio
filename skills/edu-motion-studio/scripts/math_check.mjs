// 在離線瀏覽器檢查題目、作答、滑桿、倒帶與匯出畫面。
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright';

async function check(browser,file){
  const page=await browser.newPage({offline:true,viewport:{width:390,height:844}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
  await page.goto(pathToFileURL(file).href);
  assert.deepEqual(errors,[]);
  assert.ok(await page.evaluate(()=>window.__ready));
  const {rows,topic,initial,answer}=await page.evaluate(()=>lesson);
  const param=page.locator('#param'), scrub=page.locator('#scrub');
  const predict=page.locator('#predict'),submit=page.locator('form button');
  await predict.selectOption(rows.find(r=>r.answer!==answer).answer);
  await submit.click();
  assert.match(await page.locator('#feedback').textContent(),/推導/);
  await predict.selectOption(answer);
  await submit.click();
  assert.match(await page.locator('#feedback').textContent(),/答對/);
  for(const row of rows){
    await param.fill(String(row.n));
    assert.equal(await page.locator('#question').innerText(),row.question,topic);
    await page.locator('nav button').last().click();
    assert.equal(await page.locator('#formula').textContent(),row.formulas[3]);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),topic+' 手機版溢出');
    assert.doesNotMatch(await page.locator('svg').innerHTML(),/NaN|undefined|Infinity/);
  }
  await page.locator('#reset').click();
  assert.equal(await param.inputValue(),String(initial));
  await page.locator('#play').click();
  await page.waitForFunction(()=>+document.querySelector('#scrub').value>0);
  await page.locator('#play').click();
  await scrub.fill('360');
  assert.equal(await page.locator('h2').innerText(),'推導');
  await page.setViewportSize({width:1280,height:720});
  async function inspect(f){
    const result=await page.evaluate(frame=>{
      window.__seek(frame/lesson.fps);
      return {
        frame:+document.querySelector('#scrub').value,
        fits:document.body.scrollWidth<=innerWidth && document.body.scrollHeight<=innerHeight+1,
        controls:document.querySelector('nav').clientHeight,
        styled:document.body.dataset.style===lesson.style && document.querySelector('#folio').clientHeight>0,
        title:document.querySelector('h2').textContent,
        svg:document.querySelector('svg').innerHTML
      };
    },f);
    assert.equal(result.frame,f);
    assert.ok(!result.controls && result.styled, topic+' 影片風格或控制列有誤');
    assert.ok(result.fits,topic+' 影片版溢出');
    assert.equal(result.title,['預測','建構','推導','驗算'][Math.floor(f/180)]);
    assert.doesNotMatch(result.svg,/NaN|undefined|Infinity/);
    return result;
  }
  for (const f of [0,179,180,181,359,360,361,539,540,541,719])await inspect(f);
  const before=await inspect(423);
  const still=await page.screenshot();
  assert.notEqual((await inspect(0)).svg,before.svg);
  assert.deepEqual(await inspect(423),before);
  assert.ok(still.equals(await page.screenshot()),topic+' 重播不一致');
  assert.deepEqual(errors,[]);
  console.log('✓',topic,'離線、作答、手機版、參數與重播');
  await page.close();
}
const files=process.argv.slice(2);
assert.ok(files.length,'請指定數學 HTML');
const browser=await chromium.launch({args:['--hide-scrollbars']});
try{for(const file of files)await check(browser,file);}
finally{await browser.close();}
