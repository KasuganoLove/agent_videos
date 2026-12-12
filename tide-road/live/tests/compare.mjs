import {openChrome} from '../browser.mjs'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {writeFile,readFile,mkdir} from 'node:fs/promises'
const d='codex_tmp/live63/',raw=JSON.parse(await readFile(d+'reference/index.json','utf8'))
const cli=process.argv.slice(2),tag=cli[0]
const frames=cli.includes('--all')?raw:[0,1,4,7,9,10,13,14,15,19,22,27,30,33,34,37,40,42,45,48].map(j=>raw[j]);
const counts=cli[1].split(',').map(Number)
const b=await openChrome({label:'tide-comparison',player:true,args:['--mute-audio','--disable-sync']})
try{
 const p=await b.newPage()
 p.on('pageerror',e=>console.log('ERROR '+e.message.slice(0,200)))
 await p.goto(pathToFileURL(resolve(cli.includes('--trial')?d+'alternate.html':cli.includes('--final')?'tide-road/实时版/归潮公路·画中游-实时.html':d+'preview.html')).href,{waitUntil:'domcontentloaded',timeout:120000})
 await p.waitForFunction(()=>live.ready||live.fail,{timeout:110000})
 const reason=await p.evaluate(()=>live.fail);if(reason)throw Error(reason)
 let t0=performance.now(),n=0
 await mkdir(d+tag,{recursive:true})
 for(const f of frames){
    for(let k of counts){
      const base64=await p.evaluate(([f,k,mode])=>{
        const engine=live.gpu,g=engine.gl
        engine.drawFrame(f,k===0?engine.ideal(f):k,k===0||mode)
        const pixels=new Uint8Array(3840*1600*4)
        g.readPixels(0,0,3840,1600,g.RGBA,g.UNSIGNED_BYTE,pixels)
        if(g.getError()!==g.NO_ERROR)throw Error('GPU returned an error')
        // Sample every row and every column evenly. All samples in this set
        // are genuine full-resolution pixels from the original framebuffer.
        const values=new Uint8Array(3840*1600/16*3)
        let i=0
        for(let y=0;y<1600;y+=4){
          const row=y+((y/4*7+f)%4)
          for(let x=0;x<3840;x+=4){
            const o=((1599-row)*3840+x+(((y/4)*673+(x/4)*313+f)%4))*4
            values[i++]=pixels[o];values[i++]=pixels[o+1];values[i++]=pixels[o+2]
          }
        }
        let s=''
        for(let i=0;i<values.length;i+=32768)s+=String.fromCharCode.apply(null,values.subarray(i,i+32768))
        return btoa(s)
      },[f,k,cli.includes('--motion')])
      await writeFile(d+tag+'/'+k+'-'+f+'.rgb',Buffer.from(base64,'base64'))
      n++
      let dt=(performance.now()-t0)/1000
      console.log(n+'/'+frames.length*counts.length+' frames | '+dt.toFixed(3)+' s | '+(n/dt).toFixed(2)+' fps')
    }
 }
 console.log('Complete',n)
}finally{await b.close()}
