// 200 × 160 格的三角網，水平一單位代表 500 公尺。
function makeModel() {
  const rows=160,cols=200,w=6,d=4.8;
  const y=h=>h*1.5/500-1.25;
  const geo=new T.PlaneGeometry(w,d,cols,rows);
  const points=geo.attributes.position, colors=[], heights=[];
  let peak=0;
  const ramp=[tone('cool').multiplyScalar(.22),
    tone('cool').lerp(tone('gold'),.36).multiplyScalar(.56),
    tone('gold').lerp(tone('cool'),.23),tone('gold').lerp(tone('white'),.34),tone('white')];
  // Smooth, seeded gradient noise. Every layer changes the actual surface sampled
  // by cut(), so small ridges, the profile and the contour overlay stay aligned.
  const rng=TK.rng(817);
  const vectors=Array.from({length:256},()=>{
    const a=rng()*tau;
    return [Math.cos(a),Math.sin(a)];
  });
  function noise(x,z){
    const i=Math.floor(x),j=Math.floor(z), u=x-i,v=z-j;
    const fade=t=>t*t*(3-2*t);
    function sample(a,b){
      const [dx,dz]=vectors[((i+a)*71+(j+b)*31)&255];
      return dx*(u-a)+dz*(v-b);
    }
    return mix(mix(sample(0,0),sample(1,0),fade(u)),mix(sample(0,1),sample(1,1),fade(u)),fade(v));
  }
  for(let i=0;i<points.count;i++) {
    const x=points.getX(i),z=-points.getY(i);
    const bump=(a,b,dx,dz)=>Math.exp(-(((x-a)/dx)**2+((z-b)/dz)**2));
    let ridges=0;
    for(let f=1;f<=16;f*=2) ridges+=Math.abs(noise(f*x,f*z)) / f**.84;
    const mass=980*bump(-.98,-.38,1.05,1.35)+680*bump(1.14,.5,1.02,1.14)+
      165*bump(.06,-.64,1.94,.75)+95*bump(-1.75,.95,1.15,.64);
    const h=38+mass+(ridges-.33)*(86+mass*.52);
    heights.push(h);
    if(h>heights[peak]) peak=i;
    points.setXYZ(i,x,y(h),z);
    const level=clamp(h/1200)*3.99, k=Math.floor(level);
    colors.push(...ramp[k].clone().lerp(ramp[k+1],level-k).toArray());
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  geo.computeVertexNormals();
  mesh(scene,geo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.95}));
  mesh(scene,new T.BoxGeometry(w,.28,d),material('gray',{color:tone('gray').multiplyScalar(.28)}),V(0,y(0)-.14,0));
  mesh(scene,new T.BoxGeometry(w+.018,.026,d+.018),'gold',V(0,y(0)-.23,0));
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
  for(let i=-29;i<=29;i++) {
    const x=i/10;
    stroke(scene,[V(x,y(0)-.205,d/2+.01),V(x,y(0)-(i%10?.15:.01),d/2+.01)],'white');
  }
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
      span:3.12,points:{summit,slice:V(2.33,y(height),1.5),contour:middle.target,steep:middle.target},
      label:['最高點','水平切面',middle.h+' m','西側坡面'][Math.floor(t)],
      stats:measured+'　｜　等高距 '+interval+' m'
    };
  };
}
