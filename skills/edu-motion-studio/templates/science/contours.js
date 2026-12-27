// 100 × 80 格的三角網，水平一單位代表 500 公尺。
function makeModel() {
  const rows=80,cols=100,w=6,d=4.8;
  const y=h=>h*1.5/500-1.25;
  const geo=new T.PlaneGeometry(w,d,cols,rows);
  const points=geo.attributes.position, colors=[], heights=[];
  let peak=0;
  const ramp=[tone('cool').multiplyScalar(.36),new T.Color().setHSL(.43,.56,.35),
    new T.Color().setHSL(.25,.47,.48),tone('gold'),tone('white')];
  for(let i=0;i<points.count;i++) {
    const x=points.getX(i),z=-points.getY(i);
    const bump=(a,b,dx,dz)=>Math.exp(-(((x-a)/dx)**2+((z-b)/dz)**2));
    const h=45+1060*bump(-.98,-.38,.93,1.19)+755*bump(1.14,.5,.85,1.03)+
      150*bump(.06,-.64,1.94,.75)+14*Math.sin(x*6)*Math.cos(z*5);
    heights.push(h);
    if(h>heights[peak]) peak=i;
    points.setXYZ(i,x,y(h),z);
    const level=clamp(h/1200)*3.99, k=Math.floor(level);
    colors.push(...ramp[k].clone().lerp(ramp[k+1],level-k).toArray());
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  geo.computeVertexNormals();
  mesh(scene,geo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.95}));
  mesh(scene,new T.BoxGeometry(w,.28,d),'gray',V(0,y(0)-.14,0));
  const skirt=[];
  function edge(a,b) {
    const v=V().fromBufferAttribute(points,a),u=V().fromBufferAttribute(points,b);
    const p=v.clone().setY(y(0)),q=u.clone().setY(y(0));
    for(const pt of [p,q,u,p,u,v]) skirt.push(...pt.toArray());
  }
  for(let i=0;i<cols;i++){
    edge(i,i+1);edge(rows*(cols+1)+i,rows*(cols+1)+i+1);
  }
  for(let i=0;i<rows;i++){
    const j=i*(cols+1);
    edge(j,j+cols+1);edge(j+cols,j+2*cols+1);
  }
  const walls=new T.BufferGeometry();
  walls.setAttribute('position',new T.Float32BufferAttribute(skirt,3));
  walls.computeVertexNormals();
  mesh(scene,walls,material('gray',{side:T.DoubleSide}));
  for(let i=-2;i<=2;i++) stroke(scene,[V(i,y(0)-.27,d/2+.01),V(i,y(0),d/2+.01)],'white');
  const plane=mesh(scene,new T.PlaneGeometry(w+.18,d+.18),
    material('cool',{transparent:true,side:T.DoubleSide,opacity:.38,depthWrite:false}));
  plane.rotation.x=-Math.PI/2;
  const summit=V().fromBufferAttribute(points,peak);
  const marker=ball(scene,summit,.064,'gold');
  const cache=new Map();
  function cut(h) {
    if(cache.has(h)) return cache.get(h);
    const idx=geo.index.array, result=[];
    let target;
    // 每個三角形和水平面相交的兩端，線性插值保持線條貼合網面。
    for(let i=0;i<idx.length;i+=3) {
      for(let j=0;j<3;j++) {
        const a=idx[i+j], b=idx[i+(j+1)%3];
        if((heights[a]<h)===(heights[b]<h)) continue;
        const t=(h-heights[a])/(heights[b]-heights[a]);
        const pt=V(mix(points.getX(a),points.getX(b),t),y(h)+.009,mix(points.getZ(a),points.getZ(b),t));
        result.push(...pt.toArray());
        if(!target || pt.x<target.x) target=pt;
      }
    }
    const lines=new T.BufferGeometry();
    lines.setAttribute('position',new T.Float32BufferAttribute(result,3));
    const obj=new T.LineSegments(lines,new T.LineBasicMaterial({color:tone('bg')}));
    scene.add(obj);
    const item={obj,target,h};
    cache.set(h,item);
    return item;
  }
  return (t,interval)=>{
    const levels=[];
    for(let h=interval;h<heights[peak];h+=interval) levels.push(cut(h));
    const middle=levels[Math.floor(levels.length/2)];
    const height=mix(interval,middle.h,ease(t-1));
    plane.position.y=y(height);
    plane.visible=t>=1&&t<2;
    for(const level of cache.values()) {
      level.obj.visible=levels.includes(level) && (t>=2 || (t>=1 && level.h<=height));
    }
    marker.visible=t<1;
    const measured=t>=1&&t<2?'切面 '+Math.round(height)+' m':'峰頂 '+Math.round(heights[peak])+' m';
    return {
      span:3.22,points:{summit,slice:V(2.33,y(height),1.5),contour:middle.target,steep:middle.target},
      label:['最高點','水平切面',middle.h+' m','西側坡面'][Math.floor(t)],
      stats:measured+'　｜　等高距 '+interval+' m'
    };
  };
}
