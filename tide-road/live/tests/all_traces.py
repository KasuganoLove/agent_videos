import sys
from pathlib import Path
sys.path.insert(0,str(Path("tide-road/live").resolve()))
from bake import *
from beam import Memory
from time import perf_counter as clock
def compare(bounds):
    first,last=bounds
    m=make_model(19)
    cache=Memory(DATA/'beam.bin')
    times=((np.arange(16)+.5)/16.-.5)*192/(360.*60)
    errors=[]
    counter=0
    for fr in range(first,last):
        for j,dt in enumerate(times):
            center=max(172.8 if fr>=10368 else .0,fr/60.+dt)
            for da in (.0,.028,.072,.142):
                t=center-da
                ref=m.state_at(t,19)
                a=np.array(m.rig.transforms,dtype='float32')[cache.slots]
                cand=cache.load(m,fr,j,t,center)
                b=m.rig.transforms[cache.slots]
                counter+=a.size
                if not np.array_equal(a,b) or not np.array_equal(ref.hero,cand.hero) or (da==0 and not np.array_equal(ref.lamp,cand.lamp)):
                    errors.append((fr,j,da,float(np.max(abs(a-b)))))
    return last-first,counter,errors
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor,as_completed
    n=0;vals=0;errors=[]
    t0=clock()
    with ProcessPoolExecutor(max_workers=4) as exe:
        for f in as_completed([exe.submit(compare,(first,min(11018,first+35))) for first in range(10313,11018,35)]):
            k,v,err=f.result()
            n+=k;vals+=v;errors.extend(err)
            dt=clock()-t0
            print(f'{n}/705 frames | {dt:.3f} s | {n/dt:.2f} fps',flush=True)
    print('beam values',vals,'errors',len(errors),errors[:6])
    (OUT/'all-traces.json').write_text(json.dumps(dict(values=vals,errors=errors)),encoding='utf8')
