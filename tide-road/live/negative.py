"""Regenerate the raw reference just before NVENC. Only hashes are retained.
Run independently of the native executable, under the production GL driver.
"""
import hashlib
from time import perf_counter
from bake import *
from record import Shutter

def negative():
    target=OUT/'negative.sha256'
    film=Movie(WIDTH,4,1,True,True)
    shutter=Shutter(film,16,60,192.)
    t0=perf_counter()
    report={1,8,16,32,56,120,160,210,*(round(FRAMES*i/200.) for i in range(1,201))}
    resume=('--continue' in sys.argv and target.is_file())
    start=target.stat().st_size//32 if resume else 0
    if resume:assert target.stat().st_size==32*start and start<=FRAMES
    total=FRAMES-start
    report.update({*(start+n for n in (1,8,16,32,60,120,240)),FRAMES})
    print('Start at',start,'remaining',total,flush=True)
    with target.open('ab' if resume else 'wb') as f:
        for frame in range(start,FRAMES):
            image=shutter.frame(frame)
            f.write(hashlib.sha256(image).digest())
            n=frame+1
            if n in report:
                f.flush()
                dt=perf_counter()-t0
                print(f'{n-start}/{total} frames | {dt:.3f} s | {(n-start)/dt:.2f} fps',flush=True)
                assert film.gpu.ctx.error=='GL_NO_ERROR'
    assert target.stat().st_size==FRAMES*32
    print('Finished optical reference',FRAMES,round(perf_counter()-t0,3),'s',flush=True)

if __name__=='__main__':negative()
