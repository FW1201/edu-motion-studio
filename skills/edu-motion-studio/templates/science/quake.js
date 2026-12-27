// 模型單位 10 km。以震源為圓心，波前半徑 vt，裁掉地表以上部分。
function makeModel() {
  const top=.63, x=-.84;
  const ground=new T.Group();
  scene.add(ground);
  const layers=[['cool',.18],['gray',.38],['gold',.66],['warm',1.35]];
  let y=top;
  for (const [color,h] of layers) {
    const mat=material(color,{transparent:true,opacity:.22,depthWrite:false});
    const slab=mesh(ground,new T.BoxGeometry(6.7,h,3.1),mat,V(0,y-h/2,-1.55));
    const edges=new T.LineSegments(new T.EdgesGeometry(slab.geometry),
      new T.LineBasicMaterial({color:tone(color),transparent:true,opacity:.48}));
    edges.position.copy(slab.position);
    ground.add(edges); y-=h;
  }
  for (let i=-3;i<=3;i++) stroke(ground,[V(i,top,0),V(i,top,-3.1)],'gray',.5);
  const station=V(x+2,top,0),epicenter=V(x,top,0);
  const lamp=ball(scene,station.clone().add(V(0,.58,0)),.12,'white');
  rod(scene,station,lamp.position,.04,'white');
  for (const s of [-1,1]) rod(scene,station.clone().add(V(.25*s,0,0)),lamp.position,.025,'white');
  const source=ball(scene,V(),.116,'gold');
  const axis=rod(scene,V(),up,.011,'gold');
  const path=rod(scene,V(),up,.014,'white');
  ring(scene,epicenter,.16,'gold');
  const waves=['cool','warm'].map(key=>{
    const mat=new T.LineBasicMaterial({color:tone(key),transparent:true,opacity:.86});
    const lines=Array.from({length:6},()=>{
      const geom=new T.BufferGeometry();
      geom.setAttribute('position',new T.BufferAttribute(new Float32Array(129*3),3));
      const obj=new T.Line(geom,mat);
      obj.frustumCulled=false;
      scene.add(obj);
      return geom.attributes.position;
    });
    const surface=ring(scene,V(x,top+.02,0),1,key);
    return (depth,r)=>{
      const cap=Math.acos(clamp(-depth/Math.max(r,.001),-1,1));
      lines.forEach((attr,n)=>{
        const phi=n*Math.PI/lines.length;
        for(let j=0;j<=128;j++){
          const theta=cap*(j/64-1), lateral=r*Math.sin(theta);
          attr.setXYZ(j,x+lateral*Math.cos(phi),top-depth-r*Math.cos(theta),lateral*Math.sin(phi));
        }
        attr.needsUpdate=true;
      });
      surface.visible=r>depth;
      surface.scale.setScalar(Math.sqrt(Math.max(0,r*r-depth*depth)));
    };
  });
  return (t,km)=>{
    const depth=km/10, distance=Math.hypot(km,20);
    const p=distance/6,s=distance/3.5;
    const time=t<1 ? 0 : t<2 ? (t-1)*p : t<3 ? mix(p,s,t-2) : s;
    source.position.set(x,top-depth,.08);
    placeRod(axis,source.position,epicenter);
    placeRod(path,source.position,station);
    lamp.material.color.copy(tone(t>=3?'warm':t>=2?'cool':'white'));
    waves[0](depth,time*.6);
    waves[1](depth,time*.35);
    return {
      center:V(-.36,-.45-.5*ease(t-1)*depth,0),
      span:Math.max(3.5,Math.hypot(depth,2)*6/3.5*clamp((time-.3)/s)+.6+.5*depth),
      points:{focus:source.position,epicenter,station:lamp.position},
      label:['震源','震央','P 波到站','S 波到站'][Math.floor(t)],
      stats:'t = '+time.toFixed(2)+' s　到時差 '+(s-p).toFixed(2)+' s'
    };
  };
}
