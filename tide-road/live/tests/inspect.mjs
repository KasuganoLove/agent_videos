import {openChrome} from '../browser.mjs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {writeFile} from 'node:fs/promises'
const cli=process.argv.slice(2)
const label=cli.find(x=>!x.startsWith('-'))||'study'
const d='codex_tmp/live63/'
const url=resolve(cli.includes('--final')?'tide-road/实时版/归潮公路·画中游-实时.html':d+'preview.html')
const args=['--mute-audio','--autoplay-policy=no-user-gesture-required','--disable-sync']
const b=await openChrome({label:'film-gl',player:true,args})
const errors=[],http=[],trace=[]
try{
 const p=await b.newPage()
 const start=performance.now()
 let seen=0
 const log=m=>{if(seen++<10)console.log(m.slice(0,280));trace.push(m.slice(0,280))}
 p.on('pageerror',e=>{errors.push(e.message.slice(0,150));log('ERROR '+e.message)})
 p.on('error',e=>{errors.push(e.message.slice(0,150));log('CRASH '+e.message)})
 p.on('console',m=>{if(m.text().startsWith('STEP '))console.log(m.text().slice(5));else if(['error','warning'].includes(m.type()))log(m.type()+' '+m.text())})
 p.on('request',r=>{if(/^https?:/.test(r.url()))http.push(r.url())})
 await p.goto(pathToFileURL(url).href,{waitUntil:'domcontentloaded',timeout:134000})
 await p.waitForFunction(()=>live.ready||live.fail,{timeout:136000})
 const status=await p.evaluate(()=>({ready:live.ready,fail:live.fail,driver:live.gpu?.driver,triangles:live.gpu?.triangles,bytes:live.bytes,msaa:live.gpu?.msaa,mem:performance.memory?.usedJSHeapSize}))
 console.log('Init s',((performance.now()-start)/1000).toFixed(1),status)
 if(!status.ready||status.fail)throw Error('Not ready '+status.fail)
 const proof=async(t,taps=1)=>{
   const out=await p.evaluate(([t,k])=>{
      const g=live.gpu;g.drawFrame(Math.round(t*60),k)
      if(g.gl.getError()!==g.gl.NO_ERROR)throw Error('render error')
      const cv=document.createElement('canvas')
      cv.width=1248;cv.height=520
      const c=cv.getContext('2d')
      c.imageSmoothingQuality='high'
      c.drawImage(g.canvas,0,0,cv.width,cv.height)
      return cv.toDataURL('image/jpeg',.96)
   },[t,taps])
   await writeFile(d+label+'-'+t+'.jpg',Buffer.from(out.split(',')[1],'base64'))
 }
 if(cli.includes('--shots')){
    for(let t of [30.12,45.6,49.3,52.8,57.9,64.5,85.8,95.56,117.3,149.8,172.8,175.4,186.2,203.1,210.4,220.8,236.8,264.7,271.7,278.1])await proof(t,cli.includes('--2')?2:1)
 }
 if(cli.includes('--times')){
   const rates=await p.evaluate(async settings=>{
     const engine=live.gpu,g=engine.gl
     let acc=[]
     const times=[10.93,16.56,30.13,38.4,42.1,49.33,52.8,57.9,64.64,76.6,85.87,95.3,99.86,109.73,117.30,136.4,149.8,162.13,169.44,172.8,175.45,185.91,194.15,203.14,210.5,221.26,236.3,260.4,266.27,271.7,277.9]
     const block=new Uint8Array(4),end=()=>g.readPixels(5,5,1,1,g.RGBA,g.UNSIGNED_BYTE,block);
     let t0=performance.now()
     for(let i=0;i<times.length;i++){
       const t=times[i],f=Math.round(t*60);
       engine.drawFrame(f,settings.k,settings.motion);end();
       const start=performance.now();
       for(let n=0;n<20;n++)engine.drawFrame(f+n,settings.k,settings.motion);
       end()
       const ms=(performance.now()-start)/20
       const elapsed=(performance.now()-t0)/1000
       let count=(i+1)*20
       acc.push([t,+ms.toFixed(2)])
       console.log('STEP '+count+'/'+(20*times.length)+' frames | '+elapsed.toFixed(3)+' s | '+(count/elapsed).toFixed(3)+' fps')
       if(g.getError()!==g.NO_ERROR||g.isContextLost())throw Error('gl error @ '+t)
       await new Promise(r=>setTimeout(r,1))
     }
     return acc
   },{k:Number(cli.find(x=>x.startsWith('--k='))?.slice(4)||1),motion:cli.includes('--motion')})
   console.log('Scene timings in ms',JSON.stringify(rates))
   await writeFile(d+label+'-rates.json',JSON.stringify(rates))
 }
 console.log('Done',label,'errors',errors,'external',http)
}finally{
 await writeFile(d+label+'-trace.json',JSON.stringify({errors,http,trace}))
 await b.close()
}
