"""Independent closed-GOP projections, spliced losslessly at integer frame times."""
from release import *
from story import *
import re
from time import perf_counter

ENDS=[0.,36.,76.8,134.4,192.,244.8,LENGTH]
SETTINGS=['--width','3840','--fps','60','--samples','16','--angle','192','--msaa','4','--cq','14']

def filename(i):
    return TEMP/f'picture-{i:02}.mp4'

def check(i):
    file=filename(i)
    v=next(s for s in inspect(file)['streams'] if s['codec_type']=='video')
    assert v['width']==3840 and v['height']==1600 and v['codec_name']=='hevc'
    assert v['pix_fmt']=='yuv420p10le' and v['avg_frame_rate']=='60/1'
    assert float(v['start_time'])==0.
    assert int(v['nb_frames'])==round((ENDS[i+1]-ENDS[i])*60)
    assert abs(float(v['duration'])-(ENDS[i+1]-ENDS[i]))<.0001
    return int(v['nb_frames'])
def splice():
    files=[filename(i) for i in range(len(ENDS)-1)]
    total=sum(check(i) for i in range(len(files)))
    assert total==FRAMES
    spec=TEMP/'picture.ffconcat'
    spec.write_text('ffconcat version 1.0\n'+''.join(
        f"file '{file.name}'\nduration {ENDS[j+1]-ENDS[j]:.6f}\n" for j,file in enumerate(files)),encoding='ascii')
    out=TEMP/'negative-splicing.mp4'
    subprocess.run(FF+['-f','concat','-i',str(spec),'-map','0:v:0','-tag:v','hvc1','-c:v','copy',
           '-video_track_timescale','15360','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(out)],check=True)
    data=inspect(out)['streams'][0]
    assert int(data['nb_frames'])==FRAMES and float(data['duration'])==LENGTH
    from qc import pts
    assert pts(out)==256
    out.replace(TEMP/'negative.mp4')
    print('Spliced',len(files),'reels',total,'frames at 60 fps',flush=True)
def draw(opts):
    order=opts.indices or [1,0,2,3,4,5]
    t0=perf_counter()
    total=sum(round((ENDS[i+1]-ENDS[i])*60) for i in order)
    start=0
    for i in order:
        cmd=[sys.executable,'-u',str(HERE/'record.py'),*SETTINGS,'--name',filename(i).stem,
             '--start',str(ENDS[i]),'--end',str(ENDS[i+1])]
        if opts.cpu:cmd+=['--cpu']
        job=subprocess.Popen(cmd,stdout=subprocess.PIPE,encoding='utf8',errors='replace')
        for line in job.stdout:
            m=re.match(r'(\d+)/(\d+) frames',line)
            if m:
                n=start+int(m.group(1));elapsed=perf_counter()-t0
                print(f'{n}/{total} frames | {elapsed:.3f} s | {n/elapsed:.3f} fps | reel {i}',flush=True)
            elif line.strip():print(line.strip(),flush=True)
        if job.wait():raise RuntimeError('projection failed for reel '+str(i))
        start+=check(i)
        print('Developed',i,filename(i).name,flush=True)
    if not opts.indices:splice()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--indices',type=int,nargs='+')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--splice',action='store_true')
    opts=p.parse_args()
    if opts.splice:splice()
    else:draw(opts)
