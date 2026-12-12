// Film matrices are stored column-major. Nothing in the animation payload is a screen image.
'use strict';
class PoseBank {
  constructor(raw) {
    const [version,id,start,count,knots,width,num,bones]=new Uint32Array(raw.buffer,0,8);
    if((version!==4&&version!==5)||!width)throw Error('动作数据有误');
    this.start=start; this.count=count;this.knots=knots;this.width=width;this.id=id;this.bones=bones;
    let address=32;
    this.knotsAt=new Float32Array(raw.buffer,address,knots).slice();address+=4*knots;
    this.out=new Float32Array(raw.buffer,address,width).slice();address+=4*width;
    this.earlier=this.out.slice();this.later=this.out.slice();
    this.channel=new Uint32Array(raw.buffer,address,num).slice();address+=4*num;
    this.rows=version===5?decodeJoints(raw,address,count,num):decodePlanes(raw,address,count*knots,num,true);
    this.held=[16,20,21].includes(id);
  }
  sample(index,delta,out=this.out) {
    const frame=Math.min(this.count-1,Math.max(0,index-this.start));
    const ticks=this.knotsAt;
    const keys=this.knots;
    const {channel,rows}=this;
    const n=channel.length;
    let hi=0;
    while(hi<keys-1&&ticks[hi]<delta)hi++;
    let lo=hi>0?hi-1:0;
    const w=hi===lo?1:Math.max(0,Math.min(1,(delta-ticks[lo])/(ticks[hi]-ticks[lo])));
    const b=(frame*keys+lo)*n;
    const c=(frame*keys+hi)*n;
    if(w>=.99999) {
      for(let i=0;i<n;i++)out[channel[i]]=rows[c+i];
    } else {
      for(let i=0;i<n;i++) {
        const k=channel[i],v=rows[b+i];
        out[k]=v+(rows[c+i]-v)*w;
      }
      // At the held animation's step, the shutter sees a complete old or
      // new joint pose. Keep spatial camera interpolation independent.
      if(this.held&&keys===3&&delta<0) {
        const h=frame*keys*n;
        let jump=false;
        for(let i=0;i<n;i++) {
          const k=channel[i];if(k<192)continue;
          if(Math.abs(rows[h+i]-rows[h+n+i])>.23){jump=true;break;}
        }
        if(jump)for(let i=0;i<n;i++){const k=channel[i];if(k>=192)out[k]=rows[h+i];}
      }
      out[178]=Math.round(out[178]);
    }
    return out;
  }
}
function decodeJoints(raw,offset,n,ch){
  const count=new Uint32Array(raw.buffer,offset,1)[0];
  const ids=new Uint32Array(raw.buffer,offset+4,ch);
  const m=n*3,addr=offset+4+ch*4;
  if(raw.length!==addr+count*m*4)throw Error('关节流长度不符');
  const tracks=new Uint32Array(m*count);
  function unpack(i){
    const z=raw[i]|(raw[i+m]<<8)|(raw[i+2*m]<<16)|(raw[i+3*m]<<24);
    return (z>>>1)^-(z&1);
  }
  for(let k=0;k<count;k++){
    let a=0,b=0,c=0,prior=0,last=0,t=k;
    const end=addr+m*(4*k+1);
    for(let i=end-m;i<end;i+=3){
      a=(a+unpack(i))|0;b=(b+unpack(i+1))|0;c=(c+unpack(i+2))|0;
      const first=(a+prior*2)|0,mid=(b+prior)|0;
      prior=(c+mid)|0;
      last=(last+first)|0;tracks[t]=last;t+=count;
      last=(last+mid)|0;tracks[t]=last;t+=count;
      last=(last+prior)|0;tracks[t]=last;t+=count;
    }
  }
  const restored=new Uint32Array(m*ch);
  for(let t=0,d=0,row=0;t<m;t++,row+=count){
    for(let k=0;k<ch;k++){
      const v=ids[k];
      restored[d++]=tracks[row+(v&0x7fffffff)]^(v&0x80000000);
    }
  }
  return new Float32Array(restored.buffer);
}
function unfilter(raw,w,h){
  const image=new Uint8Array(w*h*3);
  const n=w*h;
  for(let y=0,q=0,k=0;y<h;y++){
    let r=0,g=0,b=0;
    for(let x=0;x<w;x++,q++){
      r+=raw[q];g+=raw[n+q];b+=raw[n+n+q];
      image[k++]=r+g;image[k++]=g;image[k++]=b+g;
    }
  }
  return image;
}
function decodePlanes(data,offset,n,stride,delta,indices=false){
  // Undo a byte shuffle and an optional reversible integer predictor.
  const raw=new Uint32Array(n*stride);
  for(let col=0;col<stride;col++){
    let o=offset+col*n*4,prev=0,k=col;
    for(let i=o;i<o+n;i++,k+=stride) {
      const x=data[i]|(data[i+n]<<8)|(data[i+2*n]<<16)|(data[i+3*n]<<24);
      prev=delta?(x+prev)|0:x;
      raw[k]=prev;
    }
  }
  return indices?raw:new Float32Array(raw.buffer);
}
function filmPoint(matrix,buffer,at,target) {
  const x=buffer[at],y=buffer[at+1],z=buffer[at+2],m=matrix;
  const w=x*m[3]+y*m[7]+z*m[11]+m[15];
  const p=Math.abs(w)<1e-8?1e-8:w;
  target[0]=.5+.5*(x*m[0]+y*m[4]+z*m[8]+m[12])/p;
  target[1]=.5+.5*(x*m[1]+y*m[5]+z*m[9]+m[13])/p;
  target[2]=w;
  return target;
}
function jittered(arr,o,x,y,inv=false) {
  const q=arr.slice(o,o+16);
  if(inv)for(let j=0;j<4;j++)q[12+j]+=x*q[j]+y*q[j+4];
  else for(let j=0;j<16;j+=4){q[j]-=x*q[j+3];q[j+1]-=y*q[j+3];}
  return q;
}
function sequence(index,base){let v=0,m=1/base;while(index>0){v+=(index%base)*m;index=Math.floor(index/base);m/=base;}return v;}
function shutter(k){
  const list=[];let x=0,y=0;
  for(let i=0;i<k;i++) {
    let a=sequence(i+1,2),b=sequence(i+1,3);
    x+=a/k;y+=b/k;
    list.push({x:a,y:b,t:((i+.5)/k-.5)*192/360});
  }
  for(let s of list){s.x=(s.x-x)*.85;s.y=(s.y-y)*.85;}
  return list;
}
class Screen {
  constructor(canvas,sources,samples=4) {
    this.canvas=canvas;
    const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,
      powerPreference:'high-performance',preserveDrawingBuffer:false,premultipliedAlpha:false});
    if(!gl)throw Error('需要启用 WebGL 2 和硬件加速');
    this.gl=gl;
    const ext=gl.getExtension('WEBGL_debug_renderer_info');
    this.driver=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'WebGL 2';
    this.multi=gl.getExtension('WEBGL_multi_draw');
    this.counts=new Int32Array(4096);this.offsets=new Int32Array(4096);this.cull=true;
    this.frustum=new Float32Array(42);this.clip=null;
    if(!gl.getExtension('EXT_color_buffer_float'))throw Error('显卡需要支持浮点颜色缓冲');
    gl.getExtension('EXT_float_blend');gl.getExtension('OES_texture_float_linear');
    this.timer=gl.getExtension('EXT_disjoint_timer_query_webgl2');
    this.w=canvas.width;this.h=canvas.height;this.msaa=samples;
    this.textures={};this.poses={};this.meshes={};this.programs={};this.passes={};
    this.map=null;this.audio=null;this.triangles=0;
    this.cut=new Set([0,10368,11952,11970,11988,12006,12024]);
    this.shutters=Array.from({length:17},(_,i)=>shutter(i));
    this.omit=false;this.noCaption=false;this.spin=[0,0,1];this.isolate=false;
    this.point=new Float32Array(3);this.temp=new Float32Array(3);
    this.current=null;this.active=null;this.seen=[];this.queryAPI=null;
    gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.disable(gl.DITHER);gl.depthFunc(gl.LEQUAL);
    this.quad=gl.createVertexArray();
    this.compile(sources);
    this.allocate();
  }
  compile(sources) {
    const gl=this.gl,S={},programs=this.programs;
    for(const [n,source] of Object.entries(sources)) {
      const s=gl.createShader(n.endsWith('.vert')?gl.VERTEX_SHADER:gl.FRAGMENT_SHADER);
      gl.shaderSource(s,source);gl.compileShader(s);S[n]=s;
    }
    for(const [key,f] of Object.entries(S)){
      if(!key.endsWith('frag'))continue;
      const name=key.split('.')[0];
      const vertex=['light','shadow','sea','trail'].includes(name)?'light.vert':'quad.vert';
      const p=gl.createProgram();
      gl.attachShader(p,S[vertex]);gl.attachShader(p,f);gl.linkProgram(p);
      programs[name]={p,u:{}};
    }
    this.ready=()=>{
      for(const [n,s] of Object.entries(S)){
        if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(n+' '+gl.getShaderInfoLog(s));
        gl.deleteShader(s);
      }
      const fix={shadowFar:0,shadowClose:1,noiseTex:2,mirrored:3,beauty:4,normalZ:5,glow:6,grain:2,type:7,
        shafts:8,bezel:10,trail0:11,trail1:12,trail2:13,joints:15,plates:6,returnWall:7,nameCard:8,
        src:4,leftScene:0,rightScene:1,driftTex:14,inkPanel:0,goldPanel:1,nightPanel:2,lettering:7};
      for(const [name,{p,u}] of Object.entries(programs)){
        if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(name+' '+gl.getProgramInfoLog(p));
        gl.useProgram(p);
        for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){
          const v=gl.getActiveUniform(p,i);
          u[v.name]=gl.getUniformLocation(p,v.name);
        }
        for(const [n,unit] of Object.entries(fix))if(u[n]!=null)gl.uniform1i(u[n],unit);
        if(u.resolution)gl.uniform2f(u.resolution,this.w,this.h);
      }
      this.current=null;this.quality=this.msaa;
    };
  }
  tex(w,h,internal,linear=true,repeat=false,mip=false) {
    const g=this.gl,t=g.createTexture();
    g.bindTexture(g.TEXTURE_2D,t);
    g.texStorage2D(g.TEXTURE_2D,mip?1+Math.floor(Math.log2(Math.max(w,h))):1,internal,w,h);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,mip?g.LINEAR_MIPMAP_LINEAR:linear?g.LINEAR:g.NEAREST);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,linear?g.LINEAR:g.NEAREST);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,repeat?g.REPEAT:g.CLAMP_TO_EDGE);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,repeat?g.REPEAT:g.CLAMP_TO_EDGE);
    if(internal===g.DEPTH_COMPONENT24){
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_COMPARE_FUNC,g.LEQUAL);
    }
    return t;
  }
  target(w,h,n=1,depth=false,ms=0,red=false){
    const gl=this.gl,f=gl.createFramebuffer(),set=[],ids=[];
    gl.bindFramebuffer(gl.FRAMEBUFFER,f);
    function attach(point,fmt){
      const r=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,r);
      if(ms)gl.renderbufferStorageMultisample(gl.RENDERBUFFER,ms,fmt,w,h);
      else gl.renderbufferStorage(gl.RENDERBUFFER,fmt,w,h);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER,point,gl.RENDERBUFFER,r);
    }
    for(let k=0;k<n;k++){
      const id=gl.COLOR_ATTACHMENT0+k,format=red?gl.R8:k===2?gl.RG16F:gl.RGBA16F;
      ids.push(id);
      if(ms)attach(id,format);
      else{
        set[k]=this.tex(w,h,format,true,red);
        gl.framebufferTexture2D(gl.FRAMEBUFFER,id,gl.TEXTURE_2D,set[k],0);
      }
    }
    if(!n){
      const d=this.tex(w,h,gl.DEPTH_COMPONENT24);
      set.push(d);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,d,0);
      gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
    }else {
      gl.drawBuffers(ids);
      if(depth)attach(gl.DEPTH_ATTACHMENT,gl.DEPTH_COMPONENT24);
    }
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)
      throw Error('无法建立帧缓冲 '+w+'×'+h+' ('+ms+') '+gl.getError());
    return {f,w,h,set};
  }
  allocate(){
    const {w,h,gl}=this;
    let possible=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES);
    if(this.msaa&&!possible.includes(this.msaa))this.msaa=Array.from(possible).filter(x=>x<=this.msaa&&x>1)[0]||0;
    this.joints=this.tex(4,1024,gl.RGBA32F,false);
    this.shadow=[this.target(4096,4096,0),this.target(3072,3072,0)];
    this.back=this.target(w,h,3,true);
    this.gbuffer=this.msaa?this.target(w,h,3,true,this.msaa):this.back;
    this.developed=this.target(w,h);
    this.mirror=this.target(w>>1,h>>1,1,true);
    this.light=[this.target(w>>2,h>>2),this.target(w>>2,h>>2)];
    this.rays=this.target(Math.floor(w/3),Math.floor(h/3));
    this.traces=[0,1,2].map(()=>this.target(w,h,1,false,0,true));
    this.panels=[0,1].map(()=>this.target(w,h));
    this.result=this.target(w,h);this.sum=this.target(w,h);
    this.empty=this.tex(1,1,gl.RGBA8);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  accept(name,data){
    const gl=this.gl;
    if(name==='map.bin'){this.map=new Float32Array(data.buffer);return;}
    if(name==='sound.m4a'){this.audio=data;return;}
    if(name==='score.m4a'){this.score=data;return;}
    if(name.endsWith('.anim')){
      const motion=new PoseBank(data);this.poses[motion.id]=motion;return;
    }
    if(name.endsWith('.tex')){
      const [w,h,c,mip,x,y,cw,ch]=new Uint32Array(data.buffer,0,8);
      const t=this.tex(w,h,c===4?gl.RGBA8:gl.RGB8,true,name==='noise.tex',mip);
      const image=mip&2?unfilter(data.subarray(32),cw,ch):data.subarray(32);
      gl.texSubImage2D(gl.TEXTURE_2D,0,x,y,cw,ch,c===4?gl.RGBA:gl.RGB,gl.UNSIGNED_BYTE,image);
      if(mip)gl.generateMipmap(gl.TEXTURE_2D);
      this.textures[name.slice(0,-4)]=t;
      return;
    }
    if(!name.endsWith('.geo'))throw Error('Unknown '+name);
    const [v,e,n]=new Uint32Array(data.buffer,0,3);
    if(v!==4)throw Error('无效的网格');
    const list=[];let p=16;
    for(let j=0;j<n;j++){
      const [flags,nv,ni]=new Uint32Array(data.buffer,p,3);p+=16;
      const vao=gl.createVertexArray();gl.bindVertexArray(vao);
      const vbo=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vbo);
      gl.bufferData(gl.ARRAY_BUFFER,decodePlanes(data,p,nv,14,false),gl.STATIC_DRAW);p+=nv*56;
      for(let a=0;a<5;a++){
        gl.enableVertexAttribArray(a);
        gl.vertexAttribPointer(a,a===4?2:3,gl.FLOAT,false,56,a*12);
      }
      const ibo=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ibo);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,decodePlanes(data,p,ni,1,true,true),gl.STATIC_DRAW);p+=ni*4;
      const bounds=BOUNDS[e][j];
      list.push({flags,count:ni,vao,vbo,ibo,bounds:bounds&&new Float32Array(bounds.flat())});
      this.triangles+=ni/3;
    }
    if(p!==data.byteLength)throw Error('网格长度不符');
    this.meshes[e]=list;
    gl.bindVertexArray(null);
  }
  use(key){
    const spec=this.programs[key];
    if(spec!==this.current){this.gl.useProgram(spec.p);this.current=spec;}
    return spec.u;
  }
  bind(unit,texture) {
    const g=this.gl;
    g.activeTexture(g.TEXTURE0+unit);g.bindTexture(g.TEXTURE_2D,texture||this.empty);
  }
  fbo(t){
    const g=this.gl;
    g.bindFramebuffer(g.FRAMEBUFFER,t?t.f:null);
    g.viewport(0,0,t?t.w:this.w,t?t.h:this.h);
    if(this.clip&&t){
      const x=Math.floor(this.clip[0]*t.w);
      g.scissor(x,0,Math.max(0,Math.ceil(this.clip[1]*t.w)-x),t.h);
    }
  }
  planes(m,offset=0){
    const f=this.frustum;
    for(let k=0;k<6;k++){
      const p=offset+(k>>1),j=7*k,s=k%2===0?1:-1;
      for(let i=0;i<4;i++)f[j+i]=m[offset+i*4+3]+s*m[p+i*4];
      for(let i=0;i<3;i++)f[j+4+i]=Math.abs(f[j+i]);
    }
  }
  draw(part){
    const g=this.gl;g.bindVertexArray(part.vao);
    const b=part.bounds;
    if(!this.cull||!b){g.drawElements(g.TRIANGLES,part.count,g.UNSIGNED_INT,0);return;}
    const f=this.frustum,counts=this.counts,offsets=this.offsets;
    let n=0,begin=-1,i=0;
    for(let k=0;k<b.length;k+=6,i+=BLOCK){
      const x=b[k],y=b[k+1],z=b[k+2],w=b[k+3],h=b[k+4],d=b[k+5];
      let keep=true;
      if(w<50000)for(let j=0;j<42;j+=7){
        if(f[j]*x+f[j+1]*y+f[j+2]*z+f[j+3]+w*f[j+4]+h*f[j+5]+d*f[j+6]<0){
          keep=false;break;
        }
      }
      if(keep){if(begin<0)begin=i;}
      else if(begin>=0){counts[n]=i-begin;offsets[n]=begin*4;n++;begin=-1;}
    }
    if(begin>=0){counts[n]=part.count-begin;offsets[n]=begin*4;n++;}
    if(this.multi&&n>1)this.multi.multiDrawElementsWEBGL(g.TRIANGLES,counts,0,g.UNSIGNED_INT,offsets,0,n);
    else for(let k=0;k<n;k++)g.drawElements(g.TRIANGLES,counts[k],g.UNSIGNED_INT,offsets[k]);
  }
  plane(){const g=this.gl;g.bindVertexArray(this.quad);g.drawArrays(g.TRIANGLES,0,3);}
  updateBones(buffer,offset,n,line=0){
    const g=this.gl;
    this.bind(15,this.joints);
    g.texSubImage2D(g.TEXTURE_2D,0,0,line,4,n,g.RGBA,g.FLOAT,buffer,offset);
  }
  setup(u,p,e){
    const gl=this.gl;
    gl.uniform1i(u.era,e);
    gl.uniform1f(u.time,p[99]);gl.uniform1f(u.age,p[107]);gl.uniform1f(u.filmTime,p[111]);
    gl.uniform1f(u.motion,p[103]);gl.uniform1f(u.gale,p[155]);
    gl.uniform3fv(u.hero,p,108,3);
  }
  globals(key,p,e) {
    const gl=this.gl,u=this.use(key);
    this.setup(u,p,e);
    gl.uniformMatrix4fv(u.solarMatrix,false,p,32,16);
    gl.uniformMatrix4fv(u.nearMatrix,false,p,48,16);
    for(const [key,i] of Screen.triplets)if(u[key])gl.uniform3fv(u[key],p,i,3);
    for(const [key,i] of Screen.scalars)if(u[key])gl.uniform1f(u[key],p[i]);
    return u;
  }
  resolve(){
    if(this.gbuffer===this.back)return;
    const {gl,w,h}=this;
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER,this.gbuffer.f);
    gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,this.back.f);
    for(let i=0;i<3;i++){
      gl.readBuffer(gl.COLOR_ATTACHMENT0+i);
      gl.drawBuffers([i===0?gl.COLOR_ATTACHMENT0:gl.NONE,i===1?gl.COLOR_ATTACHMENT1:gl.NONE,i===2?gl.COLOR_ATTACHMENT2:gl.NONE]);
      gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST);
    }
    gl.drawBuffers([gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]);
    gl.readBuffer(gl.COLOR_ATTACHMENT0);
  }
  lag(p,clips,e,parts,jx,jy){
    const gl=this.gl,u=this.use('trail');
    gl.disable(gl.DEPTH_TEST);
    let ptr=192+clips.bones*16;
    for(let j=0;j<3;j++){
      const dst=this.traces[j];
      this.updateBones(p,ptr+24,clips.bones);
      this.fbo(dst);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniformMatrix4fv(u.VP,false,jittered(p,ptr,jx,jy));
      gl.uniform1i(u.era,19);gl.uniform1f(u.age,p[ptr+21]);gl.uniform1f(u.time,p[ptr+19]);gl.uniform1f(u.motion,p[ptr+20]);
      gl.uniform3fv(u.hero,p,ptr+16,3);
      if(!this.omit)for(const d of parts)if(d.flags&16||((d.flags&32)&&p[ptr+21]>=4.8&&p[ptr+21]<5.4))this.draw(d);
      this.bind(11+j,dst.set[0]);
      ptr+=24+clips.bones*16;
    }
  }
  solids(t,parts,p,e,m,im,reflect){
    const gl=this.gl;
    this.fbo(t);gl.clearColor(.48,.53,.56,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.disable(gl.DEPTH_TEST);
    const a=this.use('sky'),view=reflect?100:96;
    gl.uniform3fv(a.eye,p,view,3);gl.uniformMatrix4fv(a.iVP,false,im);this.plane();
    gl.enable(gl.DEPTH_TEST);
    const b=this.use('light');
    gl.uniformMatrix4fv(b.VP,false,m);gl.uniform3fv(b.eye,p,view,3);gl.uniform1f(b.clipHeight,reflect?p[179]+.005:-5000);
    this.planes(m);
    for(const part of parts){
      if((part.flags&4)||(reflect&&!(part.flags&2))||(this.omit&&(part.flags&16))||(this.isolate&&!(part.flags&16)))continue;
      this.draw(part);
    }
  }
  scene(id,index,jitter,dst,gateSide=0,ratio=0,still=null) {
    const {gl,w,h}=this;
    const clip=this.poses[id],parts=this.meshes[id];
    const changed=this.spin[0]||this.spin[1]||this.spin[2]!==1;
    let p=still||clip.sample(index,jitter.t);
    if(changed){p=p.slice();orbit(p,...this.spin);}
    const expose=this.sweep>0&&!changed&&useMotion(id,p[107]);
    if(expose){
      clip.sample(index,this.cut.has(index)?0:-.25,clip.earlier);
      clip.sample(index,.25,clip.later);
      this.updateBones(clip.earlier,192,clip.bones,320);this.updateBones(clip.later,192,clip.bones,640);
    }
    const jx=2*jitter.x/w,jy=2*jitter.y/h;
    const vp=jittered(p,0,jx,jy),inv=jittered(p,16,jx,jy,true);
    if(id===19)this.lag(p,clip,id,parts,jx,jy);
    this.updateBones(p,192,clip.bones);
    gl.enable(gl.DEPTH_TEST);
    const sh=this.use('shadow');this.setup(sh,p,id);
    const dryInk=[10,11,15,18,20,24].includes(id);
    for(let k=0;k<2&&!dryInk;k++) {
      this.fbo(this.shadow[k]);gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.uniformMatrix4fv(sh.VP,false,p,32+16*k,16);
      this.planes(p,32+16*k);
      for(const part of parts)if(part.flags&1&&(!k||!(part.flags&8))&&(!this.omit||!(part.flags&16))&&(!this.isolate||(part.flags&16)))this.draw(part);
    }
    this.bind(0,this.shadow[0].set[0]);this.bind(1,this.shadow[1].set[0]);this.bind(2,this.textures.noise);
    if(gateSide&&this.cull){
      // Keep a border for the bloom falloff, gate decoration and the widest
      // ink front. The two directional shadow cameras remain unrestricted.
      const center=filmPoint(vp,p,180,this.point)[0]-ratio*(.61+.46*ratio*ratio);
      const sat=x=>Math.min(1,Math.max(0,x));
      this.clip=gateSide<0?[0,sat(center+.151)]:[sat(center-.151),1];
      // Lens flares and lamps query a texel that can be across the gate.
      // Include those witnesses before reducing the shaded viewport.
      if(this.clip[1]>this.clip[0]&&!pureInk(id)){
        const witness=(xyz,offset)=>{
          const q=filmPoint(vp,xyz,offset,this.point);
          if(q[2]<=0)return;
          this.clip[0]=sat(Math.min(this.clip[0],sat(q[0])-.009));
          this.clip[1]=sat(Math.max(this.clip[1],sat(q[0])+.009));
        };
        if(p[175]>0){
          for(let n=0;n<3;n++)this.temp[n]=p[96+n]+p[104+n]*120;
          witness(this.temp,0);
        }
        if(p[119]>0)witness(p,112);
        if(p[123]>0)witness(p,120);
      }
      gl.enable(gl.SCISSOR_TEST);
    }
    for(let key of ['sky','light']){
      const u=this.globals(key,p,id);
      gl.uniform1f(u.rangeRatio,expose?this.sweep:0);
      if(expose){
        gl.uniformMatrix4fv(u.openVP,false,clip.earlier,0,16);
        gl.uniformMatrix4fv(u.closeVP,false,clip.later,0,16);
      }
    }
    for(let n=0;n<3;n++)this.bind(n+6,id===25?this.textures['press'+n]:this.empty);
    const wet=p[179]>-500&&!this.isolate;
    const reflectVP=wet?jittered(p,64,jx,jy):null;
    if(wet)this.solids(this.mirror,parts,p,id,reflectVP,jittered(p,80,jx,jy,true),true);
    this.solids(this.gbuffer,parts,p,id,vp,inv,false);
    if(wet){
      this.bind(3,this.mirror.set[0]);
      const u=this.globals('sea',p,id);
      gl.uniform1f(u.rangeRatio,expose?this.sweep:0);
      if(expose){
        gl.uniformMatrix4fv(u.openVP,false,clip.earlier,0,16);
        gl.uniformMatrix4fv(u.closeVP,false,clip.later,0,16);
      }
      gl.uniformMatrix4fv(u.VP,false,vp);gl.uniformMatrix4fv(u.reflectionVP,false,reflectVP);
      gl.uniform3fv(u.eye,p,96,3);gl.uniform1f(u.seaLevel,p[179]);gl.uniform1f(u.hasReflection,1);
      for(const part of parts)if(part.flags&4)this.draw(part);
    }
    gl.disable(gl.DEPTH_TEST);
    this.resolve();
    const b=this.use('bloom');
    const pure=dryInk&&id!==24||id===3||id===4;
    for(let i=0;i<(pure?0:5);i++){
      this.fbo(this.light[i%2]);
      this.bind(4,(i===0?this.back:this.light[1-i%2]).set[0]);
      const step=Screen.blur[i];gl.uniform2f(b.stepUV,step[0]/w,step[1]/h);
      gl.uniform1i(b.passNo,i);gl.uniform1f(b.strength,p[159]);this.plane();
    }
    if(!pure&&id!==24){
      this.fbo(this.rays);this.bind(5,this.back.set[1]);
      const r=this.globals('air',p,id);
      gl.uniform3fv(r.eye,p,96,3);gl.uniformMatrix4fv(r.iVP,false,inv);gl.uniform3fv(r.beaconPoint,p,116,3);
      this.plane();
    }
    this.fbo(expose?this.developed:dst);
    this.bind(4,this.back.set[0]);this.bind(5,this.back.set[1]);this.bind(6,this.light[0].set[0]);this.bind(8,this.rays.set[0]);
    this.bind(7,this.textures['label'+(p[178]|0)]);this.bind(10,this.textures['panel'+id]);
    const c=this.use('composite');this.setup(c,p,id);
    for(const [key,i] of Screen.post)if(c[key])gl.uniform1f(c[key],p[i]);
    gl.uniform3fv(c.outline,p,164,3);gl.uniform3fv(c.grade,p,168,3);
    gl.uniform1f(c.overlay,this.noCaption?0:p[177]);
    gl.uniform3fv(c.emberScreen,filmPoint(vp,p,120,this.point));
    gl.uniform3fv(c.lampScreen,filmPoint(vp,p,112,this.point));
    for(let n=0;n<3;n++)this.temp[n]=p[96+n]+p[104+n]*120;
    gl.uniform3fv(c.sunScreen,filmPoint(vp,this.temp,0,this.point));
    if(p[183]>.5)gl.uniform3fv(c.beacon,filmPoint(vp,p,116,this.point));else gl.uniform3f(c.beacon,0,0,-1);
    this.plane();
    if(expose){
      this.fbo(dst);
      this.bind(4,this.developed.set[0]);this.bind(14,this.back.set[2]);
      const ef=this.use('exposure');
      gl.uniform1i(ef.era,id);gl.uniform1f(ef.age,p[107]);gl.uniform1f(ef.interval,this.sweep/120);
      this.plane();
    }
    if(this.clip){this.clip=null;gl.disable(gl.SCISSOR_TEST);}
    return filmPoint(vp,p,180,this.point);
  }
  one(index,jitter,destination) {
    const gl=this.gl,i=index*4;
    const a=this.map[i],b=this.map[i+1];
    if(b<0){this.scene(a,index,jitter,destination);return;}
    const ratio=this.map[i+2]+jitter.t*this.map[i+3],split=b===6||b===19?0:1;
    if(!this.holdLeft)this.scene(a,index,jitter,this.panels[0],-split,ratio);
    const q=this.holdRight||this.scene(b,index,jitter,this.panels[1],split,ratio);
    this.fbo(destination);this.bind(0,this.panels[0].set[0]);this.bind(1,this.panels[1].set[0]);
    const u=this.use('gate');
    gl.uniform1i(u.prevEra,a);gl.uniform1i(u.nextEra,b);
    gl.uniform1f(u.widthTime,this.sweep*.5*this.map[i+3]);
    gl.uniform1f(u.q,this.map[i+2]+jitter.t*this.map[i+3]);gl.uniform2f(u.anchor,q[0],q[1]);
    this.plane();
  }
  drawFrame(frame,taps=1,integrate=false) {
    const gl=this.gl,index=Math.max(0,Math.min(this.map.length/4-1,frame));
    this.holdLeft=false;this.holdRight=null;
    if(integrate&&taps===2){
      // During a crossing, give fine lines on the lighter panel a second
      // time sample, while integrating the heavier panel's motion just once.
      const i=index*4,a=this.map[i],b=this.map[i+1];
      this.sweep=1.06666666667;
      if(b===10||b===15){
        this.scene(a,index,this.shutters[1][0],this.panels[0],-1,this.map[i+2]);
        this.holdLeft=true;
      }else if(b===3){
        this.holdRight=this.scene(b,index,this.shutters[1][0],this.panels[1],1,this.map[i+2]).slice();
      }
    }
    this.sweep=integrate?1.06666666667/taps:0;
    const shots=this.shutters[taps];
    if(taps===1) {this.one(index,shots[0],null);return;}
    this.fbo(this.sum);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
    for(const j of shots){
      this.one(index,j.t<0&&this.cut.has(index)?{...j,t:0}:j,this.result);
      this.fbo(this.sum);this.bind(4,this.result.set[0]);this.use('sum');
      gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
      this.plane();gl.disable(gl.BLEND);
    }
    this.fbo(null);this.bind(4,this.sum.set[0]);
    const c=this.use('copy');gl.uniform1f(c.gain,1/taps);this.plane();
  }
  ideal(frame) {
    const a=this.map[frame*4],b=this.map[frame*4+1];
    if(b>=0) {
      if([10,11,3,15,16,18,19,20,21,22,24].includes(b))return 2;
      return 1;
    }
    if(a===19&&frame>=10644&&frame<=10695)return 4;
    return Screen.budget[a]||2;
  }
  cover(slide=0) {
    const gl=this.gl;
    const saved=[this.omit,this.isolate,this.spin];
    this.sweep=0;this.omit=false;this.isolate=false;this.spin=[0,0,1];
    const targets=[this.panels[0],this.panels[1],this.result];
    if(!this.front) {
      this.front=COVER.map(([e,code])=>{
        let s=atob(code),a=Uint8Array.from(s,c=>c.charCodeAt(0));
        return [e,new Float32Array(a.buffer)];
      });
    }
    this.front.forEach(([e,model],i)=>this.scene(e,0,this.shutters[1][0],targets[i],0,0,model));
    this.fbo(null);
    targets.forEach((t,i)=>this.bind(i,t.set[0]));
    this.bind(7,this.textures.label2);
    const u=this.use('cover');gl.uniform1f(u.slide,slide);this.plane();
    [this.omit,this.isolate,this.spin]=saved;
  }
}
Screen.triplets=Object.entries({sun:104,lantern:112,ember:120,skyTop:124,horizon:128,haze:132,shadowColor:136,rayColor:140,cloudBase:144,cloudLight:148,air:152,deepWater:156,shoalWater:160});
Screen.scalars=Object.entries({lightPower:119,brilliance:123,roughness:127,cloudiness:131,heat:135,sunRadius:139,fog:143,stars:147,lightning:151});
Screen.post=Object.entries({brilliance:123,lightning:151,exposure:163,fade:115,hatch:167,halfTone:171,grainAmt:176,focus:172,lens:173,lampPower:119,flare:175,ink:174});
Screen.blur=[[1,1],[5.6,0],[0,5.6],[13,0],[0,13]];
Screen.budget=[3,2,2,1,3,2,2,2,2,2,4,4,2,2,2,4,3,3,3,3,3,2,2,2,4,2];
function pureInk(id){return id===3||id===4||id===10||id===11||id===15||id===18||id===20||id===24;}
function useMotion(id,age){
  // The paint on the stone, rubbing ink and silent-film grain are fixed to
  // the sheet. Do not drag those textures along with the moving geometry.
  if(id===21)return Math.abs(age-3.6)<.645;
  return id===1||id===3||id===4||id===7||id===8||id===11||id===12||id===13||
         id===14||id===17||id===22||id===23||id===25;
}
