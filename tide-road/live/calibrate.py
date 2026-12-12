"""Controlled native timing. Warm each scene, finish the GPU queue per batch,
never count the scene construction or readback as rendering throughput.
"""
import json,statistics,subprocess
from engine import *
from time import perf_counter as now
def sample_load():
    v=subprocess.run(['nvidia-smi','--query-gpu=utilization.gpu,power.draw,temperature.gpu,memory.used,clocks.current.graphics','--format=csv,noheader,nounits'],capture_output=True,encoding='utf8',creationflags=0x08000000)
    if v.returncode:return None
    return list(map(float,v.stdout.splitlines()[0].strip().split(',')))
def batch(bench,f,taps,n):
    bench.expose(f,taps)
    bench.ctx.finish()
    start=now()
    for i in range(n):bench.expose(f+i,taps)
    bench.ctx.finish()
    return round((now()-start)*1000/n,4)
def evaluate(folder,label='isolated',repeats=3):
    folder=Path(folder)
    t0=now()
    win,ctx=window(False)
    bench=OpticalBench(ctx)
    m=bench.film
    m.artwork()
    records=[]
    locations=[(p.title,p.picked) for p in PARTS]+[('唐宋交界',52.8),('虹桥交界',72.),('影子点亮',172.8),('代码入港',223.2)]
    total=len(locations)*(repeats+1);progress=0
    report={'start':sample_load(),'data':records,'gpu':ctx.info['GL_RENDERER'],'passes':repeats}
    def post():
        nonlocal progress
        progress+=1
        dt=now()-t0
        print(f'{progress}/{total} frames | {dt:.3f} s | {progress/dt:.3f} fps',flush=True)
    for title,t in locations:
        f=round(t*60)
        bench.expose(f,1);ctx.finish()
        records.append(dict(title=title,f=f,ms=[]))
        post()
    report['loaded']=sample_load()
    for rnd in range(repeats):
        for row in (records if rnd%2==0 else reversed(records)):
            f=row['f']
            row['ms'].append([batch(bench,f,1,17),batch(bench,f,2,11),batch(bench,f,16,3)])
            if ctx.error!='GL_NO_ERROR':raise RuntimeError('GPU error')
            post()
    report['end']=sample_load()
    a=np.median(np.array([r['ms'] for r in records]),axis=1)
    for i,quality in enumerate([1,2,16]):
        vals=a[:len(PARTS),i]
        print('Samples',quality,'single chapter min, median, max',np.percentile(vals,[0,50,100]).round(3).tolist(),
           'effective fps across picks',round(float(1000/np.mean(vals)),2),'crossings',a[len(PARTS):,i].round(3).tolist())
    report['elapsed']=now()-t0
    (folder/(label+'.json')).write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
    print('Card',report['gpu'],'before',report['start'],'elapsed',round(report['elapsed'],3))
if __name__=='__main__':
    try:evaluate(WORK/'live63',sys.argv[1] if len(sys.argv)>1 else 'isolated',int(sys.argv[2]) if len(sys.argv)>2 else 3)
    finally:glfw.terminate()
