// 每組四個有固定身分的原子，鍵只表連結關係。
function makeModel() {
  const iodine=material('cool',{roughness:.28});
  iodine.color.setHSL(.74,.64,.6);
  const hydrogen=material('white',{roughness:.33});
  const groups=Array.from({length:3},()=>{
    const group=new T.Group();
    scene.add(group);
    const atoms=[hydrogen,hydrogen,iodine,iodine].map((m,k)=>ball(group,V(),k<2?.36:.62,m));
    const bonds=[[0,1],[2,3],[0,2],[1,3]].map(([i,j])=>{
      const mat=material(i<2 && j>=2?'gold':'gray',{transparent:true});
      return {i,j,obj:rod(group,V(),up,.094,mat)};
    });
    return {group,atoms,bonds};
  });
  return (t,count)=>{
    const approach=ease(t), exchange=ease(t-1), separate=ease(t-2);
    const old=1-ease((t-1)*1.55), fresh=ease((t-2)*1.55);
    groups.forEach(({group,atoms,bonds},n)=>{
      group.visible=n<count;
      group.position.set(0,(n-(count-1)/2)*2.12,0);
      group.scale.setScalar([0,1,.78,.62][count]);
      atoms.forEach((atom,k)=>{
        const type=k<2?-1:1, side=k%2?1:-1;
        const startX=type*(2.35-.72*approach);
        const endX=type*(.76-.14*separate)+side*1.62*separate;
        const dx=mix(startX,endX,exchange);
        const dy=side*mix(type<0?.64:.86,1.05,exchange)*(1-separate)+type*.42*separate;
        atom.position.set(dx,dy,type*side*Math.sin(Math.PI*exchange)*.65+side*separate*.92);
      });
      bonds.forEach(({i,j,obj})=>{
        placeRod(obj,atoms[i].position,atoms[j].position);
        obj.material.opacity=j-i===1?old:fresh;
        obj.visible=obj.material.opacity>0;
      });
    });
    const {group,atoms}=groups[count-1];
    const world=k=>group.localToWorld(atoms[k].position.clone());
    const center=(i,j)=>world(i).lerp(world(j),.5);
    const status=t<1?'H₂ + I₂':t<3?'H × '+2*count+'　I × '+2*count:'HI × '+2*count;
    return {
      span:count===1 ? 2.5 : 3.5,points:{hydrogen:world(1),iodine:world(3),bond:center(1,3),product:world(3)},
      label:['氫原子','碘原子','H–I 鍵','碘化氫'][Math.floor(t)],
      stats:(t<1? count+' 組　':'')+status+'　｜　共 '+4*count+' 個原子'
    };
  };
}
