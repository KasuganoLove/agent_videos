"""Compile the procedural film to scene meshes and transform curves, never movie frames.
All matrices in the transport use GL column order. No GPU is needed during compilation.
"""
from pathlib import Path
import sys,os
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'codex_tmp'/'live63'
DATA=OUT/'data'
RELEASE=Path(__file__).resolve().parents[1]/'实时版'
DATA.mkdir(exist_ok=True,parents=True)
RELEASE.mkdir(exist_ok=True,parents=True)
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[x]='1'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'film'))
import argparse,json,struct,subprocess
from time import perf_counter
from math import radians
import numpy as np
from movie import Movie,PLATES,PARTS,ORDER,FRAMES,chapter,display_time,crossover,BY_ID
from render import TEMP,source
from geometry import vec,UP,I,F,norm,perspective,look,ortho,rgb
import titles

HEAD=192
TRACE=24
WIDTH=3840
HEIGHT=1600
LAYERS=[p.id for p in PARTS if p.id!=9]
TABLE=DATA/'map.bin'

def put(file,*ints):
    file.write(struct.pack('<%dI'%len(ints),*(int(v)&0xffffffff for v in ints)))
def emit(file,data,kind='<f4'):
    array=np.ascontiguousarray(data,dtype=kind)
    file.write(array)
def mapping():
    # Each visible side of a gate has an independent world and the same clock.
    visible={e:[] for e in LAYERS}
    transitions=[]
    for i in range(FRAMES):
        t=i/60.
        gate=crossover(t)
        if gate is None:
            e=chapter(t)
            e=8 if e==9 else e
            visible[e].append(i)
            transitions.append((e,-1,0.,0.))
        else:
            first,second,q=gate
            visible[first].append(i)
            visible[second].append(i)
            rate=1./(.72 if second==6 else .93 if second==19 else 1.22)
            transitions.append((first,second,q,rate/60.))
    for e,frames in visible.items():assert len(frames)==frames[-1]-frames[0]+1
    return visible,np.asarray(transitions,dtype='<f4')

class Collector:
    def __init__(self):self.groups={}
    def add(self,key,mesh,shadow=True,reflect=True,kind='light'):
        vertices,indices=mesh.pack()
        # Strip unseen source triangles/vertices, retain original primitive order.
        if key=='hero':
            seen=np.zeros(len(vertices),bool)
            seen[indices.reshape(-1)]=True
            remap=np.cumsum(seen,dtype=np.uint32)-1
            indices=remap[indices];vertices=vertices[seen]
        self.groups[key]=(vertices,indices,shadow,reflect,kind)

def make_model(e):
    # Reuse the actual production constructors with a CPU vertex collector.
    film=Movie.__new__(Movie)
    film.w=WIDTH;film.h=HEIGHT;film.quiet=True;film.lettering=True
    film.era=-1;film.silkData=None;film.cache={};film.scenePage=None
    film.gpu=Collector()
    titles.page=lambda w,h,key:key
    film.load(e)
    return film
def geometric_data(film,e,base,write=True):
    groups=film.gpu.groups
    slots=np.unique(np.concatenate([v[:,10].astype(np.int32) for v,i,*_ in groups.values()]))
    remap=np.zeros(int(slots.max())+1,np.int32)
    remap[slots]=np.arange(len(slots))
    meta={}
    if write:
        with base.with_suffix('.geo').open('wb') as f:
            put(f,4,e,len(groups),len(slots))
            for name,(v,i,shadow,reflect,kind) in groups.items():
                flags=int(shadow)+2*int(reflect)+4*int(kind=='sea')+8*int(name=='distant')+16*int(name=='hero')+32*int(name=='effects')
                v[:,10]=remap[v[:,10].astype(np.int32)]
                put(f,flags,len(v),i.size,0)
                emit(f,v);emit(f,i,'<u4')
                meta[name]=(len(v),len(i),flags)
        base.with_suffix('.json').write_text(json.dumps(meta),encoding='utf8')
    film.gpu.groups.clear()
    return slots

def frame_state(m,t,e,ids,still=None):
    s=m.state_at(t,e) if still is None else still
    cam=s.camera
    sky=s.sky;sun=norm(sky.sun)
    pr=perspective(radians(cam.fov),2.4)
    pr[0,2]+=cam.shift[0];pr[1,2]+=cam.shift[1]
    eye=vec(*cam.eye);tar=vec(*cam.look)
    vp=pr@look(eye,tar,cam.roll)
    data=np.zeros(HEAD,dtype=F)
    def store(i,v):data[i:i+16]=v.T.reshape(-1)
    def vector(i,xyz,w):data[i:i+3]=rgb(xyz);data[i+3]=w
    store(0,vp);store(16,np.linalg.inv(vp))
    center=s.hero+vec(0.,.83,0.)
    for idx,(span,size) in enumerate([(128.,4096),(10.5,3072)]):
        view=look(center+sun*200,center)
        view[:2,3]=np.round(view[:2,3]*(size/span))/(size/span)
        store(32+idx*16,ortho(span,.1,420.)@view)
    refl=eye.copy()
    if s.sea is not None:
        mirror=I.copy();mirror[1,1]=-1.;mirror[1,3]=2*s.sea
        rv=vp@mirror
        store(64,rv);store(80,np.linalg.inv(rv))
        refl[1]=2*s.sea-eye[1]
    vector(96,eye,s.t);vector(100,refl,s.motion)
    vector(104,sun,s.age);vector(108,s.hero,s.timestamp)
    vector(112,s.lamp,s.fade);vector(116,s.beacon if s.beacon is not None else (0.,-300.,0.),sky.power)
    vector(120,s.ember,s.brilliance)
    for j,(color,k) in enumerate([('skyTop','roughness'),('horizon','cloudiness'),('haze','heat'),('shadowColor','sunRadius'),
                                   ('rayColor','fog'),('cloudBase','stars'),('cloudLight','lightning'),('air','wind'),
                                   ('deepWater','glow'),('shoalWater','exposure'),('outline','hatch'),('grade','halfTone')]):
        vector(124+j*4,getattr(sky,color),getattr(sky,k))
    data[172:176]=[cam.focus or np.linalg.norm(tar-eye),cam.lens,sky.ink,sky.flare]
    data[176:180]=[sky.grain,0. if s.caption is None else s.opacity,-1 if s.caption is None else s.caption,-1024. if s.sea is None else s.sea]
    anchor=s.lamp if e==6 else m.route.sample(m.route.distance(t)) if e!=25 else s.hero
    vector(180,anchor,float(s.beacon is not None))
    vector(184,tar,cam.fov);data[188]=cam.roll
    def mats():return np.asarray(m.rig.transforms,dtype=F)[ids].transpose(0,2,1).reshape(-1)
    blocks=[data,mats()]
    if e==19:
        current=m.route.sample(m.route.distance(t))
        for lag in [.028,.072,.142]:
            stamp=t-lag;prev=m.state_at(stamp,19);c=prev.camera
            offset=.291*(current-m.route.sample(m.route.distance(stamp)))
            trace=np.zeros(TRACE,dtype=F)
            mat=perspective(radians(c.fov),2.4)@look(c.eye+offset,c.look+offset,c.roll)
            trace[:16]=mat.T.reshape(-1)
            trace[16:19]=prev.hero;trace[19:22]=[prev.t,prev.motion,prev.age]
            blocks.extend([trace,mats()])
    return np.concatenate(blocks)

def grid(samples):
    # Preserve both sides of discontinuities in the stop-motion plates.
    if samples==1:return [0.]
    if samples==3:return [-.25,0.,.25]
    if samples==4:return [-.25,-1/60.,1/60.,.25]
    if samples==5:return [-.25,-1/60.,0.,1/60.,.25]
    assert samples==16
    return list(((np.arange(16)+.5)/16.-.5)*192./360.)

def generate(job,report=None):
    e,first,count,taps,geom=job
    start=perf_counter()
    base=DATA/f'e{e:02d}'
    m=make_model(e)
    ids=geometric_data(m,e,base,geom)
    points=grid(taps)
    # Native sub-exposures are expressed in seconds. The released WebGL
    # curves were evaluated in fractional frame units before dividing by 60.
    # Reordering these operations changes a few float32 bone transforms.
    offsets=((np.arange(16)+.5)/16.-.5)*192./(360.*60) if taps==16 else points
    stride=HEAD+16*len(ids)+(3*(TRACE+16*len(ids)) if e==19 else 0)
    movie=DATA/f'e{e:02d}-{taps}.active'
    tracks=np.memmap(movie,dtype=F,shape=(count,taps,stride),mode='w+')
    limits={0,*(round((199.2+j*.30)*60) for j in range(5)),round(172.8*60)}
    changed=np.zeros(stride,bool)
    for n in range(count):
        fr=first+n
        for j,u in enumerate(offsets):
            dt=max(0.,u) if fr in limits else u
            time=fr/60.+dt if taps==16 else (fr+dt)/60.
            tracks[n,j]=frame_state(m,time,e,ids)
        changed|=np.any(tracks[n]!=tracks[0,0],axis=0)
        if report is not None and (n%48==47 or n==count-1):
            report.put((e,n+1))
    channels=np.flatnonzero(changed)
    target=movie.with_suffix('.anim')
    with target.open('wb') as f:
        put(f,4,e,first,count,taps,stride,len(channels),len(ids))
        emit(f,points);emit(f,tracks[0,0]);emit(f,channels,'<u4')
        for row in range(0,count,128):
            z=tracks[row:row+128].reshape(-1,stride)[:,channels]
            assert np.isfinite(z).all()
            emit(f,z)
    del tracks
    movie.unlink()
    return (e,first,count,len(ids),stride,len(channels),taps,round(target.stat().st_size/2**20,3),round(perf_counter()-start,2))
def bake(args):
    import concurrent.futures as pool
    import multiprocessing as mp
    import queue
    start=perf_counter()
    visible,transitions=mapping()
    transitions.tofile(TABLE)
    jobs=[]
    for e in LAYERS:
        if args.eras and e not in args.eras:continue
        ts=visible[e]
        jobs.append((e,ts[0],len(ts),args.samples,not args.only_motion))
    counts={e:0 for e,*_ in jobs}
    total=sum(j[2] for j in jobs)
    tally=[]
    print('Baking',len(jobs),'worlds at',args.samples,'knots per frame',flush=True)
    if args.workers==1:
        for job in jobs:
            val=generate(job);print('Compiled',val,flush=True)
            tally.append(val)
    else:
        with mp.Manager() as manager,pool.ProcessPoolExecutor(max_workers=args.workers) as group:
            q=manager.Queue()
            todo={group.submit(generate,x,q):x for x in jobs}
            while todo:
                try:
                    while True:
                        e,n=q.get(timeout=.2)
                        counts[e]=n
                        elapsed=perf_counter()-start;done=sum(counts.values())
                        print(f'{done}/{total} frames | {elapsed:.3f} s | {done/elapsed:.3f} fps',flush=True)
                        if n==len(visible[e]):break
                except queue.Empty:pass
                for completed in [p for p in todo if p.done()]:
                    value=completed.result();tally.append(value)
                    print('Compiled',value,flush=True)
                    del todo[completed]
    (DATA/('build-'+str(args.samples)+'.json')).write_text(json.dumps(sorted(tally),indent=1),encoding='ascii')
    print('Generated',len(tally),'worlds in',round(perf_counter()-start,2),'s',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--samples',type=int,choices=[1,3,4,5,16],default=3)
    p.add_argument('--only-motion',action='store_true')
    p.add_argument('--eras',type=int,nargs='*')
    bake(p.parse_args())
