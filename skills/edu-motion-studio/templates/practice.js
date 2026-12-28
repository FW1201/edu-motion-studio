// Installed only for a lesson with a question bank. This controller never advances film time.
(() => {
  const bank=lesson.questions, range=$('#param'), stage=$('#stage');
  const ellipse=lesson.topic==='ellipse', start=lesson.initial??lesson.value;
  const main=$('main'), panel=document.createElement('aside');
  panel.className='interactive practice';
  panel.innerHTML=`<button type="button" class="try">動手試試</button>
    <div class="task" hidden>
      <strong></strong><div class="answers"></div><div role="status" aria-live="polite"></div>
      <button type="button" class="show">看解釋</button>
      <button type="button" class="continue">回到講解</button>
    </div>`;
  $('section').after(panel);
  const get=s=>panel.querySelector(s);
  let active=null, saved, done=false, resume=false, serial=0;
  const first=new Map();
  function emit(type,detail={}) {
    window.dispatchEvent(new CustomEvent('edu-study',{detail:{type,...detail}}));
  }
  function rational(raw,lowest=false) {
    const m=/^([+-]?)(\d{1,18})(?:\s*\/\s*(\d{1,18})|\.(\d{1,18}))?$/.exec(raw.trim().replace('−','-'));
    if(!m) return null;
    const d=m[3]?BigInt(m[3]):10n**BigInt(m[4]?.length??0);
    if(!d) return null;
    const n=BigInt(m[2]+(m[4]||''))*(m[1]==='-'?-1n:1n);
    if(lowest){
      if(m[4])return null;
      let a=n<0?-n:n,b=d;
      while(b)[a,b]=[b,a%b];
      if(a!==1n)return null;
    }
    return [n,d];
  }
  function finish(reveal) {
    const q=active;
    if(!q||done)return;
    const status=get('[role=status]');
    if(!reveal && q.target!=null && +range.value!==q.target){
      status.textContent='先把滑桿移到 '+q.target+' m，再試一次。';
      range.focus();return;
    }
    let right=false,hint=q.hint;
    if(!reveal){
      if(q.choices){
        const chosen=get('input:checked');
        if(!chosen){status.textContent='請先選一項。';return;}
        right=+chosen.value===q.answer;
        hint=q.hints?.[+chosen.value]||hint;
      }else{
        const pair=rational(get('input').value,q.lowest);
        if(!pair){status.textContent=q.lowest?'請用最簡分數或整數。':'請用整數、小數或分數，分母不可為零。';return;}
        right=pair[0]*BigInt(q.ratio[1])===pair[1]*BigInt(q.ratio[0]);
      }
    }
    if(!first.has(q.step))first.set(q.step,right);
    emit('answer',{step:q.step,first:first.get(q.step),right,reveal});
    if(!right&&!reveal){
      status.textContent='再試試看。'+(hint||'先對照圖上的量。');return;
    }
    done=true;
    range.disabled=true;
    panel.querySelectorAll('input,.show,.check').forEach(el=>el.disabled=true);
    const answer=q.choices?q.choices[q.answer]:q.answer;
    status.textContent=(reveal?'答案是 '+answer+'。':'答對了！')+q.why;
    if(ellipse)stage.querySelector('.measure')?.removeAttribute('visibility');
  }
  function leave(restore=true){
    if(!active)return;
    active=null;
    delete stage.dataset.angle;
    delete main.dataset.practice;
    main.querySelectorAll('[data-locked]').forEach(el=>{el.disabled=false;delete el.dataset.locked;});
    range.disabled=false;
    get('.task').hidden=true;get('.try').hidden=false;
    if(restore&&!film){
      range.value=saved.value;
      if(lesson.cues){yaw=saved.yaw;pitch=saved.pitch;}
      go(saved.frame);
    }
  }
  function enter(q,auto=false){
    if(film||active)return;
    stop();
    active=q; done=false; resume=auto;
    saved={frame:auto?q.frame:frame,value:range.value};
    if(lesson.cues){Object.assign(saved,{yaw,pitch});yaw=pitch=0;}
    range.value=start;
    main.dataset.practice=lesson.topic;
    main.querySelectorAll('nav button,#play,#scrub,#reset,form input,form select,form button').forEach(el=>{
      if(!el.disabled){el.disabled=true;el.dataset.locked='';}
    });
    range.disabled=q.target==null;
    get('.task').hidden=false;get('.try').hidden=true;
    get('.show').disabled=false;
    get('strong').textContent=q.prompt;
    get('[role=status]').textContent='';
    const box=get('.answers');
    box.replaceChildren();
    if(q.choices){
      q.choices.forEach((v,i)=>{
        const option=document.createElement('label'),r=document.createElement('input');
        r.type='radio';r.value=i;r.name='choice';
        option.append(r,' ',v);box.append(option);
      });
    }else{
      const input=document.createElement('input');
      input.setAttribute('aria-label','輸入答案');input.maxLength=48;
      input.placeholder='輸入答案';box.append(input);
    }
    const check=document.createElement('button');
    check.textContent='檢查'; check.className='check';
    check.onclick=()=>finish(false);box.append(check);
    go(q.frame);
    if(ellipse&&q.step!==3) stage.removeAttribute('tabindex');
    else if(ellipse)stage.tabIndex=0;
    (q.target!=null?range:box.querySelector('input')).focus({preventScroll:true});
    panel.scrollIntoView({block:'nearest'});
  }
  panel.addEventListener('keydown',e=>{
    if(e.key==='Enter'&&e.target.matches('input')){e.preventDefault();finish(false);}
  });
  get('.try').onclick=()=>enter(bank[serial++%bank.length]);
  get('.show').onclick=()=>finish(true);
  get('.continue').onclick=()=>{
    leave();play.focus({preventScroll:true});
    if(resume)play.click();
  };
  if(ellipse){
    stage.tabIndex=0;stage.setAttribute('role','group');
    stage.setAttribute('aria-label','作答時拖動橢圓上的點或用左右鍵移動');
    function move(e){
      if(!active||active.step!==3||done||film)return;
      const v=stage.querySelector('svg');
      const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(v.getScreenCTM().inverse());
      stage.dataset.angle=Math.atan2((232-p.y)/lesson.fixed,(p.x-400)/start);
      seek(frame);
    }
    stage.onpointerdown=e=>{if(active&&!done){stage.setPointerCapture(e.pointerId);move(e);}};
    stage.onpointermove=e=>{if(stage.hasPointerCapture(e.pointerId))move(e);};
    stage.onkeydown=e=>{
      if(!active||active.step!==3||done||!['ArrowLeft','ArrowRight'].includes(e.key))return;
      e.preventDefault();
      stage.dataset.angle=+(stage.dataset.angle??stage.dataset.current)+(e.key==='ArrowLeft'?-.12:.12);
      seek(frame);
    };
  }
  const exportFrame=window.__seek;
  window.__seek=t=>{leave(false);exportFrame(t);};
  window.__study={
    get active(){return !!active;},
    seekFrame(f){if(!film&&Number.isFinite(f)){leave();go(f);}},
    ask(step){const q=bank.find(q=>q.step===step);if(q)enter(q);},
    tick(from,to){
      const q=bank.find(q=>from<q.frame&&q.frame<=to);
      if(q){enter(q,true);return true;}
      if(to>=+scrub.max)emit('end');
      return false;
    }
  };
})();
