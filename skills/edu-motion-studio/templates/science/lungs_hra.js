// HuBMAP v1.2 uses metres, +Y superior and +X toward the person's left.
// Keep the imported mesh coordinates. Only the section below the carina expands.
function makeModel() {
  const parts=/*MESHES*/;
  const thorax=new T.Group(), moving=new T.Group();
  const pivot=V(-6,540,-5);
  thorax.scale.setScalar(.019);
  thorax.position.y=-520*.019;
  scene.add(thorax);
  thorax.add(moving);
  moving.position.copy(pivot);
  const anchors={};
  const targets={
    trachea:['trachea',V(0,612,33)],
    right_main_bronchus:['bronchus',V(-16,535,0)],
    left_anterior_bronchopulmonary_segment:['lung',V(110,470,59)]
  };
  const decode=(raw,Typed)=>new Typed(Uint8Array.from(atob(raw),x=>x.charCodeAt(0)).buffer);
  for(const [name,{role,xyz,idx}] of Object.entries(parts)) {
    const shell=role==='shell', fixed=role==='trachea';
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.BufferAttribute(decode(xyz,Float32Array),3));
    geo.setIndex(new T.BufferAttribute(decode(idx,Uint16Array),1));
    geo.scale(1000,1000,1000);
    geo.computeVertexNormals();
    const mat=shell ? material('warm',{transparent:true,opacity:.4,depthWrite:false})
      : material(name==='tracheal_cartilage' ? 'gray' : 'white');
    const obj=mesh(fixed ? thorax : moving,geo,mat);
    if (!fixed) obj.position.copy(pivot).negate();
    obj.name=name;
    obj.userData.lungShell=shell;
    if (targets[name]) {
      // Snap to a real vertex once, then project its actual world position at each frame.
      const [key,aim]=targets[name], positions=geo.attributes.position;
      let closest=Infinity;
      for(let i=0;i<positions.count;i++) {
        const v=V().fromBufferAttribute(positions,i);
        const d=v.distanceToSquared(aim);
        if(d<closest) { closest=d; anchors[key]=()=>obj.localToWorld(v.clone()); }
      }
    }
  }

  // A separate two-domed teaching surface, in the same millimetre frame.
  const sheet=new T.PlaneGeometry(2,2,80,48);
  const base=sheet.attributes.position.array.slice();
  const diaphragm=mesh(thorax,sheet,material('gold',{side:T.DoubleSide}));
  diaphragm.name='diaphragm';
  const attr=sheet.attributes.position;
  const apex=26*81+20;
  anchors.diaphragm=()=>diaphragm.localToWorld(V().fromBufferAttribute(attr,apex));

  // Approximate lumen centre lines, sampled from the trachea and two basal branches.
  const trunk=[[-1,652,42],[0,624,32],[-1,590,14],[-4,560,0],[-6,542,-5]];
  const routes=[
    [[-17,534,-8],[-24,520,-12],[-32,501,-13],[-40,483,-18],[-36,460,-24],[-32,431,-34]],
    [[10,531,-9],[26,520,-12],[40,507,-18],[50,489,-32],[57,478,-36],[71,445,-54]]
  ].map(branch=>new T.CatmullRomCurve3([...trunk,...branch].map(p=>V(...p))));
  const dots=routes.flatMap((route,k)=>Array.from({length:4},(_,i)=>{
    const dot=ball(thorax,V(),4.5,new T.MeshBasicMaterial({
      color:tone('cool'),depthTest:false,depthWrite:false,transparent:true
    }));
    dot.renderOrder=5;
    return {route,dot,offset:(i+.5*k)/4};
  }));
  return (t,amplitude)=>{
    const breath=(ease(t-1)-ease(t-3))*amplitude/100;
    moving.scale.set(1+.075*breath,1+.12*breath,1+.1*breath);
    for(let i=0;i<attr.count;i++) {
      const x=base[3*i]*141, z=base[3*i+1]*88*Math.sqrt(1-(x/148)**4);
      const dome=(Math.exp(-(((x+69)/62)**2))+Math.exp(-(((x-69)/62)**2))*.91)
        *Math.exp(-(((z-9)/74)**2));
      attr.setXYZ(i,x,390-.0025*z*z+(53-10*breath)*dome-16*breath,z);
    }
    attr.needsUpdate=true;
    sheet.computeVertexNormals();
    sheet.computeBoundingSphere();
    for(const {route,dot,offset} of dots) {
      dot.visible=(t>=1&&t<2)||t>=3;
      const phase=((t<3?t:6-t)+offset)%1;
      const p=route.getPointAt(phase);
      if (p.y<pivot.y) p.sub(pivot).multiply(moving.scale).add(pivot);
      dot.position.copy(p);
    }
    const step=Math.floor(t);
    return {
      points:Object.fromEntries(Object.entries(anchors).map(([key,world])=>[key,world()])),
      label:['氣管','橫膈','右主支氣管','左肺'][step],
      stats:['觀察氣道','吸氣','吸氣末','呼氣'][step]+'　｜　相對擴張幅度 '+Math.round(breath*100)+' %'
    };
  };
}
