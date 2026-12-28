// 離線驗收。對每個錨點取前一格、當格與下一格。
import assert from 'node:assert/strict';
import {join,parse} from 'node:path';
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright';

// SwiftShader can round an occasional fragment one colour level differently.
// Preserve exact DOM/geometry checks and exact pixels outside the rendered model.
async function sameFrame(page, first, replay) {
  if (first.equals(replay)) return true;
  return page.evaluate(async frames=>{
    const canvas=document.createElement('canvas');
    canvas.width=innerWidth; canvas.height=innerHeight;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const [a,b]=await Promise.all(frames.map(async data=>{
      const image=new Image();
      image.src='data:image/png;base64,'+data;
      await image.decode();
      ctx.drawImage(image,0,0);
      return ctx.getImageData(0,0,innerWidth,innerHeight).data;
    }));
    const bounds=renderer.domElement.getBoundingClientRect();
    const label=document.querySelector('#pin').getBoundingClientRect();
    let count=0;
    for (let i=0;i<a.length;i++) {
      if (a[i]===b[i]) continue;
      const pixel=i>>2, x=pixel%innerWidth, y=Math.floor(pixel/innerWidth);
      if (x<bounds.left || x>=bounds.right || y<bounds.top || y>=bounds.bottom
          || (x>=label.left && x<label.right && y>=label.top && y<label.bottom)
          || Math.abs(a[i]-b[i])>1 || ++count>bounds.width*bounds.height*.0001) return false;
    }
    return true;
  },[first.toString('base64'),replay.toString('base64')]);
}

async function check(browser,file) {
  const page=await browser.newPage({offline:true,viewport:{width:960,height:540}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if (/^https?:/.test(r.url())) errors.push(r.url());});
  await page.goto(pathToFileURL(file).href);
  assert.deepEqual(errors,[]);
  assert.ok(await page.evaluate(()=>window.__ready),'未就緒，請檢查 WebGL');
  const {topic,cues,frames,fps,parameter,model}=await page.evaluate(()=>lesson);
  if (model?.kind==='open') {
    const links=await page.locator('#credits a').evaluateAll(items=>items.map(a=>a.href));
    for (const field of ['project_url','asset_url','license_url','doi']) {
      assert.ok(links.includes(model.source[field]),'缺少來源連結 '+field);
    }
    assert.ok(await page.locator('#credits').isVisible());
  }
  const metric=()=>page.locator('#stats').textContent();
  await page.setViewportSize({width:390,height:844});
  for (let i=0;i<cues.length;i++) {
    await page.locator('nav button').nth(i).click();
    assert.equal(await page.locator('h2').textContent(),cues[i].title);
    assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth),'窄螢幕溢出');
  }
  const slider=page.locator('#param');
  const scrub=page.locator('#scrub');
  await scrub.fill(String(cues[2].frame));
  await slider.fill(String(parameter[2]));
  const first=await metric();
  await slider.fill(String(parameter[3]));
  if (topic==='magnet') {
    await scrub.fill(String(cues[3].frame));
    assert.match(await metric(),/0\.064/);
  } else {
    assert.notEqual(await metric(),first,topic+' 的參數沒有改變讀數');
  }
  const plot=page.locator('#stage');
  const {x,y,width,height}=await plot.boundingBox();
  const marker=()=>page.locator('svg circle').getAttribute('cx');
  const before=await marker();
  await page.mouse.move(x+width*.4,y+height*.5);
  await page.mouse.down();
  await page.mouse.move(x+width*.6,y+height*.55);
  await page.mouse.up();
  assert.notEqual(await marker(),before,'拖動沒有改變投影');
  await page.locator('#reset').click();
  assert.equal(await marker(),before);
  await page.locator('#reset').focus();
  await page.keyboard.press('ArrowLeft');
  assert.equal(await scrub.inputValue(),String(Math.max(0,(topic==='magnet'?cues[3]:cues[2]).frame-1)));
  await page.setViewportSize({width:960,height:540});

  async function inspect(f) {
    const state=await page.evaluate(t=>{
      window.__seek(t);
      if (document.body.dataset.style!==lesson.style) throw new Error('風格卡未套用');
      if (document.querySelector('nav').clientHeight || !document.querySelector('#folio').clientHeight)
        throw new Error('影片仍顯示講義控制或缺少段落標記');
      if (lesson.model?.kind==='open' && !document.querySelector('#pin').hidden) {
        const target=cues.filter(c=>c.frame<=frame).at(-1).target;
        const names={trachea:'trachea',bronchus:'right_main_bronchus',diaphragm:'diaphragm',
          lung:'left_anterior_bronchopulmonary_segment'};
        const obj=scene.getObjectByName(names[target]);
        const local=obj.worldToLocal(V(...scene.userData.anchor));
        const vertex=V(), pos=obj.geometry.attributes.position;
        let closest=Infinity;
        for (let i=0;i<pos.count;i++) closest=Math.min(closest,local.distanceTo(vertex.fromBufferAttribute(pos,i)));
        if (closest>1e-4) throw new Error('錨點偏離網格 '+target);
      }
      const dot=document.querySelector('svg circle');
      const pin=document.querySelector('#pin').getBoundingClientRect();
      const rect=document.querySelector('#stage').getBoundingClientRect();
      return {
        title:document.querySelector('h2').textContent,
        label:document.querySelector('#pin').textContent,
        box:[pin.x,pin.y,pin.width,pin.height],
        frame:Number(document.querySelector('#scrub').value),
        x:+dot.getAttribute('cx')/rect.width,y:+dot.getAttribute('cy')/rect.height,
        onScreen:pin.left>=rect.left && pin.right<=rect.right && pin.top>=rect.top && pin.bottom<=rect.bottom,
        triangles:renderer.info.render.triangles,
        fits:document.body.scrollWidth<=innerWidth && document.body.scrollHeight<=innerHeight+1,
        stats:document.querySelector('#stats').textContent
      };
    },f/fps);
    const active=cues.filter(c=>c.frame<=f).at(-1);
    const id=topic+' f'+f;
    assert.equal(state.frame,f,id);
    assert.equal(state.title,active?.title || '觀察模型',id);
    assert.ok(state.triangles>0,id+' 模型未繪製');
    assert.ok(state.fits,id+' 超出畫面');
    if (active) assert.ok(state.onScreen && state.x>=0 && state.x<=1 && state.y>=0 && state.y<=1,id+' 標籤或錨點超出模型區');
    assert.doesNotMatch(state.stats,/NaN|undefined|Infinity/);
    return state;
  }
  const targets=new Set([0,frames-1]);
  for (const {frame} of cues) {
    for (const n of [frame-1,frame,frame+1]) if (n>=0 && n<frames) targets.add(n);
  }
  for (const f of targets) {
    await inspect(f);
    if (shots) await page.screenshot({path:join(shots,parse(file).name,'frame-'+String(f).padStart(6,'0')+'.png')});
  }
  const sample=cues[2].frame;
  const expected=await inspect(sample);
  const image=await page.screenshot();
  await inspect(0);
  assert.ok(!await sameFrame(page,image,await page.screenshot()),topic+' 畫面沒有變化');
  assert.deepEqual(await inspect(sample),expected);
  assert.ok(await sameFrame(page,image,await page.screenshot()),topic+' 倒帶後畫面不一致');
  assert.deepEqual(errors,[]);
  console.log('✓',topic,targets.size,'個時間點，互動、投影與倒帶通過');
  await page.close();
}

const files=process.argv.slice(2);
const shots=files[0]==='--shots' ? files.splice(0,2)[1] : null;
assert.ok(files.length,'請指定單科 HTML');
const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']});
try { for(const file of files) await check(browser,file); }
finally { await browser.close(); }
