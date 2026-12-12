import {openChrome} from '../browser.mjs'
import {resolve} from 'node:path'
import {writeFile} from 'node:fs/promises'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const cli=process.argv.slice(2),name=cli[0]||'timed',d='codex_tmp/live63/'
const f=pathToFileURL(resolve(cli.includes('--isolated')?d+'isolated/only.html':cli.includes('--trial')?d+'alternate.html':'tide-road/实时版/归潮公路·画中游-实时.html')).href
const b=await openChrome({label:'atlas-realtime',player:false,args:['--mute-audio','--disable-sync']})
try{
 const p=await b.newPage(),errors=[],net=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('request',r=>{if(r.url()!==f&&!/^(data|blob):/i.test(r.url()))net.push(r.url().slice(-87))})
 if(cli.includes('--isolated'))await p.setOfflineMode(true)
 p.on('console',m=>{if(m.text().startsWith('RENDER '))console.log(m.text().slice(7))})
 if(!cli.includes('--window'))await p.setViewport({width:3840,height:1600,deviceScaleFactor:1})
 let start=performance.now()
 await p.goto(f,{waitUntil:'load',timeout:110000})
 await p.waitForFunction(()=>live.fail||live.ready,{timeout:90000})
 console.log('ready',+((performance.now()-start)/1000).toFixed(2),'s')
 if(!cli.includes('--window')){
   await p.click('#grow')
   await p.waitForFunction(()=>!!document.fullscreenElement)
 }
 const info=await p.evaluate(test=>{
    if(live.fail)throw Error(live.fail)
    const g=live.gpu,log=[],entered=[],dropped=[],epochs=[]
    let mark=-1,start=0,fLast=-1,chapterPrev=-1,lost=0
    const draw=g.drawFrame.bind(g),gl=g.gl
    let lastMs=0,stamps=[]
    const max=test.short?3960:16848
    if(test.simple)selectQuality('simple')
    g.drawFrame=(f,k,sweep)=>{
      const now=performance.now()
      if(projector.playing){
        if(!start)start=now
        const t=(now-start)/1000
        if(f-fLast>1){lost+=f-fLast-1;dropped.push([fLast,f,f-fLast-1,+t.toFixed(3)])}
        const c=chapter(f)
        if(chapterPrev!==c){entered.push([PARTS[c].name,f]);chapterPrev=c}
        const synced=(audioDesk.audible(now)-audioDesk.origin)*60
        const pending=stamps.length?gl.clientWaitSync(stamps[0],0,0)===gl.TIMEOUT_EXPIRED:false
        if(stamps.length>3)gl.deleteSync(stamps.shift())
        log.push([f,k,+t.toFixed(5),+(now-lastMs).toFixed(3),+(f-synced).toFixed(2),Number(pending)])
        lastMs=now
        if(f>=mark+150||f===0||f+2>=max){
          // Timeline position advances even when a frame was skipped.
          const submitted=log.length
          const fps=t>0?(submitted-1)/t:0
          console.log('RENDER '+(f+1)+'/'+max+' frames | '+t.toFixed(3)+' s | '+fps.toFixed(2)+' fps | submitted '+submitted+' | skipped '+lost)
          mark=f
        }
        fLast=f
      }
      draw(f,k,sweep)
      if(projector.playing)stamps.push(gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0))
    }
    function tick(){
      if(start&&(projector.cover||test.short&&fLast+1>=max||!projector.playing)){
        let duration=(performance.now()-start)/1000
        const state={log,duration,dropped,lost,entered,error:live.fail,gl:gl.getError(),fps:log.length/duration,
          last:fLast,replayed:projector.cover,stat:projector.timing,external:document.querySelectorAll('video').length}
        window.results=state
        if(projector.playing)pause(false)
      }else requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
    return [stage.width,stage.height,stage.clientWidth,stage.clientHeight,g.driver]
 },{simple:cli.includes('--simple'),short:cli.includes('--short')})
 await p.click('#start')
 for(let i=0;i<5;i++){
   if(await p.waitForFunction(()=>!!window.results,{polling:180,timeout:72000}).then(()=>true).catch(e=>{if(e.name!=='TimeoutError')throw e;return false}))break
 }
 const result=await p.evaluate(()=>window.results)
 if(!result)throw Error('Playback timeout')
 await writeFile(d+name+'.json',JSON.stringify({result,errors,net,info}))
 const {log,lost,dropped,entered,duration,fps,stat}=result
 console.log(info,'log',log.length,'s',duration,'fps',fps.toFixed(3),'skipped',lost,'episodes',dropped.slice(0,12),
 'maxgap',Math.max(...dropped.map(x=>x[2]),0),'chapters',entered.length,'end',result.last,'errors',errors,'external',net,'gl',result.gl)
 assert.ok(!errors.length&&!net.length&&!result.gl&&!result.error&&!result.external)
 if(!cli.includes('--short'))assert.ok(result.replayed&&entered.length===26)
}finally{await b.close()}
