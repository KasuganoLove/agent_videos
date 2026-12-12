'use strict';
// The HTML parser hands over one compressed part at a time. Drop the base64
// nodes immediately. Neither fetch() nor a file server is involved.
function readPart(){
  const node=document.currentScript.previousElementSibling;
  const chunk=node.textContent;
  let data;
  if(typeof Uint8Array.fromBase64==='function')data=Uint8Array.fromBase64(chunk);
  else {
    const binary=atob(chunk);data=new Uint8Array(binary.length);
    for(let i=0;i<data.length;i++)data[i]=binary.charCodeAt(i);
  }
  live.pending.push(data);node.remove();
}
function take(key,size,bytes,final){
  const l=live,parts=l.pending;
  l.pending=[];
  if(!l.fail)l.line=l.line.then(async()=>{
    const chunks=new Blob(parts);
    if(chunks.size!==bytes)throw Error(key+' 数据长度不符');
    const stream=chunks.stream().pipeThrough(new DecompressionStream('gzip'));
    const buffer=new Uint8Array(size);
    let pos=0;
    const reader=stream.getReader();
    while(true){
      const r=await reader.read();if(r.done)break;
      buffer.set(r.value,pos);pos+=r.value.length;
    }
    if(pos!==size)throw Error(key+' 解压长度不符');
    l.gpu.accept(key,buffer);
    if(l.gpu.gl.isContextLost())throw Error('WebGL 上下文已重置');
    l.bytes+=size;
    showLoading(l.bytes/l.total,key);
    if(final){
      l.gpu.ready();
      const err=l.gpu.gl.getError();
      if(err)throw Error('初始化失败 · WebGL '+err);
      await loaded();
    }
  }).catch(failed);
  document.currentScript.remove();
}
const live={gpu:null,pending:[],bytes:0,total:TOTAL_BYTES,line:Promise.resolve(),fail:null,ready:false};
try{
  const glass=document.getElementById('screen');
  glass.width=3840;glass.height=1600;
  live.gpu=new Screen(glass,PROGRAMS,GL_SAMPLES);
  glass.addEventListener('webglcontextlost',e=>{e.preventDefault();failed(Error('显卡上下文重置。请释放一些显存后重新打开本页。'))});
}catch(e){failed(e)}
