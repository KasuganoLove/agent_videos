"""Independent 4K QA samples. The projector packer never reads this directory."""
from bake import *
CHECK=OUT/'reference';CHECK.mkdir(exist_ok=True,parents=True)
CHECKTIMES=[1.8,10.95,16.61,30.12,38.4,42.1,45.6,49.3,52.8,57.9,64.51,66.34,72.,76.6,85.8,95.56,
 98.4,102.1,109.73,117.3,120.87,134.45,137.2,139.34,144.25,149.8,158.4,162.13,169.44,172.8,175.4,177.9,182.4,
 185.91,193.25,194.15,199.3,203.14,210.39,215.73,221.26,223.2,229.26,235.1,250.2,260.48,266.4,271.7,274.55,278.57,279.]
def frames():return [round(t*60) for t in CHECKTIMES]
def master():
    from release import MASTER,FF
    for fr in frames():
        yield fr,subprocess.check_output(FF+['-ss',str((fr-.006)/60),'-threads','6','-i',str(MASTER),'-map','0:v:0',
            '-frames:v','1','-pix_fmt','p010le','-f','rawvideo','pipe:1'])
def raw():
    from record import Shutter
    film=Movie(3840,4,1,True,True)
    shutter=Shutter(film,16,60,192.)
    for fr in frames():yield fr,shutter.frame(fr)
def store(which):
    before=perf_counter()
    (CHECK/'index.json').write_text(json.dumps(frames()))
    for j,(fr,b) in enumerate(master() if which=='print' else raw()):
        assert len(b)==WIDTH*HEIGHT*3
        (CHECK/f'{which}-{fr}.p010').write_bytes(b)
        dt=perf_counter()-before
        print(f'{j+1}/{len(frames())} frames | {dt:.3f} s | {(j+1)/dt:.3f} fps',flush=True)
    print('Reference',which,len(frames()),'complete',flush=True)
if __name__=='__main__':store(sys.argv[1])
