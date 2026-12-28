// Pure poses for cut-paper joints. All positions in the parent SVG coordinate system.
window.PaperActor=Object.freeze({
  // Two pivots and one point in each local drawing. Match the points at contact.
  attach(pivot,grip,angle,target){
    const rad=angle*Math.PI/180,c=Math.cos(rad),s=Math.sin(rad);
    const dx=grip[0]-pivot[0],dy=grip[1]-pivot[1];
    return `translate(${target[0]-dx*c+dy*s} ${target[1]-dx*s-dy*c}) rotate(${angle}) translate(${-pivot[0]} ${-pivot[1]})`;
  },
  blink(t,times,width=.14){
    return times.reduce((opening,at)=>Math.min(opening,Math.abs(t-at)*2/width),1);
  },
  // A stance pivot stays fixed during each half step. Move the hip along the same distance.
  stride(t,length,height){
    const hip=t*length;
    const foot=phase=>{
      const a=t+phase, step=Math.floor(a/2), u=Math.max(0,a-2*step-1);
      return [length*(2*step-phase+.5+1-Math.cos(Math.PI*u))-hip,-height*Math.sin(Math.PI*u)];
    };
    return {hip,left:foot(0),right:foot(1)};
  },
  mouth(t,cues){
    // Explicit reviewed cues [start,end,shape]. Silence always closes the mouth.
    return cues.find(([start,end])=>t>=start&&t<end)?.[2]??'closed';
  }
});
