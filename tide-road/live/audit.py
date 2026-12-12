"""Read back native P010 output and compare it with the offline production kernel."""
from engine import *
import json
from time import perf_counter

def verify(folder,bench=None,profile=True):
    folder=Path(folder)
    raw=folder/'reference'
    original=json.loads((raw/'index.json').read_text(encoding='utf8'))
    before=perf_counter()
    if bench is None:
        win,ctx=window(False)
        bench=OpticalBench(ctx)
    ctx=bench.ctx
    print('GPU',ctx.info['GL_RENDERER'],flush=True)
    m=bench.film
    m.artwork()
    results=[]
    for k,frame in enumerate(original):
        start=perf_counter()
        output=bench.frame_bytes(frame,16)
        dt=perf_counter()-start
        reference=(raw/f'raw-{frame}.p010').read_bytes()
        unequal=0;top=0;mean=0.
        if output!=reference:
            d=abs(np.frombuffer(output,'<u2').astype('i4')-np.frombuffer(reference,'<u2'))>>6
            unequal=int(np.count_nonzero(d));top=int(d.max());mean=float(d.mean())
        if ctx.error!='GL_NO_ERROR':raise RuntimeError('Native GL error')
        elapsed=perf_counter()-before
        results.append([frame,round(dt,5),unequal,top,round(mean,8)])
        print(f'{k+1}/{len(original)} frames | {elapsed:.3f} s | {(k+1)/elapsed:.2f} fps',flush=True)
    print('Equal frames',sum(r[2]==0 for r in results),'/',len(original),'Max',max(r[3] for r in results),'mean',np.mean([r[4] for r in results]))
    target=folder/('binary-verify.json' if FROZEN else 'engine-verify.json')
    target.write_text(json.dumps(results,indent=1),encoding='utf8')
    if profile:
        timings=[]
        for p in PARTS:
            f=round(p.picked*60)
            case=[p.id]
            for quality,n in [(1,17),(2,11),(16,3)]:
                bench.expose(f,quality);ctx.finish()
                start=perf_counter()
                for i in range(n):bench.expose(f+i,quality)
                ctx.finish()
                case.append(round(1000*(perf_counter()-start)/n,2))
            timings.append(case)
        print('Profile',timings)
        target.with_suffix('.rates').write_text(json.dumps(timings),encoding='utf8')
    print('Completed',round(perf_counter()-before,2),'s')
if __name__=='__main__':
    try:verify(WORK/'live63',profile='--profile' in sys.argv)
    finally:glfw.terminate()
