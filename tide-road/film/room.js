(() => {
  'use strict';
  const el = id => document.getElementById(id);
  const video = el('picture'), room = el('room'), dialog = el('scenes');
  const slider = el('seek'), gain = el('gain'), tip = el('tip');
  const duration = Number(slider.max), fps = 60;
  let view='plates', hoverIndex=-1;
  const progress=el('track'), handle=el('handle'), clock=el('elapsed');
  let barWidth=el('timeline').clientWidth, paintedTime='', lastPosition=-1;
  let active = -1, solo = false, muted = false, scrubbing = false, resume = false, showTimer;
  let idleTimer, noteTimer, lastSync = 0, fileURL = '', requested = false, opening=0;
  const fmt = seconds => String(Math.floor(seconds / 60)).padStart(2,'0') + ':' +
    String(Math.floor(seconds % 60)).padStart(2,'0');
  const at = t => Math.max(0,items.findLastIndex(item => item.time <= t + .001));
  const icon = (id,symbol) => el(id).querySelector('use').setAttribute('href','#s-' + symbol);
  const clamp = t => Math.max(0,Math.min(duration,t));
  const hasPicture = () => !el('key').hidden;
  // The film's authored mix lives in the MP4. For the isolated score we
  // schedule one decoded audio buffer against the presentation clock.
  let ctx, data, decoded, node, output, envelope, clockOrigin=0, settleTimer;
  const music=el('music');
  const audibleTime=()=>{
    if (!ctx) return 0;
    const stamp=ctx.getOutputTimestamp?.();
    if (stamp && stamp.contextTime>0 && stamp.performanceTime>0) {
      const estimated=stamp.contextTime+(performance.now()-stamp.performanceTime)/1000;
      if (Math.abs(estimated-ctx.currentTime)<.25) return estimated;
    }
    return ctx.currentTime-(ctx.baseLatency||0)-(ctx.outputLatency||0);
  };
  // Expose the actual presentation clock for automated playback checks.
  Object.defineProperties(music,{
    currentTime:{get:()=>node?audibleTime()-clockOrigin:0},
    duration:{get:()=>data?.duration||0},
    paused:{get:()=>!node}
  });
  function stopMusic() {
    clearTimeout(settleTimer);
    if (!node) return;
    const old=node,tail=envelope,now=ctx.currentTime;
    tail.gain.cancelScheduledValues(now);
    tail.gain.setValueAtTime(tail.gain.value,now);
    tail.gain.linearRampToValueAtTime(0,now+.016);
    old.onended=()=>{old.disconnect();tail.disconnect()};
    old.stop(now+.017);
    node=null;
  }
  async function warm() {
    if (!ctx) {
      ctx=new AudioContext({sampleRate:48000,latencyHint:'interactive'});
      output=ctx.createGain();
      output.connect(ctx.destination);
      const raw=atob(music.textContent.trim());
      const bytes=new Uint8Array(raw.length);
      for (let i=0;i<raw.length;i++) bytes[i]=raw.charCodeAt(i);
      decoded=ctx.decodeAudioData(bytes.buffer);
    }
    await ctx.resume();
    data=await decoded;
    if (solo) {sync(true);volumes()}
  }
  function message(words) {
    clearTimeout(noteTimer);
    el('note').textContent = words;
    el('note').hidden = false;
    noteTimer = setTimeout(() => { el('note').hidden = true },1450);
  }
  function wake() {
    room.classList.remove('idle');
    clearTimeout(idleTimer);
    if (!video.paused && !dialog.open && !scrubbing)
      idleTimer = setTimeout(() => room.classList.add('idle'),2250);
  }
  function volumes() {
    const level = Number(gain.value);
    video.volume=level;
    video.muted=(solo&&!!data)||muted;
    if (output) output.gain.setTargetAtTime(muted||!solo?0:level,ctx.currentTime,.003);
    const off=muted || level === 0;
    gain.style.setProperty('--level',(off?0:level*100)+'%');
    icon('speaker',off?'muted':'sound');
    el('speaker').setAttribute('aria-label',off?'打开声音':'静音');
  }
  function changeTrack(state) {
    solo = state;
    el('solo').setAttribute('aria-pressed',String(solo));
    el('audioLabel').textContent=solo?'恢复原声':'纯配乐';
    volumes();
    if (solo) warm().catch(()=>{changeTrack(false);message('当前浏览器无法解码独立配乐，已切回影片原声')});
    else stopMusic();
  }
  function sync(force=false) {
    if (!solo||!data||video.paused||video.ended||scrubbing||ctx.state!=='running') return;
    if (video.readyState<2||video.seeking) return;
    if (node && Math.abs(music.currentTime-video.currentTime)<(force ? .009 : .023)) return;
    stopMusic();
    const when=ctx.currentTime+.006;
    clockOrigin=audibleTime()-video.currentTime;
    const head=Math.max(0,Math.min(.022,data.duration-duration));
    const offset=when-clockOrigin+head;
    if (offset>=data.duration) return;
    node=ctx.createBufferSource();
    node.buffer=data;
    envelope=ctx.createGain();
    envelope.gain.setValueAtTime(0,when);
    envelope.gain.linearRampToValueAtTime(1,when+.012);
    node.connect(envelope).connect(output);
    node.start(when,Math.max(0,offset));
    // The first timestamp after a seek can precede presentation by one
    // decode buffer. Recheck once the media clock is moving steadily.
    settleTimer=setTimeout(()=>sync(true),86);
  }
  function timeDisplay(t) {
    t=clamp(t);
    const chapter=at(t);
    const now=fmt(t>=duration-.03 ? Math.round(duration) : t);
    if (video.paused||el('subsecond').textContent) {
      const index=Math.floor((t+.0001)*fps);
      el('subsecond').textContent=video.paused&&t>0&&t<duration-.03 ?
        '.'+String(Math.round((index%fps)*1000/fps)).padStart(3,'0') : '';
    }
    if (paintedTime!==now || chapter!==active) {
      paintedTime=now;
      clock.textContent=now;
      slider.setAttribute('aria-valuetext',now+'　'+items[chapter].name);
    }
    if (Math.abs(t-lastPosition)>.08 || video.paused || chapter!==active || t>=duration) {
      if (!scrubbing) slider.value=t;
      lastPosition=t;
    }
    // Move only the two composited progress layers; avoid reflowing the film.
    progress.style.transform='scaleX('+(t/duration)+')';
    handle.style.transform='translate3d('+(barWidth*t/duration)+'px,0,0)';
    if (chapter!==active) {
      active=chapter;
      el('now').textContent=items[active].name;
      el('count').textContent=items[active].ordinal ? String(items[active].ordinal).padStart(2,'0') : '✦';
      const buttons=el('chapterGrid').children;
      for (let i=0;i<buttons.length;i++) {
        if (i===chapter) buttons[i].setAttribute('aria-current','true');
        else buttons[i].removeAttribute('aria-current');
      }
    }
  }
  function frame() {
    if (!scrubbing) timeDisplay(video.currentTime);
    const now=performance.now();
    if (now-lastSync>290) {sync();lastSync=now}
    if (!video.paused&&!video.ended) showTimer=requestAnimationFrame(frame);
  }
  function cancelOpening() {
    clearTimeout(opening);
    opening=0;
    room.classList.remove('opening');
  }
  function showFilm() {
    cancelOpening();
    el('key').hidden=true;
    el('start').hidden=true;
    el('screenHit').hidden=false;
  }
  function startFromCover() {
    if (opening) return;
    if (!hasPicture()||video.error||!navigator.userActivation?.isActive) {play();return}
    // Leave the media at frame zero until the cover has finished compositing.
    // Neither picture time nor the two audio timelines run during this fade.
    room.classList.add('opening');
    opening=setTimeout(play,276);
  }
  function play() {
    if (video.error) {el('missing').hidden=false;return}
    requested=true;
    if (video.ended||video.currentTime>=duration-.025) {video.currentTime=0;timeDisplay(0)}
    video.play().catch(error=>{
      cancelOpening();
      if (error.name==='NotAllowedError') el('start').onclick=play;
      if (error.name!=='AbortError') message('请再次点按播放');
    });
    if (solo&&ctx?.state!=='running') warm().catch(()=>changeTrack(false));
  }
  function toggle() {
    if (opening) {cancelOpening();return}
    if (video.paused) startFromCover();
    else {requested=false;video.pause()}
  }
  function jump(t,go) {
    showFilm();
    const value=clamp(t);
    stopMusic();
    video.currentTime=value;
    timeDisplay(value);
    if (go) play();
    wake();
  }
  function chapter(offset) {
    const index=(at(video.currentTime)+items.length+offset)%items.length;
    jump(items[index].time,!video.paused||hasPicture());
  }
  function step(dir) {
    const index=Math.max(0,Math.min(Math.round(duration*fps)-1,Math.floor((video.currentTime+.0001)*fps)+dir));
    video.pause();
    jump((index+.1)/fps,false);
    message(fmt(index/fps)+' · '+String(index%fps).padStart(2,'0')+' 帧');
  }
  function review() {
    const t=video.currentTime;
    let i=at(t+1.83);
    if (!i) i=1;
    jump(items[i].time-1.8,true);
  }
  function flipVolume() {
    if (Number(gain.value)===0) {gain.value=.74;muted=false}
    else muted=!muted;
    volumes();
  }
  async function full() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (room.requestFullscreen) await room.requestFullscreen();
      else if (video.webkitEnterFullscreen) video.webkitEnterFullscreen();
      else message('此浏览器未提供全屏功能');
    } catch {message('请使用浏览器的全屏功能')}
    wake();
  }
  video.addEventListener('play',()=>{
    showFilm();
    icon('play','pause');el('play').title='暂停 (空格)';el('play').setAttribute('aria-label','暂停');
    cancelAnimationFrame(showTimer);
    frame();
    wake();
  });
  video.addEventListener('playing',()=>sync(true));
  video.addEventListener('pause',()=>{
    stopMusic();
    icon('play','play');el('play').title='播放 (空格)';el('play').setAttribute('aria-label','播放');
    cancelAnimationFrame(showTimer);
    timeDisplay(video.currentTime);
    wake();
  });
  video.addEventListener('ended',()=>{
    requested=false;
    timeDisplay(duration);
    el('startText').textContent='重新播放';
    el('screenHit').hidden=true;
    el('key').hidden=false;
    el('start').hidden=false;
    stopMusic();
  });
  video.addEventListener('waiting',stopMusic);
  video.addEventListener('seeking',stopMusic);
  video.addEventListener('seeked',()=>{
    if (!scrubbing) timeDisplay(video.currentTime);
    sync(true);
  });
  const failed=()=>{
    if (video.error?.code===3 || /decod|codec|format/i.test(video.error?.message||'')) {
      el('why').textContent='浏览器无法解码 4K HEVC，请用支持 Main 10 的播放器打开正片。';
    } else {
      el('why').textContent='请选择同目录的《归潮公路 · 画中游》4K60 影片';
    }
    el('missing').hidden=false;stopMusic();
  };
  video.addEventListener('error',failed);
  if (video.error) failed();
  el('locate').onclick=()=>el('file').click();
  el('file').onchange=event=>{
    const file=event.target.files[0];
    if (!file) return;
    if (fileURL) URL.revokeObjectURL(fileURL);
    fileURL=URL.createObjectURL(file);
    el('missing').hidden=true;
    video.src=fileURL;
    play();
  };
  el('solo').onclick=()=>{
    changeTrack(!solo);
    message(solo?'只听配乐':'影片原声');
    wake();
  };
  el('start').onclick=startFromCover;
  el('play').onclick=toggle;
  el('screenHit').onclick=toggle;
  el('next').onclick=()=>chapter(1);
  el('speaker').onclick=flipVolume;
  el('grow').onclick=full;
  gain.oninput=()=>{muted=false;volumes()};
  document.addEventListener('fullscreenchange',()=>{
    const on=!!document.fullscreenElement;
    icon('grow',on?'small':'grow');
    el('grow').title=on?'退出全屏 (F)':'全屏 (F)';
    el('grow').setAttribute('aria-label',on?'退出全屏':'全屏');
    wake();
  });
  const timeline=el('timeline');
  new ResizeObserver(entries=>{
    barWidth=entries[0].contentRect.width;
    timeDisplay(scrubbing ? +slider.value : video.currentTime);
  }).observe(timeline);
  timeline.onpointermove=event=>{
    const rect=timeline.getBoundingClientRect();
    const x=Math.max(0,Math.min(rect.width,event.clientX-rect.left));
    const pos=x/rect.width*duration;
    const n=at(pos);
    if (n!==hoverIndex) {
      hoverIndex=n;
      el('thumb').src='data:image/jpeg;base64,'+items[n].frame;
    }
    el('tipText').textContent=fmt(pos)+'　'+items[n].name;
    tip.hidden=false;
    const radius=tip.offsetWidth/2+2;
    tip.style.left=Math.min(rect.width-radius,Math.max(radius,x))+'px';
  };
  timeline.onpointerleave=()=>{tip.hidden=true};
  slider.onpointerdown=()=>{
    resume=!video.paused;
    scrubbing=true;
    video.pause();
    showFilm();
  };
  slider.oninput=()=>{
    showFilm();
    timeDisplay(+slider.value);
    video.currentTime=+slider.value;
  };
  function release() {
    if (!scrubbing) return;
    scrubbing=false;
    video.currentTime=Number(slider.value);
    if (resume) play();
    tip.hidden=true;
    wake();
  }
  window.addEventListener('pointerup',release);
  window.addEventListener('pointercancel',release);
  function selectRange(which,focus=false) {
    const changed=which!==view;
    view=which;
    for (const id of ['plates','gates','all']) el(id).setAttribute('aria-pressed',String(id===view));
    const gates=view==='gates';
    el('lead').parentElement.hidden=gates;
    el('still').parentElement.hidden=!gates;
    el('chapterGrid').classList.toggle('cross',gates);
    const buttons=el('chapterGrid').children;
    items.forEach((chapter,i)=>{
      const button=buttons[i];
      button.hidden=gates ? !i : view==='plates'&&!chapter.ordinal;
      if (!changed||!i) return;
      const label=button.querySelector('.chapter-name'),rank=document.createElement('em');
      button.firstChild.src='data:image/jpeg;base64,'+(gates ? chapter.cross : chapter.frame);
      if(gates) {
        rank.textContent='→';
        label.replaceChildren(items[i-1].name,rank,chapter.name);
        button.title=fmt(chapter.still)+' · '+label.textContent;
      } else {
        label.textContent=chapter.name;
        if (chapter.ordinal) {
          rank.textContent=String(chapter.ordinal).padStart(2,'0');
          label.prepend(rank);
        }
        button.title=chapter.en ? chapter.en+' · '+chapter.date : '播放'+chapter.name;
      }
    });
    const item=buttons[active];
    if(item&&!item.hidden) {
      if(focus)item.focus({preventScroll:true});
      if(dialog.open)item.scrollIntoView({block:'nearest'});
    } else dialog.scrollTop=0;
  }
  for (const id of ['plates','gates','all']) el(id).onclick=()=>selectRange(id);
  function openChapters() {
    cancelOpening();
    requested=!video.paused;
    video.pause();
    tip.hidden=true;
    dialog.showModal();
    selectRange(view,true);
    wake();
  }
  function closeChapters() {dialog.close()}
  el('chapters').onclick=openChapters;
  el('close').onclick=closeChapters;
  dialog.addEventListener('close',()=>{if(requested && video.paused)play()});
  dialog.addEventListener('click',e=>{
    if (e.target!==dialog) return;
    const box=dialog.getBoundingClientRect();
    if (e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom) closeChapters();
  });
  items.forEach((item,i)=>{
    const button=document.createElement('button');
    button.title=item.en ? item.en+' · '+item.date : '播放'+item.name;
    const frame=document.createElement('img');
    frame.alt='';frame.src='data:image/jpeg;base64,'+item.frame;
    const title=document.createElement('div');title.className='tagline';
    const label=document.createElement('span');label.className='chapter-name';label.textContent=item.name;
    if (item.ordinal) {
      const rank=document.createElement('em');
      rank.textContent=String(item.ordinal).padStart(2,'0');
      label.prepend(rank);
    }
    const time=document.createElement('small');time.textContent=fmt(item.time);
    title.append(label,time);button.append(frame,title);
    button.onclick=()=>{
      requested=false;
      closeChapters();
      if(view==='gates'&&el('still').checked)jump(item.still+.001,false);
      else jump(item.time-((view==='gates'||el('lead').checked)?1.8:0),true);
    };
    button.hidden=!item.ordinal;
    el('chapterGrid').append(button);
    if (i) {
      const tick=document.createElement('span');
      tick.style.left=(item.time*100/duration)+'%';
      el('ticks').append(tick);
    }
  });
  window.addEventListener('keydown',event=>{
    if (event.ctrlKey||event.altKey||event.metaKey||dialog.open) return;
    const key=event.key.toLowerCase();
    if (event.target===gain&&key.startsWith('arrow')) return;
    if (key===' '||key==='k') toggle();
    else if (key===','||key==='，'||event.code==='Comma') step(-1);
    else if (key==='.'||key==='。'||event.code==='Period') step(1);
    else if (key==='g')review();
    else if (key==='arrowright'||key==='arrowleft') {
      const dir=key==='arrowright'?1:-1;
      if (event.shiftKey) chapter(dir);
      else jump(video.currentTime+dir*5,false);
    }
    else if (key==='m')flipVolume();
    else if (key==='c')openChapters();
    else if (key==='f')full();
    else if (key==='s')el('solo').click();
    else if (key==='home')jump(0,false);
    else return;
    event.preventDefault();wake();
  });
  room.addEventListener('pointermove',wake);
  room.addEventListener('pointerdown',wake);
  timeDisplay(0);
  volumes();
})();
