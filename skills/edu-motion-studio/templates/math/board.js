const $=selector=>document.querySelector(selector);
const svg=$('svg'), param=$('#param'), scrub=$('#scrub'), play=$('#play');
const {topic,rows,initial,fixed:c,fps,duration}=lesson;
document.body.dataset.style=lesson.style;
$('#folio b').textContent={ellipse:'解析幾何',pyramid:'空間幾何',sequence:'數列與級數',
  quadratic:'二次函數',derivative:'微積分'}[topic];
const split={ellipse:3,pyramid:5,derivative:3,quadratic:3,sequence:5}[topic];
$('.film-title').textContent=(lesson.reference?.layout==='center'||innerWidth<innerHeight)?lesson.title:lesson.title.slice(0,split)+'\n'+lesson.title.slice(split);
const last=fps*duration-1;
const ink='var(--ink)', dim='var(--ink-2)', grid='var(--grid-major)';
const blue='var(--primary)', gold='var(--accent)', green='var(--accent-2)';
const clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>(1-Math.cos(Math.PI*clamp(x)))/2;
const round=x=>+x.toFixed(2);
function el(tag,attrs){
  const o=document.createElementNS('http://www.w3.org/2000/svg',tag);
  for(const [k,v] of Object.entries(attrs)) o.setAttribute(k,v);
  svg.appendChild(o);
  return o;
}
function path(points,color,width=3,dashed=false,fill='none'){
  el('polyline',{points:points.map(p=>p.join(',')).join(' '),fill,stroke:color,
    'stroke-width':width,'stroke-dasharray':dashed?'8 7':'none','stroke-linejoin':'round'});
}
function dot([cx,cy],fill,r=7){el('circle',{cx,cy,r,fill});}
function text([x,y],content,fill=ink){
  el('text',{x,y,fill,'text-anchor':'middle'}).textContent=content;
}
function samples(count,fn){return Array.from({length:count+1},(_,i)=>fn(i/count));}
function axes(x0,y0,sx,sy){
  const at=(x,y)=>[x0+x*sx,y0-y*sy];
  if(lesson.style==='blueprint'){
    for(let x=x0%sx;x<780;x+=sx)path([[x,y0-5],[x,y0+5]],dim,1.5);
    for(let y=y0%sy;y<437;y+=sy)path([[x0-5,y],[x0+5,y]],dim,1.5);
    path([[764,y0-6],[777,y0],[764,y0+6]],dim,2);
    path([[x0-6,36],[x0,23],[x0+6,36]],dim,2);
  } else {
    for(let x=x0%sx;x<780;x+=sx)path([[x,23],[x,437]],grid,1);
    for(let y=y0%sy;y<437;y+=sy)path([[22,y],[778,y]],grid,1);
  }
  path([[22,y0],[778,y0]],dim,2);path([[x0,437],[x0,23]],dim,2);
  text([776,y0-12],'x',dim);text([x0+16,31],'y',dim);
  return at;
}
function ellipse(n,t){
  const f=Math.sqrt(n*n-c*c),scale=Math.min(316/n,180/c);
  const at=axes(400,232,scale,scale);
  const point=u=>at(n*Math.cos(u),c*Math.sin(u));
  path(samples(180,x=>point(2*Math.PI*x*ease(.22+t*1.08))),blue,4);
  if(t<1)return;
  const A=at(-f,0),B=at(f,0);
  for(const [p,tag,color] of [[A,'F₁',green],[B,'F₂',gold]]){
    el('circle',{cx:p[0],cy:p[1],r:14,stroke:color,'stroke-width':1.5,fill:'none'});
    dot(p,color);text([p[0],278],tag,color);
  }
  if(t<2)return;
  const angle=.7+Math.PI*2*ease((t-2)/2);
  if(window.__study?.active)$('#stage').dataset.current=angle;
  const P=point(film||!window.__study?.active?angle:Number($('#stage').dataset.angle??angle));
  el('polygon',{points:[A,P,B].map(v=>v.join(',')).join(' '),fill:'var(--primary-wash)',opacity:.26});
  path([A,P],green,4);path([P,B],gold,4);dot(P,ink,8);
  const dy=P[1]<=232?-15:26;
  const labelX=P[0]+(P[0]>=400?29:-29);
  text([labelX,P[1]+dy],'P');
  const dist=q=>Math.hypot(P[0]-q[0],P[1]-q[1])/scale;
  const divider=120+560*dist(A)/(2*n);
  path([[120,495],[divider,495]],green,6);path([[divider,495],[680,495]],gold,6);
  path([[divider,484],[divider,500]],ink,2);
  const measure=el('text',{x:400,y:469,'text-anchor':'middle',class:'measure'});
  if(!film && window.__study?.active)measure.setAttribute('visibility','hidden');
  for(const [value,color] of [[dist(A).toFixed(2),green],[' + ',ink],[dist(B).toFixed(2),gold],[' = '+2*n,ink]]){
    const part=el('tspan',{fill:color});
    part.textContent=value;measure.append(part);
  }
}
function pyramid(n,t){
  // 固定比例正交投影，鏡頭轉到與 AB 平行的視線以觀察截面。
  const angle=.62*(1-ease((t-1.8)/1.2)),el=.43*(1-ease((t-1.8)/1.2));
  const V=(...args)=>new THREE.Vector3(...args), a=c/2;
  const camera=new THREE.OrthographicCamera(-400,400,250,-250,.1,100);
  camera.up.set(0,0,1);
  camera.position.set(30*Math.cos(angle)*Math.cos(el),-30*Math.sin(angle)*Math.cos(el),30*Math.sin(el));
  camera.lookAt(V(0,0,0));camera.updateMatrixWorld();
  const points=[V(-a,-a,0),V(a,-a,0),V(a,a,0),V(-a,a,0),V(0,0,n),V(0,0,0),V(0,-a,0)];
  const raw=points.map(p=>p.project(camera)).map(p=>[400*p.x,-250*p.y]);
  const xs=raw.map(p=>p[0]),ys=raw.map(p=>p[1]);
  const mid=arr=>(Math.min(...arr)+Math.max(...arr))/2;
  const size=arr=>Math.max(...arr)-Math.min(...arr);
  const scale=Math.min(590/size(xs),340/size(ys));
  const [A,B,C,D,S,O,M]=raw.map(([x,y])=>[400+(x-mid(xs))*scale,250+(y-mid(ys))*scale]);
  path([A,B,C,S,A],dim,3);path([B,S],dim);
  path([A,D,C],dim,2,true);path([D,S],dim,2,true);
  path([O,S],blue,3,true);
  if(t>=1)path([M,O,S,M],gold,4,false,'var(--hl)');
  if(t<2){
    text([A[0]-16,A[1]+26],'A');text([B[0]+16,B[1]+26],'B');
  }
  for(const [p,k,dx,dy] of [[S,'S',0,-18],[O,'O',22,24],[M,'M',-12,34]]){
    if(k==='M'&&t<1)continue;
    dot(p,k==='M'?gold:blue);text([p[0]+dx,p[1]+dy],k);
  }
  if(t>=3){
    const theta=Math.atan2(n,a),r=Math.min(52,(O[0]-M[0])*.42);
    path(samples(35,u=>[M[0]+r*Math.cos(theta*u),M[1]-r*Math.sin(theta*u)]),green,4);
    text([400,482],'∠SMO ≈ '+round(theta*180/Math.PI)+'°',green);
  }
}
function derivative(n,t){
  const at=axes(400,347,63,15);
  const f=x=>x*x+c,P=at(n,f(n));
  path(samples(120,i=>{const x=i*10-5;return at(x,f(x));}),blue,4);
  dot(P,gold);text([P[0],P[1]-18],'P');
  if(t<1)return;
  const h=t<3 ? 1.2*(1-ease((t-1)/2)) : -.7*Math.sin(ease((t-3)*1.35)*Math.PI);
  const Q=at(n+h,f(n+h)), slope=2*n+h;
  // Clip the line to the graph so it never crosses the measurement strip.
  let left=-5.8, right=5.8;
  if(Math.abs(slope)>1e-8){
    const limits=[-5,21].map(y=>n+(y-f(n))/slope);
    left=Math.max(left,Math.min(...limits));
    right=Math.min(right,Math.max(...limits));
  }
  path([left,right].map(x=>at(x,f(n)+(x-n)*slope)),gold,3);
  path([P,at(n+h,f(n)),Q],green,2,true);
  if(h!==0)dot(Q,green,5);
  if(Math.abs(h)>.25)text([Q[0]+Math.sign(h)*25,Q[1]+(h*slope>0?24:-16)],'Q',green);
  text([400,470],'h ≈ '+round(h)+'     '+(Math.abs(h)<.005?'切線斜率':'割線斜率')+' ≈ '+round(slope));
}
function quadratic(n,t){
  const at=axes(400,310,60,36);
  path(samples(140,i=>{const x=6*i-3;return at(x+c,x*x);}),blue,4);
  path([at(c,8),at(c,-4)],dim,2,true);
  dot(at(c,0),blue);
  if(t<1)return;
  const level=n*ease((t-1)*1.5);
  path([at(-6,level),at(6,level)],gold,3);
  text([76,at(0,level)[1]-16],'y = '+round(level),gold);
  if(t>=2 && n>=0)for(const x of new Set([c-Math.sqrt(n),c+Math.sqrt(n)])){
    const P=at(x,n);dot(P,green);
    path([P,at(x,0)],green,2,true);
    text([Math.max(78,Math.min(720,P[0])),368],'x ≈ '+round(x),green);
  }
  if(t>=3)text([400,478],(n<0?0:n===0?1:2)+' 個交點');
}
function sequence(n,t){
  const w=680/n, total=2+(n-1)*c;
  for(let i=0;i<n;i++){
    const x=60+i*w,v=1+i*c,h=340*v/total*ease(.28+1.5*t-i/n*.65);
    el('rect',{x:x+3,y:421-h,width:w-6,height:h,fill:blue});
    text([x+w/2,454],v,blue);
    if(t>=1){
      const h2=(340-h)*ease(t-1);
      el('rect',{x:x+3,y:421-h-h2,width:w-6,height:h2,fill:gold});
      text([x+w/2,63],total-v,gold);
    }
  }
  if(t>=2)text([400,28],'每一欄都是 '+total);
}
const draw={ellipse,pyramid,derivative,quadratic,sequence}[topic];
const stages=['預測','建構','推導','驗算'];
let frame=0,film=false,raf=null;
function stop(){cancelAnimationFrame(raf);raf=null;play.textContent='播放';}
function seek(f){
  frame=Math.max(0,Math.min(last,Math.round(f)));
  const t=frame*4/(last+1),i=Math.floor(t);
  const row=rows.find(r=>r.n===(film?initial:+param.value));
  svg.replaceChildren();draw(row.n,t);
  $('h2').textContent=stages[i];
  const formula=$('#formula');
  formula.textContent=row.formulas[i];
  if (topic==='ellipse' && i===2) {
    const [left,right]=row.formulas[i].split('\n');
    const first=document.createElement('span');
    first.textContent=left;
    first.style.color=green;
    formula.replaceChildren(first,'\n'+right);
  }
  if(film){
    const remaining=1-clamp((t-i)*duration/4/lesson.enter.seconds);
    const offset=remaining**(lesson.enter.ease==='power3.out'?4:3);
    formula.style.transform='translateY('+offset*.65+'em)';
    formula.style.opacity=1-offset*.55;
  }
  $('#question').textContent=row.question;
  $('#notes').textContent=row.notes[i];
  $('#value').textContent=row.n;
  $('#folio span').textContent='0'+(i+1)+' / 04';
  $('#folio').style.setProperty('--progress',frame/last);
  $('#clock').textContent=(frame/fps).toFixed(2)+' s';
  scrub.value=frame;
  $('nav').childNodes.forEach((btn,k)=>btn.setAttribute('aria-current',String(i===k)));
}
function go(f){stop();seek(f);}
document.title=$('h1').textContent=lesson.title;
$('label').textContent=lesson.label;
Object.assign(param,{min:rows[0].n,max:rows.at(-1).n,step:1,value:initial});
stages.forEach((name,i)=>{
  const btn=document.createElement('button');
  btn.textContent=name;
  btn.onclick=()=>go(i*fps*duration/4);
  $('nav').append(btn);
});
const predict=$('#predict'),feedback=$('#feedback');
predict.add(new Option('選擇答案',''));
for(const [ans,display] of new Map(rows.map(r=>[r.answer,r.display])))predict.add(new Option(display,ans));
$('form').onsubmit=e=>{
  e.preventDefault();
  feedback.textContent=predict.value===rows.find(r=>r.n===+param.value).answer?'答對了！': '再看看推導步驟。';
};
param.oninput=()=>{predict.value=feedback.textContent='';go(Math.max(frame,2*fps));};
scrub.oninput=()=>go(+scrub.value);
$('#reset').onclick=()=>{param.value=initial;predict.value=feedback.textContent='';go(0);};
play.onclick=()=>{
  if(raf!==null)return stop();
  const base=frame===last?0:frame;
  let start;
  function tick(ts){
    start??=ts;
    const f=Math.floor(base+(ts-start)*fps/1000);
    if(window.__study?.tick(frame,f))return;
    seek(window.__study?f:base+(ts-start)*fps/1000);
    if(frame===last)stop();else raf=requestAnimationFrame(tick);
  }
  play.textContent='暫停';raf=requestAnimationFrame(tick);
};
document.addEventListener('keydown',e=>{
  if(film||window.__study?.active||e.target.matches('input,select'))return;
  if(['ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();go(frame+(e.key==='ArrowRight'?1:-1));}
});
window.__fps=fps;
window.__duration=duration;
window.__seek=seconds=>{film=true;document.body.classList.add('film');go(seconds*fps);};
seek(0);window.__ready=true;
