import {openChrome} from '../browser.mjs'
import {resolve} from 'node:path'
import {readFile,writeFile} from 'node:fs/promises'
import {pathToFileURL} from 'node:url'
const dir='codex_tmp/live63/',args=process.argv.slice(2),name=args[0]||'budget'
const url=resolve(args.includes('--final')?'tide-road/实时版/归潮公路·画中游-实时.html':dir+'preview.html')
const browser=await openChrome({label:'tide-timing',player:false,args:['--mute-audio','--disable-sync']})
try{
 const p=await browser.newPage(),errors=[]
 p.on('pageerror',m=>errors.push(m.message))
 p.on('console',m=>{if(m.text().startsWith('T '))console.log(m.text().slice(2))})
 await p.goto(pathToFileURL(url).href,{waitUntil:'load',timeout:90000})
 await p.waitForFunction(()=>live.fail||live.ready,{timeout:120000})
 let r=await p.evaluate(({fast,adapt,exact,index})=>{
    const engine=live.gpu,g=engine.gl,buf=new Uint8Array(4)
    if(live.fail)throw Error(live.fail)
    const sync=()=>g.readPixels(5,5,1,1,g.RGBA,g.UNSIGNED_BYTE,buf)
    const count=fast?3:12;
    const total=16848*count/12;
    const rows=[]
    window.finished=false
    function draw(f){
       const n=exact?16:adapt?engine.ideal(f):engine.map[f*4+1]>=0?1:engine.map[f*4]===19?4:2
       engine.drawFrame(f,n,!exact)
       return n
    }
    for(let f of [630,2310,10501,12100,67])draw(f)
    sync()
    let start=performance.now(),last=start,i=0
    function group(){
      try{
       for(let u=0;u<12;u++){
         let a=performance.now(),n=0
         for(let j=0;j<count;j++)n+=draw(i+j)
         sync()
         const end=performance.now()
         rows.push([i,n/count,+((end-a)/count).toFixed(4)])
         i+=12
         if(i===16848||i===12||i===72||i%120===0){
           const done=count*i/12,d=(end-start)/1000
           console.log('T '+done+'/'+total+' frames | '+d.toFixed(3)+' s | '+(done/d).toFixed(3)+' fps')
         }
         if(g.getError()!==g.NO_ERROR||g.isContextLost())throw Error('GL error at '+i)
         if(i>=16848)break
       }
       if(i===16848){
          window.done={rows,time:(performance.now()-start)/1000,total}
          window.finished=true
       }else setTimeout(group,0)
      }catch(e){window.done={error:String(e)};window.finished=true}
    }
    setTimeout(group,25)
    return engine.driver
 },{fast:args.includes('--quick'),adapt:args.includes('--adapt'),exact:args.includes('--exact')})
 for(let i=0;i<40;i++){
   if(await p.waitForFunction(()=>window.finished,{timeout:65000,polling:300}).then(()=>true).catch(e=>{if(e.name!=='TimeoutError')throw e;return false}))break
 }
 const data=await p.evaluate(()=>window.done)
 if(!data||data.error)throw Error(data?.error||'timeout')
 await writeFile(dir+name+'.json',JSON.stringify(data))
 const arr=data.rows.map(x=>x[2]).sort((a,b)=>a-b)
 console.log(r,'submitted',data.total,'Hz',(data.total/data.time).toFixed(2),'ms median',arr[arr.length>>1],'p95',arr[Math.floor(arr.length*.95)],'worst',arr.at(-1),'errors',errors)
}finally{await browser.close()}
