// Offline film QA. Review static intervals with the lesson plan before changing intentional holds.
import { chromium, firefox } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const [file,out,...options]=process.argv.slice(2);
const portrait=options.includes('--portrait'), ff=options.includes('--firefox');
const step=options.includes('--step')?Number(options[options.indexOf('--step')+1]):.5;
if(!file||!out||!(step>=.05&&step<=10)) throw Error('lesson_review.mjs lesson.html folder [--portrait] [--firefox] [--step 0.5]');
const [width,height]=portrait?[540,960]:[960,540];
const browser=await (ff?firefox:chromium).launch(ff?{}:{args:['--enable-unsafe-swiftshader','--hide-scrollbars']});
try{
  const page=await browser.newPage({offline:true,viewport:{width,height}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(pathToFileURL(file).href);
  await page.waitForFunction(()=>window.__ready,null,{timeout:12000});
  const duration=await page.evaluate(async()=>{await document.fonts.ready;return window.__duration;});
  if(!Number.isFinite(duration)||duration<=0||duration/step>1000)throw Error('請調整間隔，每次最多 1001 格');
  const report={browser:ff?'firefox':'chromium',width,height,duration,step,errors,frames:[],holds:[]};
  const tiles=[];
  const inspector=await browser.newPage({offline:true});
  const count=Math.ceil(duration/step);
  let lastMotion=0;
  for(let i=0;i<=count;i++){
    const t=Math.min(i*step,duration);
    const bounds=await page.evaluate(time=>{
      window.__seek(time);
      const nodes=document.querySelectorAll('h1,h2,.film-title,#formula,p,#pin,#stats,#note,#credit-line,#folio b,#folio span,#src,#stage');
      const rects=[...nodes].filter(el=>el.getBoundingClientRect().width&&el.textContent.trim()).map(el=>{
        const r=el.getBoundingClientRect();
        return {id:el.id||el.className||el.tagName,x:r.x,y:r.y,r:r.right,b:r.bottom};
      });
      return rects;
    },t);
    const warnings=[];
    for(const [n,r] of bounds.entries()){
      if(r.x< -1 || r.y< -1 || r.r>width+1 || r.b>height+1)errors.push(t+'s 超出畫面 '+r.id);
      if(portrait&&r.id!=='stage'&&(r.x<.055*width||r.r>.90*width||r.y<.08*height||r.b>.82*height))
        warnings.push('平台安全區 '+r.id);
      for(const other of bounds.slice(0,n)){
        if([r.id,other.id].includes('pin')&&[r.id,other.id].includes('stage'))continue;
        if(Math.min(r.r,other.r)-Math.max(r.x,other.x)>2 && Math.min(r.b,other.b)-Math.max(r.y,other.y)>2)
          warnings.push('核對 '+r.id+' / '+other.id);
      }
    }
    if(i===0||i===count||Math.floor(i*12/count)!==Math.floor((i-1)*12/count)){
      tiles.push({t,src:'data:image/jpeg;base64,'+(await page.screenshot({type:'jpeg',quality:84})).toString('base64')});
    }
    const png=(await page.screenshot()).toString('base64');
    const {delta,spread}=await inspector.evaluate(async data=>{
      const image=new Image();image.src='data:image/png;base64,'+data;await image.decode();
      const canvas=document.createElement('canvas');
      canvas.width=120;canvas.height=90;
      const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0,120,90);
      const rgba=ctx.getImageData(0,0,120,90).data;
      let delta=0,sum=0,sq=0;
      for(let k=0;k<rgba.length;k+=4){
        const v=(rgba[k]+2*rgba[k+1]+rgba[k+2])/4;
        sum+=v;sq+=v*v;
        if(window.prev)for(let j=k;j<k+3;j++)delta+=Math.abs(rgba[j]-window.prev[j]);
      }
      window.prev=rgba;
      return {delta:delta/32400,spread:Math.sqrt(Math.max(0,sq/10800-(sum/10800)**2))};
    },png);
    if(spread<2)warnings.push('近乎空白');
    if(delta>.15||i===count){
      const end=delta>.15?(i-1)*step:t;
      if(end-lastMotion>=2)report.holds.push([lastMotion,end]);
      lastMotion=t;
    }
    report.frames.push({t,delta,warnings});
  }
  const review=await inspector.evaluate(async({tiles,w,h})=>{
    const canvas=document.createElement('canvas');
    canvas.width=w*4;canvas.height=(h+28)*Math.ceil(tiles.length/4);
    const c=canvas.getContext('2d');c.fillStyle='#112332';c.fillRect(0,0,canvas.width,canvas.height);
    const stack=document.createElement('canvas');stack.width=w*2;stack.height=h*2;
    const s=stack.getContext('2d');
    for(const [i,tile] of tiles.entries()){
      const img=new Image();img.src=tile.src;await img.decode();
      const x=i%4*w,y=Math.floor(i/4)*(h+28);
      c.drawImage(img,x,y,w,h);
      c.fillStyle='white';c.font='16px monospace';c.fillText(tile.t.toFixed(2)+' s',x+8,y+h+19);
      s.globalAlpha=1/(i+1);s.drawImage(img,0,0,w*2,h*2);
    }
    return [canvas,stack].map(x=>x.toDataURL().split(',')[1]);
  },{tiles,w:portrait?216:384,h:portrait?384:216});
  fs.mkdirSync(out,{recursive:true});
  ['frames','trail'].forEach((name,i)=>fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(review[i],'base64')));
  fs.writeFileSync(path.join(out,'review.json'),JSON.stringify(report,null,2));
  console.log(report.browser,report.frames.length,'格，需目視',report.frames.filter(x=>x.warnings.length).length,'格，近靜止',report.holds.length,'段，錯誤',errors.length);
  if(errors.length)process.exitCode=1;
}finally{await browser.close();}
