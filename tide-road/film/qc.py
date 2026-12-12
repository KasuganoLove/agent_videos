"""Decode the release, measure cut points, changes in frame brightness and A/V sync."""
from pathlib import Path
import json,sys,subprocess,argparse
from time import perf_counter
import numpy as np
import soundfile as sf
from scipy import signal
from story import PARTS,FRAMES
from release import FF,TEMP,MIX,MASTER,verify,inspect,LENGTH

def alignment(path):
    ref,rate=sf.read(MIX,dtype='float32')
    data=subprocess.check_output(FF+['-xerror','-i',str(path),'-map','0:a:0','-c:a','pcm_f32le','-f','f32le','pipe:1'])
    aud=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    tolerance=len(aud)-len(ref)
    assert 0<=tolerance<1024
    delta=[]
    windows=[]
    for t in sorted([p.begin for p in PARTS[1:]]+[1.3,5.48,134.4,139.2,150.88,161.7,177.6,178.2,
                                                  186.,193.2,199.2,199.5,199.8,200.1,200.4,252.18,274.2,274.8,275.4,279.]):
        a=round((t-.13)*rate)
        b=a+round(.55*rate)
        x=ref[a:b].mean(1)
        test=aud[a-2048:b+2048].mean(1)
        shift=int(np.argmax(signal.correlate(test,x,mode='valid')))-2048
        delta.append(shift)
        sample=aud[a+shift:b+shift].mean(1)
        windows.append((t,shift,round(float(np.corrcoef(x,sample)[0,1]),6)))
    peak=float(20*np.log10(np.max(np.abs(aud))))
    print('Audio',rate,len(ref),len(aud),'peak',round(peak,2),'dBFS, maximum delay',max(map(abs,delta)),
          'samples. Min correlation',min(w[2] for w in windows),flush=True)
    assert max(map(abs,delta))<40 and peak<-.2
    return windows

def frames(path,quick=False):
    total=FRAMES
    w,h=288,120
    filters=f'scale={w}:{h}:flags=fast_bilinear:out_range=full,format=gray'
    base=FF+['-xerror','-i',str(path),'-map','0:v:0','-an','-vf',filters,'-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','pipe:1']
    job=subprocess.Popen(base,stdout=subprocess.PIPE,bufsize=w*h*60)
    previous=None
    before=perf_counter()
    samples={1,15,60,150,300,480,600,780,960,*[round(total*i*.01) for i in range(1,101)]}
    data=[]
    try:
        for frame in range(total):
            raw=job.stdout.read(w*h)
            if len(raw)!=w*h:raise IOError(f'missing frame {frame}')
            image=np.frombuffer(raw,np.uint8).astype('int16')
            diff=float(abs(image-previous).mean()) if previous is not None else 0.
            previous=image
            data.append((float(image.mean()),float(image.std()),diff,int(image.max())))
            if frame+1 in samples:
                elapsed=perf_counter()-before;n=frame+1
                print(f'{n}/{total} frames | {elapsed:.3f} s | {n/elapsed:.2f} fps',flush=True)
        assert len(job.stdout.read())==0
        if job.wait()!=0:raise RuntimeError('decoder failed')
    finally:
        if job.poll() is None:job.kill();job.wait()
    means,contrast,diff,high=np.asarray(data).T
    cuts=np.asarray([0],dtype=int)
    unusual=np.ones(total,dtype=bool);unusual[cuts]=False
    for q in [129.11,129.263,132.93,133.07,133.2,136.8,139.81,139.96,
              172.8,177.6,178.2,193.2,193.36,193.55,199.5,199.8,200.1,200.4,256.8,274.2,274.8,275.4]:
        unusual[round(q*60)-7:round(q*60)+9]=False
    core=np.arange(64,total-62)
    black=core[high[core]<19]
    frozen=core[diff[core]<.043]
    jumps=np.argsort(diff*unusual)[::-1][:15]
    largest=[(round(i/60,3),round(diff[i],2)) for i in jumps]
    print(f'Video {len(data)} frames, blank interior {len(black)}, repeat candidates {len(frozen)}')
    print('Largest changes outside designed impulses',[(float(t),float(v)) for t,v in largest[:10]])
    assert not len(black)
    return dict(levels=np.round(data,3).tolist(),largest=largest,
                repeats=frozen.tolist(),cuts=[(int(i),round(float(diff[i]),3)) for i in cuts])

def pts(path):
    raw=subprocess.check_output(['ffprobe','-v','error','-show_entries','packet=pts','-select_streams','v:0','-of','csv=p=0',str(path)])
    pts=np.array(sorted(int(l.strip().split(b',')[0]) for l in raw.splitlines() if l.strip()))
    assert len(pts)==FRAMES and pts[0]==0 and np.all(np.diff(pts)==pts[1])
    return int(pts[1])

if __name__=='__main__':
    options=argparse.ArgumentParser()
    options.add_argument('name')
    args=options.parse_args()
    path=MASTER if args.name=='master' else TEMP/(args.name+'.mp4')
    v=next(s for s in inspect(path)['streams'] if s['codec_type']=='video')
    verify(path,v['width'],v['codec_name'])
    result={'step':pts(path),'audio':alignment(path)}
    result.update(frames(path))
    (TEMP/(args.name+'-qc.json')).write_text(json.dumps(result),encoding='utf8')
    print('Verified',path.name,flush=True)
