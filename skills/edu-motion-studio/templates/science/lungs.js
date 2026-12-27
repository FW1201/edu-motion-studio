// 半透明肺輪廓、分支氣道與穹頂橫膈。正面觀察，畫面右方為人體左肺。
function makeModel() {
  const trachea=V(0,2.6,0), fork=V(0,.84,0);
  rod(scene,trachea,fork,.177,'gray');
  for(let n=0;n<12;n++) ring(scene,V(0,.95+n*.14,0),.18,'white');
  const lungs=[], routes=[];
  for (const sign of [-1,1]) {
    const lung=new T.Group();
    lung.position.copy(fork);
    scene.add(lung);
    lungs.push(lung);
    const geo=new T.SphereGeometry(1,64,48);
    const pos=geo.attributes.position;
    function anatomy(x,y,z) {
      const notch=sign>0 ? .31*Math.exp(-((y+.3)**2)/.12)*Math.max(0,z) : 0;
      const width=(sign>0?.9:1.02)*(1-.27*y);
      return V(sign*(1.28-.31*y+width*x+notch),
        1.67*y-.77-.22*(1-y)*x,.93*z*(1-.24*y));
    }
    for(let i=0;i<pos.count;i++) {
      const v=anatomy(pos.getX(i),pos.getY(i),pos.getZ(i));
      pos.setXYZ(i,v.x,v.y,v.z);
    }
    geo.computeVertexNormals();
    mesh(lung,geo,material('warm',{transparent:true,opacity:.32,depthWrite:false,side:T.DoubleSide}));
    const seam = (row,tilt)=>{
      const pts=[];
      for (let j=0;j<=96;j++) {
        const phi=tau*j/96, theta=(row+tilt*Math.cos(phi))*Math.PI/48;
        pts.push(anatomy(-Math.cos(phi)*Math.sin(theta),Math.cos(theta),Math.sin(phi)*Math.sin(theta)));
      }
      pipe(lung,pts,.014,material('warm',{transparent:true,opacity:.63}),96);
    };
    seam(29,5);
    if(sign<0) seam(20,1.5);
    const tip=V(sign*.86,-.81,0);
    const tree=[], ends=[];
    // 在單位球內遞迴分區，末梢和肺表面共用變形函式。
    function branch(a,b,level,center,path) {
      tree.push([a,b,.132*Math.pow(.69,level)]);
      const points=path.concat(b);
      if(level===6) {
        ends.push(b);
        if(ends.length%16===7) {
          const curve=new T.CatmullRomCurve3([trachea.clone().sub(fork),...points]);
          const dot=ball(scene,V(),.087,new T.MeshBasicMaterial({color:tone('cool')}));
          routes.push({lung,curve,dot});
        }
        return;
      }
      const axes=['y','x','z','y','x','z'];
      const spans=[.41,.31,.32,.22,.16,.16];
      for(const side of [-1,1]) {
        const c=center.clone();
        c[axes[level]]+=spans[level]*side;
        c.x+=level===0 ? .14 : 0;
        c.y+=.025*Math.cos(level+side+c.x*4);
        c.clampLength(0,.83);
        branch(b,anatomy(c.x,c.y,c.z),level+1,c,points);
      }
    }
    branch(V(),tip,0,V(-.25,0,0),[V()]);
    const tube=new T.InstancedMesh(new T.CylinderGeometry(1,1,1,12),material('white'),tree.length);
    const dummy=new T.Object3D();
    tree.forEach(([a,b,r],i)=>{
      placeRod(dummy,a,b);
      dummy.scale.x=dummy.scale.z=r;
      dummy.updateMatrix(); tube.setMatrixAt(i,dummy.matrix);
    });
    lung.add(tube);
    const bulbs=new T.InstancedMesh(new T.SphereGeometry(.048,10,8),material('gold'),ends.length);
    ends.forEach((pt,i)=>bulbs.setMatrixAt(i,new T.Matrix4().makeTranslation(pt.x,pt.y,pt.z)));
    lung.add(bulbs);
  }
  const sheet=new T.PlaneGeometry(5.4,2.1,60,22);
  const base=sheet.attributes.position.array.slice();
  mesh(scene,sheet,material('gold',{side:T.DoubleSide}));
  return (t,amplitude)=>{
    const breath=(ease(t-1)-ease(t-3))*amplitude/100;
    lungs.forEach(l=>l.scale.set(1+.085*breath,1+.14*breath,1+.12*breath));
    const attr=sheet.attributes.position;
    for(let i=0;i<attr.count;i++) {
      const x=base[i*3],z=base[i*3+1];
      const dome=Math.cos(x*Math.PI/5.4)*Math.cos(z*1.31);
      attr.setXYZ(i,x,-2.19-.14*breath+(.54-.32*breath)*dome,z);
    }
    attr.needsUpdate=true;
    sheet.computeVertexNormals();
    routes.forEach(({lung,dot,curve},i)=>{
      const f=((t<3?t:6-t)+i*.21)%1;
      dot.visible=(t>=1&&t<2)||(t>=3);
      const point=curve.getPointAt(f);
      if(point.y<0) point.multiply(lung.scale);
      dot.position.copy(point).add(fork);
    });
    const phase=['觀察氣道','吸氣','吸氣末','呼氣'][Math.floor(t)];
    return {
      points:{trachea,diaphragm:V(0,-1.65-.46*breath,0),
        bronchus:lungs[0].localToWorld(V(-.86,-.81,0)),lung:lungs[1].localToWorld(V(1.6,-1,.74))},
      label:['氣管','橫膈','右支氣管','左肺'][Math.floor(t)],
      stats:phase+'　｜　相對擴張幅度 '+Math.round(breath*100)+' %'
    };
  };
}
