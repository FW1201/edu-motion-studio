// 物件與正交鏡頭由指定幀重新計算。感知時間和物理時間分開。
const $ = selector => document.querySelector(selector);
document.body.dataset.style=lesson.style;
$('#folio b').textContent=lesson.subject+'　/　'+lesson.tag;
const host = $('#stage'), pin = $('#pin'), svg = $('svg');
const T = THREE, V = (x=0,y=0,z=0) => new T.Vector3(x,y,z);
const rad = Math.PI/180, tau = 2*Math.PI;
const clamp = (x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease = t => TK.ease('sine.inOut')(clamp(t));
const mix = (a,b,t)=>a+(b-a)*t;
const lightCard=lesson.style==='low-poly';
const bright=lightCard?'surface':'ink';
const {scene,renderer,lights} = TK.stage(host,{transparent:true,keyColor:bright,key:2.15,rim:1.3});
host.prepend(renderer.domElement);
lights.amb.color.copy(TK.color(bright));
lights.amb.groundColor.copy(TK.color('ink-2'));
const camera = new T.OrthographicCamera(-5,5,3.5,-3.5,.1,100);
const palette = {warm:'accent-2', cool:'accent', gold:'primary', white:'ink', gray:'ink-2'};
if (lesson.style==='blueprint') Object.assign(palette,{cool:'primary',gold:'accent'});
if (lightCard) Object.assign(palette,{cool:'primary',warm:'accent',gold:'accent-2'});
const cameraEase=TK.ease(lesson.camera_move.ease);
const tone = name => TK.color(palette[name] || name);
function material(name, opts={}) {
  return new T.MeshStandardMaterial({color:tone(name), roughness:.48, ...opts});
}
function mesh(group, geo, mat, pos=V()) {
  const obj = new T.Mesh(geo,typeof mat==='string' ? material(mat) : mat);
  obj.position.copy(pos);
  group.add(obj);
  return obj;
}
function ball(group, pos, radius, mat) {
  return mesh(group,new T.SphereGeometry(radius,32,22),mat,pos);
}
const up = V(0,1,0);
function placeRod(rod, a, b) {
  const d=b.clone().sub(a);
  rod.position.lerpVectors(a,b,.5);
  rod.scale.y=d.length();
  rod.quaternion.setFromUnitVectors(up,d.normalize());
  return rod;
}
function rod(group,a,b,r,mat) {
  return placeRod(mesh(group,new T.CylinderGeometry(r,r,1,16),mat),a,b);
}
function pipe(group,points,r,mat,n=40) {
  return mesh(group,new T.TubeGeometry(new T.CatmullRomCurve3(points),n,r,9,false),mat);
}
function stroke(group,points,name,opacity=1) {
  const line=new T.Line(new T.BufferGeometry().setFromPoints(points),
    new T.LineBasicMaterial({color:tone(name),transparent:true,opacity}));
  group.add(line);
  return line;
}
function ring(group, position, radius, name) {
  const obj=mesh(group,new T.TorusGeometry(radius,.022,6,80),name,position);
  obj.rotation.x=Math.PI/2;
  return obj;
}
const {fps,frames,cues,parameter}=lesson;
const [name,unit,min,max,step]=parameter;
const slider=$('#param'), scrub=$('#scrub'), play=$('#play');
Object.assign(slider,{min,max,step,value:lesson.value});
$('label').textContent=name;
scrub.max=frames-1;
document.title=$('h1').textContent=lesson.title;
$('#tag').textContent=lesson.tag;
$('#subject').textContent=lesson.subject;
$('#note').textContent=lesson.note;
if (lesson.model?.kind==='open') {
  const s=lesson.model.source;
  const credits=$('#credits'), line=$('#credit-line');
  const link=(text,url)=>{
    const a=document.createElement('a');
    a.href=url; a.textContent=text; a.target='_blank'; a.rel='noopener noreferrer';
    return a;
  };
  credits.hidden=line.hidden=false;
  credits.append(link(s.publisher,s.project_url),' · ',link(s.title,s.doi),document.createElement('br'),
    s.creators,' · ',link(s.license,s.license_url),document.createElement('br'),
    s.changes,' ',link('原始模型',s.asset_url));
  line.textContent=s.publisher+' · '+s.creators+' · '+s.license+' 改作 · '+s.doi.replace('https://doi.org/','');
  window.__modelCredit=[s.title,s.creators,s.publisher,s.credit,s.doi,s.project_url,s.asset_url,
    s.license,s.license_url,s.changes].join(' | ');
}
const model=makeModel();
if (lightCard) {
  scene.traverse(obj=>{
    if (obj.material?.isMeshStandardMaterial) obj.material.flatShading=true;
  });
}
let frame=0, index=-2, yaw=0, pitch=0, raf=null, film=false;
function project(point,label) {
  scene.userData.anchor=point.toArray();
  const p=point.clone().project(camera);
  const w=host.clientWidth,h=host.clientHeight;
  const x=(p.x+1)*w/2,y=(1-p.y)*h/2;
  pin.textContent=label;
  const [left,top]=lesson.pins[index];
  const u=w*left,v=h*top;
  // Avoid resampling a fractional CSS transform on the label's bottom rule.
  pin.style.left=Math.round(u-pin.offsetWidth/2)+'px';
  pin.style.top=Math.round(v-pin.offsetHeight/2)+'px';
  const line=$('svg line'), dot=$('svg circle');
  for (const [key,val] of Object.entries({x1:x,y1:y,x2:u,y2:v})) line.setAttribute(key,val);
  dot.setAttribute('cx',x); dot.setAttribute('cy',y);
}
function seek(f) {
  frame=clamp(Math.round(f),0,frames-1);
  const i=cues.filter(c=>c.frame<=frame).length-1;
  const cue=cues[Math.max(0,i)], prev=cues[Math.max(0,i-1)];
  const end=cues[i+1]?.frame ?? frames;
  const phase=i<0 ? 0 : (frame-cue.frame)/(end-cue.frame);
  const t=Math.max(0,i)+phase;
  if (index!==i) {
    index=i;
    $('h2').textContent=i<0 ? '觀察模型' : cue.title;
    $('p').textContent=i<0 ? '' : cue.text;
    $('nav').childNodes.forEach((btn,n)=>btn.setAttribute('aria-current',String(n===i)));
    pin.hidden=i<0;
    svg.style.display=i<0 ? 'none' : 'block';
  }
  const value=film ? lesson.value : Number(slider.value);
  const result=model(t,value);
  // End the move before the next cue. Science values still use the experiment clock.
  const travel=Math.min(lesson.camera_move.seconds*fps,(end-cue.frame)*2/3);
  const move=i<=0?0:cameraEase(clamp((frame-cue.frame)/travel));
  const az=(mix(prev.yaw,cue.yaw,move)+yaw)*rad;
  const el=clamp(mix(prev.pitch,cue.pitch,move)+pitch,-80,89.99)*rad;
  const center=result.center || V();
  camera.zoom=3.5/(result.span || 3.5);
  camera.updateProjectionMatrix();
  camera.position.setFromSphericalCoords(20,Math.PI/2-el,az).add(center);
  camera.lookAt(center);
  renderer.render(scene,camera);
  if (i>=0) project(result.points[cue.target],result.label || cue.title);
  $('#stats').textContent=result.stats;
  $('#reading').textContent=value+unit;
  $('#counter').textContent='FRAME '+String(frame).padStart(4,'0')+' / '+fps+' FPS';
  $('#folio span').textContent=i<0?'全貌':'0'+(i+1)+' / 04';
  $('#folio').style.setProperty('--progress',frame/(frames-1));
  $('#stamp').textContent=(frame/fps).toFixed(2)+' s';
  scrub.value=frame;
}
function resize() {
  const w=host.clientWidth, h=host.clientHeight, ratio=w/h;
  const half=Math.max(3.5,5.2/ratio);
  renderer.setSize(w,h,false);
  Object.assign(camera,{left:-half*ratio,right:half*ratio,top:half,bottom:-half});
  camera.updateProjectionMatrix();
  seek(frame);
}
function stop() {
  cancelAnimationFrame(raf);
  raf=null;
  play.textContent='播放';
}
function go(f) { stop(); seek(f); }
cues.forEach((c,n)=>{
  const btn=document.createElement('button');
  const num=document.createElement('span');
  num.textContent='0'+(n+1);
  btn.append(num,c.title);
  btn.onclick=()=>go(c.frame);
  $('nav').append(btn);
});
slider.oninput=()=>{
  const n={lungs:2,magnet:3}[lesson.topic];
  go(n!==undefined && index<n ? cues[n].frame : frame);
};
scrub.oninput=()=>go(+scrub.value);
$('#reset').onclick=()=>{yaw=pitch=0;go(frame);};
play.onclick=()=>{
  if (raf!==null) return stop();
  const base=frame===frames-1 ? 0 : frame;
  let start;
  function tick(now) {
    start ??=now;
    const f=base+Math.floor((now-start)*fps/1000);
    if(window.__study?.tick(frame,f))return;
    seek(f);
    if (f>=frames-1) stop();
    else raf=requestAnimationFrame(tick);
  }
  play.textContent='暫停';
  raf=requestAnimationFrame(tick);
};
document.addEventListener('keydown',e=>{
  if(film || window.__study?.active || e.target.matches('input') || e.ctrlKey || e.metaKey || e.altKey) return;
  if(e.key==='ArrowLeft' || e.key==='ArrowRight') {
    e.preventDefault();
    go(frame+(e.key==='ArrowRight'?1:-1));
  }
  if(e.key===' ' && !e.target.matches('button')) {e.preventDefault();play.click();}
});
host.onpointerdown=e=>{
  if(window.__study?.active||film)return;
  stop(); host.setPointerCapture(e.pointerId);
  const x=e.clientX,y=e.clientY,a=yaw,b=pitch;
  host.onpointermove=m=>{
    if (window.__study?.active || film || !host.hasPointerCapture(m.pointerId)) return;
    yaw=a+180*(m.clientX-x)/host.clientWidth;
    pitch=b+90*(m.clientY-y)/host.clientHeight;
    seek(frame);
  };
};
window.addEventListener('resize',resize);
window.__fps=fps;
window.__duration=frames/fps;
window.__seek=seconds=>{
  stop(); yaw=pitch=0;
  if (!film) {
    film=true; document.body.classList.add('film');
    const split={magnet:4,reaction:5,quake:4,contours:6,lungs:4}[lesson.topic];
    if (split) $('h1').textContent=(lesson.reference?.layout==='center'||innerWidth<innerHeight)?lesson.title:lesson.title.slice(0,split)+'\n'+lesson.title.slice(split);
    frame=seconds*fps; resize();
  } else seek(seconds*fps);
};
resize();
window.__ready=true;
