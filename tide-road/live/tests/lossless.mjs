import {readFile} from 'node:fs/promises'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const d='codex_tmp/live63/'
const src=await readFile('tide-road/live/gpu.js','utf8')
const {PoseBank,unfilter,decodePlanes}=Function(src+'\nreturn {PoseBank,unfilter,decodePlanes}')()
const manifest=JSON.parse(await readFile(d+'web/manifest.json','utf8'))
let total=0,blocks=0,n=0,t0=performance.now()
for(const [name,size] of manifest){
 const r=gunzipSync(await readFile(d+'web/'+name+'.gz'))
 const bytes=Uint8Array.from(r)
 assert.equal(bytes.length,size)
 const raw=await readFile(d+'data/'+name.replace('.anim','-3.anim'))
 if(name.endsWith('.anim')){
    const q=new PoseBank(bytes)
    const base=32+(q.knots+q.width+q.channel.length)*4
    assert.ok(raw.subarray(4,base).equals(r.subarray(4,base)))
    assert.ok(Buffer.from(q.rows.buffer).equals(raw.subarray(base)),name+' time tracks')
 }else if(name.endsWith('.geo')){
    const [ver,e,count]=new Uint32Array(bytes.buffer,0,3)
    let p=16
    for(let j=0;j<count;j++){
       const [flags,nv,ni]=new Uint32Array(bytes.buffer,p,3);p+=16
       const pos=decodePlanes(bytes,p,nv,14,false)
       assert.ok(Buffer.from(pos.buffer).equals(raw.subarray(p,p+nv*56)),name+' vertices')
       p+=nv*56
       const idx=decodePlanes(bytes,p,ni,1,true,true)
       assert.ok(Buffer.from(idx.buffer).equals(raw.subarray(p,p+ni*4)),name+' indices')
       p+=ni*4;blocks++
    }
    assert.equal(p,raw.length)
 }else if(name==='press0.tex'||name==='press1.tex'){
    const [w,h,c,mip,x,y,cw,ch]=new Uint32Array(bytes.buffer,0,8)
    assert.ok(Buffer.from(unfilter(bytes.subarray(32),cw,ch)).equals(raw.subarray(32)))
 }else assert.ok(r.equals(raw))
 total+=raw.length
 const ts=(performance.now()-t0)/1e3
 n++
 if(!(n%5)||n===manifest.length)console.log(n+'/'+manifest.length+' frames | '+ts.toFixed(3)+' s | '+(n/ts).toFixed(2)+' fps')
}
console.log('Exact decoded files:',n,'mesh batches:',blocks,'raw bytes:',total)
