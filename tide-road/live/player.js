// Playback time follows the sample position at the audio device. The only
// raster assets are the glyphs, the gallery paintings and the interface props.
const ui=id=>document.getElementById(id);
const room=ui('room'),stage=ui('screen'),picker=ui('scenes'),seek=ui('seek'),gain=ui('gain');
const frames=PARTS.at(-1).end,last=frames-1;
const times=PARTS.map(p=>p.frame);
const bounded=t=>Math.min(last,Math.max(0,Math.round(t)));
const fmt=frame=>{
  let t=Math.floor(frame/60);
  return String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');
};
const chapter=f=>Math.max(0,PARTS.findLastIndex(p=>p.frame<=f));
const icon=(id,s)=>ui(id).querySelector('use').setAttribute('href','#s-'+s);
const pressed=(id,on)=>ui(id).setAttribute('aria-pressed',String(on));
const leadIn=108;
const controls=['play','next','solo','speaker','chapters','grow','orbit','meter','gain','seek'];
function lock(on){
  room.classList.toggle('busy',on);
  for(let k of controls)ui(k).disabled=on;
}
lock(true);
function showLoading(r,key) {
  const t=Math.round(r*93);
  ui('pct').textContent=t+'%';
  ui('barload').style.transform='scaleX('+t*.01+')';
  ui('detail').textContent=key.endsWith('.tex')?'调墨与套色':key.endsWith('.m4a')?'准备原声':'装配场景与动作';
}
function failed(e) {
  if(live.fail)return;
  console.error(e);
  live.fail=String(e.message||e);
  if(projector.playing)pause(false);
  ui('loading').hidden=false;ui('loading').classList.add('error');
  ui('detail').textContent='放映中断。'+live.fail+'　请用启用了图形加速的桌面版 Chrome 或 Edge 重新打开。';
  lock(true);
}
let noteTimer,idleTimer;
function note(text) {
  clearTimeout(noteTimer);ui('note').textContent=text;ui('note').hidden=false;
  noteTimer=setTimeout(()=>ui('note').hidden=true,1560);
}
function wake(){
  room.classList.remove('idle');clearTimeout(idleTimer);
  if(projector.playing&&!picker.open&&ui('tune').hidden){
    idleTimer=setTimeout(()=>room.classList.add('idle'),2300);
  }
}

const audioDesk={
  ctx:null,source:null,solo:false,muted:false,offset:0,origin:0,level:1,
  async prepare(film,album){
    const c=this.ctx=new AudioContext({sampleRate:48000,latencyHint:'interactive'});
    this.bus=c.createGain();this.bus.connect(c.destination);
    this.buffers=await Promise.all([film,album].map(data=>c.decodeAudioData(data.buffer)));
    if(this.buffers.some(x=>Math.abs(x.duration-frames/60)>.06))throw Error('解码后的音轨时长不符');
    this.levelChanged();
    c.onstatechange=()=>{if(projector.playing&&c.state!=='running')pause()};
  },
  audible(at=performance.now()){
    const c=this.ctx,stamp=c.getOutputTimestamp?.();
    if(stamp&&stamp.contextTime>0&&stamp.performanceTime>0){
      const v=stamp.contextTime+(at-stamp.performanceTime)*.001;
      if(Math.abs(c.currentTime-v)<.25)return v;
    }
    return c.currentTime-(c.baseLatency||0)-(c.outputLatency||0)+(at-performance.now())*.001;
  },
  start(frame,lead=.068){
    this.stop();
    const c=this.ctx;
    const when=c.currentTime+lead;
    this.origin=when-frame/60;this.offset=frame/60;
    this.openSource(when);
  },
  openSource(when){
    const c=this.ctx,s=c.createBufferSource(),env=c.createGain();
    const buffer=this.buffers[Number(this.solo)];s.buffer=buffer;
    s.connect(env).connect(this.bus);
    env.gain.setValueAtTime(0,when);env.gain.linearRampToValueAtTime(1,when+.007);
    this.source={s,env};
    const priming=Math.max(0,Math.min(.022,buffer.duration-frames/60));
    s.start(when,Math.max(0,Math.min(buffer.duration-.0005,when-this.origin+priming)));
  },
  stop(){
    if(!this.source)return;
    const {s,env}=this.source;this.source=null;
    const t=this.ctx.currentTime;
    env.gain.cancelScheduledValues(t);env.gain.setValueAtTime(env.gain.value,t);
    env.gain.linearRampToValueAtTime(0,t+.012);
    s.onended=()=>{s.disconnect();env.disconnect()};
    s.stop(t+.013);
  },
  toggleScore(){
    this.solo=!this.solo;
    if(projector.playing){this.stop();this.openSource(this.ctx.currentTime+.009)}
    ui('audioLabel').textContent=this.solo?'影片原声':'纯配乐';
    pressed('solo',this.solo);note(this.solo?'纯配乐':'影片原声');
  },
  levelChanged(){
    this.level=Number(gain.value);
    const vol=this.muted?0:this.level;
    this.bus.gain.setTargetAtTime(vol,this.ctx.currentTime,.007);
    icon('speaker',vol===0?'muted':'sound');
    ui('speaker').ariaLabel=vol?'静音':'打开声音';
    gain.style.setProperty('--level',vol*100+'%');
  },
  mute(){
    if(!Number(gain.value)){gain.value=.7;this.muted=false}else this.muted=!this.muted;
    this.levelChanged();
  }
};

const projector={
  index:0,playing:false,cover:true,explore:false,mode:'auto',active:-1,anim:0,
  pending:0,scrub:false,seekAfter:false,view:'plates',resume:false,previous:0,bar:0,
  timing:{frames:0,skipped:0,fps:0,passes:0,number:0},
  level:1,backlog:0,heading:0,show:0,solo:false
};
const thumbs=[],gates=[];
const qualityText={
  auto:'按镜头分配采样次数，用物体和相机的实际位移计算运动模糊。以 60 帧为目标，暂停时细绘。',
  simple:'每帧绘制一次，保留原始分辨率和实时光影。适合图形负载较高时使用。',
  detail16:'每幅画面都做 16 次快门采样。音轨保持原速，显示帧率取决于显卡性能。'
};
function selectQuality(tier){
  projector.mode=tier;projector.level=1;projector.backlog=0;
  for(const k of Object.keys(qualityText))pressed(k,k===tier);
  ui('quality').textContent=qualityText[tier];
}
function renderTime(f,paused=false){
  const c=chapter(f);
  if(projector.active!==c){
    projector.active=c;const part=PARTS[c];
    ui('now').textContent=part.name;ui('count').textContent=part.ordinal?String(part.ordinal).padStart(2,'0'):'✦';
    const buttons=ui('chapterGrid').children;
    for(let j=0;j<buttons.length;j++){
      if(j===c)buttons[j].setAttribute('aria-current','true');else buttons[j].removeAttribute('aria-current');
    }
  }
  const s=fmt(f>=last?frames+29:f);
  if(ui('elapsed').textContent!==s)ui('elapsed').textContent=s;
  if(paused||ui('subsecond').textContent)ui('subsecond').textContent=paused&&f>0&&f<last?'.'+String(Math.round((f%60)*1000/60)).padStart(3,'0'):'';
  if(!projector.scrub&&(paused||Math.abs(f-Number(seek.value))>=6||f>=last))seek.value=f;
  if(paused||!(f%30))seek.setAttribute('aria-valuetext',s+' '+PARTS[c].name);
  ui('track').style.transform='scaleX('+(f/last)+')';
  ui('handle').style.transform='translate3d('+projector.bar*f/last+'px,0,0)';
}
function displayStatus(){
  const s=projector.timing;
  ui('speed').textContent=projector.playing?(s.fps?s.fps.toFixed(1)+' fps':'放映中')+'  ·  '+Math.max(1,s.passes)+' 次':projector.cover?'封面':'暂停';
}
function showPlay(){
  const on=projector.playing;
  icon('play',on?'pause':'play');ui('play').title=on?'暂停 (空格)':'播放 (空格)';
  ui('play').ariaLabel=on?'暂停':'播放';
  ui('start').hidden=!projector.cover;displayStatus();
}
let refined=0;
function drawStill(quick=false){
  clearTimeout(refined);
  if(projector.cover){live.gpu.cover();return;}
  const f=projector.index;
  live.gpu.drawFrame(f,quick?1:16,false);
  renderTime(f,true);displayStatus();
  if(quick)refined=setTimeout(()=>{if(!projector.playing&&!projector.scrub&&f===projector.index)drawStill(false)},157);
}
function pause(refresh=true) {
  projector.pending++;
  if(projector.playing){
    projector.playing=false;audioDesk.stop();
    cancelAnimationFrame(projector.anim);
  }
  if(refresh&&!projector.cover)drawStill();
  showPlay();wake();
}
function reveal(){
  projector.cover=false;ui('start').hidden=true;
}
function goTo(f,run=false,preview=false){
  pause(false);reveal();
  projector.index=bounded(f);
  renderTime(projector.index,true);
  if(run)play();else drawStill(preview);
}
function seekToChapter(i){
  goTo(PARTS[(i+PARTS.length)%PARTS.length].frame,projector.playing||projector.cover);
}
function replayGate(){
  const c=Math.min(PARTS.length-1,Math.max(1,chapter(projector.index+leadIn+2)));
  goTo(PARTS[c].frame-leadIn,true);
}
function after(){
  pause(false);projector.index=last;
  projector.cover=true;
  ui('startText').textContent='重新播放';
  renderTime(last,true);showPlay();
  live.gpu.cover();
}
function advance(ms){
  if(!projector.playing)return;
  const raw=Math.max(audioDesk.offset,(audioDesk.audible(ms)-audioDesk.origin))*60;
  const s=projector.timing;
  let f=Math.round(raw);
  // A display clock close to 60 Hz can wobble across an exact half-frame.
  // Use a small phase window, without letting the picture drift from audio.
  const gap=raw-projector.index;
  if(gap>.55&&gap<1.92)f=projector.index+1;
  if(raw>=frames-.14){after();return;}
  if(f>projector.index&&f<frames){
    const missing=f-projector.index-1;
    if(missing>0){
      s.skipped+=missing;
      projector.backlog+=Math.min(5,missing*2.25);
    }else if(gap>1.57&&projector.mode==='auto')projector.backlog+=2.3;
    else projector.backlog=Math.max(0,projector.backlog-.14);
    if(projector.backlog>4.5){projector.level=.55;projector.backlog=4;}
    if(projector.backlog<.2)projector.level=1;
    const g=live.gpu;let taps=1;
    if(projector.mode==='auto')taps=Math.max(1,Math.floor(g.ideal(f)*projector.level));
    if(projector.mode==='detail16')taps=16;
    g.drawFrame(f,taps,projector.mode==='auto');
    s.frames++;s.passes=taps;
    projector.index=f;renderTime(f);
    if(ms-projector.previous>=650){
      s.fps=(s.frames-s.number)*1000/(ms-projector.previous);
      projector.previous=ms;s.number=s.frames;displayStatus();
    }
  }
  projector.anim=requestAnimationFrame(advance);
}
async function play(){
  if(!live.ready||projector.playing)return;
  clearTimeout(refined);
  const key=++projector.pending;
  if(projector.explore)endView(false);
  if(audioDesk.ctx.state!=='running')await audioDesk.ctx.resume();
  if(key!==projector.pending)return;
  reveal();
  const p=projector;
  if(p.index>=last)p.index=0;
  p.playing=true;
  p.level=1;p.backlog=0;
  p.timing={frames:1,skipped:0,passes:1,number:0,fps:0};
  p.previous=performance.now();
  live.gpu.drawFrame(p.index,p.mode==='detail16'?16:2,p.mode==='auto');
  audioDesk.start(p.index,p.mode==='detail16'?.121:.05);
  showPlay();renderTime(p.index);
  p.anim=requestAnimationFrame(advance);wake();
}
function toggle(){if(projector.playing)pause();else play()}
function screenSize(){
  document.fullscreenElement?document.exitFullscreen():room.requestFullscreen().catch(()=>note('请用浏览器的全屏功能'));
}
function resetView(){
  live.gpu.spin=[0,0,1];drawStill();
}
function cameraHome(){
  const g=live.gpu;g.spin=[0,0,1];g.omit=false;g.isolate=false;g.noCaption=false;
  ui('hide').textContent='隐藏鹈鹕';ui('wording').textContent='隐藏字幕';pressed('hide',false);pressed('wording',false);
}
function beginView(){
  pause(false);if(projector.cover||projector.index===0||projector.index===last)projector.index=roundPick(3);
  reveal();projector.explore=true;
  ui('inspect').hidden=false;room.classList.add('explore');pressed('orbit',true);
  drawStill();
}
function roundPick(id){return PARTS.find(x=>x.id===id).picked}
function endView(refresh=true){
  projector.explore=false;cameraHome();
  room.classList.remove('explore');ui('inspect').hidden=true;pressed('orbit',false);
  if(refresh)drawStill();
}
function picture(){
  if(projector.playing)pause(false);
  drawStill();
  stage.toBlob(raw=>{
    if(!raw){note('当前浏览器未能保存截图');return}
    const a=document.createElement('a');
    a.href=URL.createObjectURL(raw);a.download='画中游-'+(projector.cover?'海报':projector.index)+'.png';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),3000);
  },'image/png');
}
function toggleActor(){
  if(!projector.explore)beginView();
  const g=live.gpu;
  g.omit=!g.omit;
  ui('hide').textContent=g.omit?'显示鹈鹕':'隐藏鹈鹕';pressed('hide',g.omit);
  drawStill();
}
function switchText(){
  if(!projector.explore)beginView();
  const g=live.gpu;g.noCaption=!g.noCaption;
  ui('wording').textContent=g.noCaption?'显示字幕':'隐藏字幕';pressed('wording',g.noCaption);
  drawStill();
}
