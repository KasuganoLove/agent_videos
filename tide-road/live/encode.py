"""Lossless conditioning for the single-file web projector.
No geometry quantisation. DecompressionStream reverses the gzip stage in Chrome.
"""
from bake import *
from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip,shutil
from io import BytesIO
WEB=OUT/'web';WEB.mkdir(exist_ok=True,parents=True)
def head(seq):
    return struct.unpack('<%dI'%(len(seq)//4),seq)
def plane(buf,n,s):
    x=np.frombuffer(buf,dtype=np.uint8).reshape(n,s,4)
    return x.transpose(1,2,0).copy().tobytes()
def channels3(vals,header):
    # Bone matrices have many duplicate channels, including mirror pairs.
    # Remove only channels that match bit for bit over the whole clip.
    rows,taps,ch=vals.shape
    matrix=vals.reshape(-1,ch).T.copy()
    unique=[];index={};refs=[]
    for track in matrix:
        sign=track[0]&np.uint32(0x80000000)
        stream=track^sign
        value=stream.tobytes()
        code=index.get(value)
        if code is None:
            code=len(unique);index[value]=code;unique.append(stream)
        refs.append(int(sign)|code)
    del matrix,index
    x=np.stack(unique)
    # Shutter intervals alternate between a quarter and a half frame.
    # Predict the next unsigned bit pattern modulo 2^32. No float rounding.
    d=x.copy();d[:,1:]-=x[:,:-1]
    r=d.copy()
    r[:,2::3]-=d[:,1::3]
    r[:,3::3]-=2*d[:,2:-1:3]
    r[:,4::3]-=d[:,2:-1:3]
    r[:,3:]-=r[:,:-3].copy()
    zig=(r<<1)^(np.uint32(0)-(r>>31))
    bits=zig.view('u1').reshape(len(unique),-1,4).transpose(0,2,1).copy()
    return struct.pack('<I',5)+header[4:]+struct.pack('<I',len(unique))+np.asarray(refs,'<u4').tobytes()+bits.tobytes()

def arrange(path,center=False):
    data=path.read_bytes()
    if path.suffix=='.geo':
        out=BytesIO()
        out.write(data[:16])
        info=head(data[:16])
        p=16
        for j in range(info[2]):
            flags,nv,ni,_=head(data[p:p+16])
            out.write(data[p:p+16]);p+=16
            end=p+nv*56
            out.write(plane(memoryview(data)[p:end],nv,14))
            d=np.frombuffer(data,'<u4',count=ni,offset=end)
            out.write(plane(np.diff(d,prepend=np.uint32(0)),ni,1))
            p=end+ni*4
        assert p==len(data)
        return out.getvalue()
    if path.suffix=='.anim':
        version,e,first,rows,knots,width,channels,bones=head(data[:32])
        header=32+4*(knots+width+channels)
        vals=np.frombuffer(data,'<u4',offset=header).reshape(rows,knots,channels)
        if not center and knots==3:return channels3(vals,data[:header])
        if center:
            assert knots==3
            vals=vals[:,1:2,:]
            data=struct.pack('<8I',version,e,first,rows,1,width,channels,bones)+struct.pack('<f',0.)+data[44:header]
            knots=1;header-=8
        n=rows*knots
        delta=np.diff(vals.reshape(n,channels),axis=0,prepend=np.zeros((1,channels),'<u4'))
        return data[:header]+plane(delta,n,channels)
    if path.name in ['press0.tex','press1.tex']:
        # A reversible green-difference transform for the two framed prints.
        w,h,c,mip,x,y,cw,ch=head(data[:32])
        im=np.frombuffer(data,'u1',offset=32).reshape(ch,cw,3).copy()
        im[:,:,0]-=im[:,:,1];im[:,:,2]-=im[:,:,1]
        im[:,1:]-=im[:,:-1].copy()
        return struct.pack('<8I',w,h,c,1|2,x,y,cw,ch)+im.transpose(2,0,1).copy().tobytes()
    return data
def pack(item):
    path,name,thin=item
    raw=arrange(path,thin)
    target=WEB/(name+'.gz')
    with target.open('wb') as f:
        f.write(gzip.compress(raw,compresslevel=5,mtime=0))
    return [name,len(raw),target.stat().st_size]
def manifest(quick=False):
    jobs=[]
    for key in ['map.bin','sound.m4a']:
        jobs.append((DATA/key,key,False))
    for p in sorted(DATA.glob('*.tex')):jobs.append((p,p.name,False))
    for e in LAYERS:
        prefix=f'e{e:02d}'
        jobs.append((DATA/(prefix+'.geo'),prefix+'.geo',False))
        jobs.append((DATA/(prefix+'-3.anim'),prefix+'.anim',quick))
    return jobs
def compress(quick):
    start=perf_counter()
    jobs=manifest(quick)
    total=sum(p.stat().st_size for p,_,_ in jobs)//2**20
    result={}
    completed=0
    with ThreadPoolExecutor(3) as executor:
        seq={executor.submit(pack,job):job for job in sorted(jobs,key=lambda j:-j[0].stat().st_size)}
        for future in as_completed(seq):
            name,n,size=future.result();result[name]=(n,size)
            completed+=seq[future][0].stat().st_size
            elapsed=perf_counter()-start;at=completed//2**20
            print(f'{at}/{total} frames | {elapsed:.3f} s | {at/elapsed:.3f} fps',flush=True)
    output=[[name,*result[name]] for p,name,c in jobs]
    (WEB/'manifest.json').write_text(json.dumps(output),encoding='utf8')
    for ending in ['.geo','.anim','.tex','.m4a']:
        entries=[x for x in output if x[0].endswith(ending)]
        print('Resource',ending,len(entries),round(sum(x[1] for x in entries)/1e6,1),'MB ->',round(sum(x[2] for x in entries)/1e6,2),'MB')
    print('Total base64',round(sum(x[2] for x in output)/.75e6,2),'MB')
if __name__=='__main__':compress('--center' in sys.argv)
