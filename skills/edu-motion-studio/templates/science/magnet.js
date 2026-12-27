// 理想偶極沿 +y。探針在 y=0 的赤道面。
function makeModel() {
  const particles=[];
  function field(L,phi,theta) {
    const s=Math.sin(theta), r=L*s*s;
    return V(r*s*Math.cos(phi),r*Math.cos(theta),r*s*Math.sin(phi));
  }
  for (const L of [1.25,1.9,2.7]) {
    for (let n=0;n<10;n++) {
      const phi=(n+.5)*tau/10;
      const pos=t=>field(L,phi,.12+(Math.PI-.24)*t);
      const line=stroke(scene,Array.from({length:97},(_,i)=>pos(i/96)),'cool',.67);
      const arrow=mesh(scene,new T.ConeGeometry(.065,.21,12),'gold');
      particles.push({pos,line,arrow,n});
    }
  }
  for (const sign of [-1,1]) {
    mesh(scene,new T.BoxGeometry(.64,.82,.65),sign>0?'warm':'cool',V(0,sign*.41,0));
    const canvas=document.createElement('canvas');
    canvas.width=canvas.height=96;
    const ctx=canvas.getContext('2d');
    ctx.fillStyle=tone('white').getStyle();
    ctx.font='bold 80px sans-serif'; ctx.textAlign='center';
    ctx.fillText(sign>0?'N':'S',48,76);
    mesh(scene,new T.PlaneGeometry(.48,.48),
      new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true}),V(0,sign*.41,.33));
  }
  const meter=new T.Group();
  scene.add(meter);
  ring(meter,V(),.41,'gold');
  const needle=new T.ArrowHelper(V(0,-1,0),V(0,.39,0),.78,tone('gold'),.25,.18);
  meter.add(needle);
  const arm=rod(scene,V(),V(0,1,0),.013,'white');
  return (t,range)=>{
    const r=mix(1,range,ease((t-2)*1.25));
    meter.position.set(r,0,0);
    meter.rotation.x=Math.PI/2;
    placeRod(arm,V(),meter.position);
    for (const {pos,line,arrow,n} of particles) {
      const u=(t*.61+n/10)%1;
      const a=pos(u);
      arrow.position.copy(a);
      arrow.visible=a.length()>.93;
      arrow.quaternion.setFromUnitVectors(up,pos(u+.001).sub(a).normalize());
      line.material.opacity=.24+.55*ease(t*1.8);
    }
    return {
      span:2.55,points:{north:V(0,.82,0),south:V(0,-.82,0),probe:meter.position},
      label:['N 極','磁場探針','磁場探針','S 極'][Math.floor(t)],
      stats:'r = '+r.toFixed(2)+' r₀　B / B₀ = '+(1/r**3).toFixed(3)
    };
  };
}
