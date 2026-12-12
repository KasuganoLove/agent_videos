function listChapters(view,focus=false) {
  projector.view=view;
  const cross=view==='gates',grid=ui('chapterGrid');
  grid.classList.toggle('cross',cross);
  for(const v of ['plates','gates','all'])pressed(v,v===view);
  ui('lead').parentElement.hidden=cross;ui('still').parentElement.hidden=!cross;
  PARTS.forEach((part,i)=>{
    const b=grid.children[i],img=b.firstChild,label=b.querySelector('.chapter-name'),mark=document.createElement('em');
    b.hidden=cross?!i:view==='plates'&&!part.ordinal;
    img.src=(cross&&i?gates:thumbs)[i];
    if(cross&&i){
      mark.textContent='→';label.replaceChildren(PARTS[i-1].name,mark,part.name);
      b.title=fmt(part.still)+' · '+label.textContent;
    }else{
      label.textContent=part.name;
      if(part.ordinal){mark.textContent=String(part.ordinal).padStart(2,'0');label.prepend(mark)}
      b.title=part.en?part.en+' · '+part.date:part.name;
    }
  });
  const current=grid.children[projector.active];
  if(current&&!current.hidden&&picker.open){
    if(focus)current.focus({preventScroll:true});
    current.scrollIntoView({block:'nearest'});
  }else picker.scrollTop=0;
}
async function thumbnails(){
  // Build all 51 gallery views at launch, directly from the running renderer.
  const grid=ui('chapterGrid'),cv=document.createElement('canvas');
  cv.width=480;cv.height=200;
  const c=cv.getContext('2d',{alpha:false});c.imageSmoothingQuality='high';
  function snap(f){
    live.gpu.drawFrame(f,1,false);
    c.drawImage(stage,0,0,480,200);
    return cv.toDataURL('image/jpeg',.93);
  }
  for(let i=0;i<PARTS.length;i++){
    const part=PARTS[i];
    part.still=({6:8655,9:15874,25:16207})[part.id]??part.frame;
    const button=document.createElement('button'),frame=document.createElement('img');
    frame.alt='';const lbl=document.createElement('span');lbl.className='chapter-name';
    const line=document.createElement('div');line.className='tagline';
    const stamp=document.createElement('small');stamp.textContent=fmt(part.frame);
    line.append(lbl,stamp);button.append(frame,line);
    button.onclick=()=>{
      projector.resume=false;picker.close();
      if(projector.view==='gates'&&ui('still').checked)goTo(part.still);
      else goTo(part.frame-(projector.view==='gates'||ui('lead').checked?leadIn:0),true);
    };
    grid.append(button);
    if(i){
      const tick=document.createElement('span');tick.style.left=(part.frame/last*100)+'%';ui('ticks').append(tick);
      gates[i]=snap(part.still);
    }
    thumbs[i]=snap(({0:781,15:6286,19:10592,23:12623})[part.id]??part.picked);
    ui('detail').textContent='绘制选幕画面';
    ui('pct').textContent=(93+Math.ceil((i+1)/PARTS.length*6))+'%';
    ui('barload').style.transform='scaleX('+(.93+.06*(i+1)/PARTS.length)+')';
    if(i%4===0)await new Promise(r=>setTimeout(r,0));
  }
  listChapters('plates');
}
function openChapters(){
  projector.resume=projector.playing;pause(false);
  if(projector.explore)endView();
  setTune(false);picker.showModal();listChapters(projector.view,true);
}
function setTune(state){
  ui('tune').hidden=!state;
  ui('meter').setAttribute('aria-expanded',String(state));wake();
}
function configure(){
  const g=live.gpu;let hover=-1;
  room.querySelector('header').prepend(ui('inspect'));
  ui('totals').textContent=g.triangles.toLocaleString('en-US')+' 个三角形 · '+Object.keys(g.meshes).length+' 组场景';
  ui('driver').textContent=g.driver;
  ui('start').onclick=play;ui('play').onclick=toggle;
  ui('next').onclick=()=>seekToChapter(projector.active+1);
  ui('chapters').onclick=openChapters;ui('close').onclick=()=>picker.close();
  for(const id of ['plates','gates','all'])ui(id).onclick=()=>listChapters(id);
  picker.onclose=()=>{if(projector.resume)play();projector.resume=false};
  picker.addEventListener('click',e=>{
    if(e.target!==picker)return;
    const r=picker.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)picker.close();
  });
  ui('solo').onclick=()=>audioDesk.toggleScore();
  ui('speaker').onclick=()=>audioDesk.mute();
  gain.oninput=()=>{audioDesk.muted=false;audioDesk.levelChanged()};
  ui('grow').onclick=screenSize;
  ui('meter').onclick=()=>setTune(ui('tune').hidden);
  ui('finishTune').onclick=()=>setTune(false);
  for(const id of ['auto','simple','detail16'])ui(id).onclick=()=>selectQuality(id);
  selectQuality('auto');
  ui('orbit').onclick=()=>projector.explore?endView():beginView();
  ui('reset').onclick=resetView;ui('hide').onclick=toggleActor;ui('wording').onclick=switchText;
  ui('save').onclick=picture;ui('leave').onclick=()=>endView();
  document.addEventListener('fullscreenchange',()=>{
    const full=!!document.fullscreenElement;icon('grow',full?'small':'grow');
    ui('grow').title=full?'退出全屏 (F)':'全屏 (F)';wake();
  });
  const timeline=ui('timeline');
  new ResizeObserver(e=>{
    projector.bar=e[0].contentRect.width;
    renderTime(projector.index,!projector.playing);
  }).observe(timeline);
  timeline.onpointermove=e=>{
    const rect=timeline.getBoundingClientRect();
    const x=Math.min(rect.width,Math.max(0,e.clientX-rect.left));
    const f=bounded(x/rect.width*last),n=chapter(f);
    const tip=ui('tip');tip.hidden=false;
    if(hover!==n){ui('thumb').src=thumbs[n];hover=n;}
    ui('tipText').textContent=fmt(f)+'　'+PARTS[n].name;
    const r=tip.offsetWidth*.5+3;
    tip.style.left=Math.min(rect.width-r,Math.max(r,x))+'px';
  };
  timeline.onpointerleave=()=>ui('tip').hidden=true;
  seek.onpointerdown=()=>{
    projector.seekAfter=projector.playing;projector.scrub=true;
    pause(false);reveal();if(projector.explore)endView(false);
  };
  let scrubId=0;
  seek.oninput=()=>{
    if(!projector.scrub){goTo(+seek.value,projector.playing,true);return;}
    if(!scrubId)scrubId=requestAnimationFrame(()=>{
      scrubId=0;projector.index=bounded(+seek.value);drawStill(true);
    });
  };
  function release(){
    if(!projector.scrub)return;
    cancelAnimationFrame(scrubId);scrubId=0;
    projector.scrub=false;ui('tip').hidden=true;
    goTo(+seek.value,projector.seekAfter);
  }
  window.addEventListener('pointerup',release);window.addEventListener('pointercancel',release);
  let drag=null,moveId=0;
  function turn(){if(!moveId)moveId=requestAnimationFrame(()=>{moveId=0;if(projector.explore)drawStill(true)});}
  stage.onpointerdown=e=>{
    if(e.button!==0)return;
    drag={x:e.clientX,y:e.clientY,pose:g.spin.slice(),moved:false};
    stage.setPointerCapture(e.pointerId);
  };
  stage.onpointermove=e=>{
    if(!drag)return;
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(!drag.moved&&Math.hypot(dx,dy)<5)return;
    drag.moved=true;
    if(!projector.explore)beginView();
    stage.classList.add('drag');
    const h=stage.clientHeight;
    g.spin=[drag.pose[0]-2.51*dx/h,Math.min(1.26,Math.max(-1.26,drag.pose[1]+1.97*dy/h)),drag.pose[2]];
    turn();
  };
  stage.onpointerup=e=>{
    if(drag&&!drag.moved&&!projector.explore)toggle();
    drag=null;stage.classList.remove('drag');
  };
  stage.onpointercancel=()=>{drag=null;stage.classList.remove('drag')};
  stage.addEventListener('wheel',e=>{
    if(!projector.explore)return;
    e.preventDefault();g.spin[2]=Math.max(.52,Math.min(3.42,g.spin[2]*Math.exp(-e.deltaY*.0011)));
    turn();
  },{passive:false});
  stage.ondblclick=()=>{if(projector.explore)resetView()};
  room.addEventListener('pointermove',wake);room.addEventListener('pointerdown',wake);
  document.addEventListener('pointerdown',event=>{
    if(!ui('tune').hidden&&!ui('tune').contains(event.target)&&!ui('meter').contains(event.target))setTune(false);
  });
  window.addEventListener('keydown',e=>{
    if(!live.ready||e.ctrlKey||e.altKey||e.metaKey||picker.open)return;
    const k=e.key.toLowerCase();if(e.target===gain&&k.startsWith('arrow'))return;
    if(k==='escape'){
      if(!ui('tune').hidden)setTune(false);
      else if(projector.explore)endView();
      else return;
    }else if(k===' '||k==='k')toggle();
    else if(k==='arrowright'||k==='arrowleft'){
      const side=k==='arrowright'?1:-1;
      if(e.shiftKey)seekToChapter(projector.active+side);
      else goTo(projector.index+side*300,projector.playing);
    }
    else if(e.code==='Period'||e.code==='Comma'||k===','||k==='.'){
      const sign=e.code==='Period'||k==='.'?1:-1;
      goTo(projector.index+sign,false,e.repeat);
    }
    else if(k==='f')screenSize();
    else if(k==='g')replayGate();
    else if(k==='home')goTo(0,projector.playing);
    else if(k==='m')audioDesk.mute();
    else if(k==='s')audioDesk.toggleScore();
    else if(k==='p')picture();
    else if(k==='r')setTune(ui('tune').hidden);
    else if(k==='v')ui('orbit').click();
    else if(k==='h')toggleActor();
    else if(k==='t')switchText();
    else if(k==='c')openChapters();
    else if(k==='0'&&projector.explore)resetView();
    else return;
    e.preventDefault();wake();
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&projector.playing)pause(false)});
}
async function loaded(){
  const g=live.gpu;
  const decoding=audioDesk.prepare(g.audio,g.score);
  await thumbnails();await decoding;
  g.audio=g.score=null;
  g.drawFrame(198,2,true);g.drawFrame(13005,2,true);
  g.cover();
  if(g.gl.getError())throw Error('初始化场景时出现显卡绘制错误');
  live.ready=true;
  configure();lock(false);renderTime(0,true);
  ui('loading').hidden=true;showPlay();
}
