"""Time-critical picture/audio checks. Reads released pixels, decoded AAC and the PCM print."""
from release import *
from story import BY_ID
from writing import START,STEP,PLAN,LINES
from scipy import ndimage
import soundfile as sf
import numpy as np
from xml.etree import ElementTree

def images(path,start,count,w=960,interval=1):
    h=round(w/2.4)
    time=(round(start*60)-.012)/60.
    sample=f'select=not(mod(n\\,{interval})),' if interval!=1 else ''
    filters=sample+f'crop=iw:iw/2.4,scale={w}:{h}:flags=area,format=rgb24'
    output=subprocess.check_output(FF+['-xerror','-ss',str(time),'-threads','5','-i',str(path),'-an','-sn',
           '-map','0:v:0','-vf',filters,'-frames:v',str(count),'-fps_mode','passthrough','-f','rawvideo','pipe:1'])
    return np.frombuffer(output,np.uint8).reshape(count,h,w,3)
def soundtrack(path,t,length):
    data=subprocess.check_output(FF+['-xerror','-ss',str(t),'-i',str(path),'-t',str(length),'-map','0:a',
                                   '-c:a','pcm_f32le','-f','f32le','pipe:1'])
    return np.frombuffer(data,dtype='<f4').reshape(-1,2)
def about(path,strict=True):
    report={}
    # The light is measured in two neighbouring frames of the actual print.
    t=BY_ID[19].begin
    spark=images(path,t-1/60,2,w=1440).astype(float)
    before,after=spark
    def beam(img):
        return (img[:,:,1]>205)&(img[:,:,1]-img[:,:,0]>81)&(img[:,:,1]-img[:,:,2]>62)
    lit=beam(after)
    lit[:,0:330]=False;lit[:,1050:]=False;lit[253:343]=False
    mask=before.mean(-1)<59
    near=ndimage.binary_dilation(mask,iterations=5)
    coverage=float(np.logical_and(near,lit).sum()/max(1,lit.sum()))
    report['switch']=dict(frame=round(t*60),green_previous=int(beam(before).sum()),green_on=int(lit.sum()),
                              near_prior_dark=round(coverage,5))
    print('Lamp and trace',report['switch'],flush=True)
    if strict:assert not beam(before).any() and lit.sum()>1200 and coverage>.84
    # The cassette returns to the same half-beat 4 times. Quantisation
    # differences are expected in predictive HEVC/H.264 and lossy AAC.
    offset=199.2
    s=round(48000*offset)
    with sf.SoundFile(MIX) as inp:
        inp.seek(s)
        pcm=inp.read(4*14400,dtype='float32').reshape(4,14400,2)
    assert np.all(pcm==pcm[0])
    decoded=soundtrack(path,offset,1.2).reshape(4,14400,2)
    corr=float(np.min(np.corrcoef(decoded.reshape(4,-1))))
    samples=images(path,offset,72,480).astype('int16').reshape(4,18,-1)
    diffs=abs(samples[1:]-samples[0]).mean(axis=(1,2))
    advance=abs(np.diff(samples[0],axis=0)).mean()
    report['cassette']=dict(total=4,frames=18,pcm_per_channel=14400,wav_identical=True,aac_correlation=round(corr,6),
                          repeat_error=[round(float(x),4) for x in diffs],ordinary_step=round(float(advance),4))
    print('Tape playback',report['cassette'],flush=True)
    if strict:assert corr>.98 and max(diffs)<.26*advance
    # Sample once in the middle of each stroke. The highlighted row is read
    # from the blank gutter between line numbers and markup.
    plate=BY_ID[24].begin
    rowCenters=images(path,plate+START+STEP*2.5,len(PLAN),1440,round(STEP*60))
    xs=slice(49,59)
    bars=np.array([rowCenters[:,round(y*.375)-3:round(y*.375)+4,xs,1].mean((1,2)) for y in range(233,1477,42)])
    rows=(np.argmax(bars,axis=0)+1).tolist()
    preview=rowCenters[:,:,778:].copy()
    # Mask the temporary title in the upper left of the preview panel.
    preview[:,:184,:330]=0
    light=(preview.max(-1)>168).sum(axis=(1,2))
    vector=RELEASE/'画中游-骑行图.svg'
    assert len(ElementTree.parse(vector).getroot())==len(PLAN)
    assert vector.read_text(encoding='utf8').splitlines()==LINES
    report['svg']=dict(active_rows=rows,drawn_pixels=[int(v) for v in light],events=len(PLAN))
    print('SVG active rows',rows,'visible marks',light.tolist(),flush=True)
    if strict:assert rows==list(range(3,3+len(PLAN))) and light[-1]>light[0]*4
    # Determine when the last visible movement leaves the press stage.
    target=279.
    first=277.6
    coda=images(path,first,120,w=624).astype('int16')
    # Count changed pixels so a small piece of scarf at the edge counts,
    # even though it only affects a tiny fraction of the frame average.
    changed=(np.abs(coda-coda[-1]).max(axis=-1)>25).sum(axis=(1,2))
    moving=np.flatnonzero(changed>36)
    last=first+(int(moving[-1])+1)/60.
    bell=soundtrack(path,target-.3,1.2)
    period=bell[:12960]
    onset=np.flatnonzero(abs(bell).max(axis=1)>.007)[0]-14400
    report['final_bell']=dict(visual_clear_by=round(last,4),bell=target,empty_frames_before=round(60*(target-last)),
         peak_db_before=round(float(20*np.log10(abs(period).max()+1.e-12)),2),onset_samples=int(onset),
         final_tail_seconds=round(LENGTH-target,3))
    print('Bell',report['final_bell'],flush=True)
    if strict:assert last<=target-3/60. and abs(period).max()<.001 and abs(onset)<114
    (TEMP/(path.stem+'-cues.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
    print('Verified' if strict else 'Measured',path.name,flush=True)

if __name__=='__main__':
    key=sys.argv[1] if len(sys.argv)>1 else 'master'
    about({'master':MASTER,'study':TEMP/'work-sound.mp4'}[key],key!='study')
