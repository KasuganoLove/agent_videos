"""Measure actual sample pitch and dynamic range before assigning the orchestral desks."""
from instruments import *
import numpy as np
import soundfile as sf
from scipy import signal

def analyse(p):
    voice,note=p.stem.split('-',1)
    stereo,rate=sf.read(p,dtype='float32',always_2d=True)
    x=stereo.mean(1)
    window=min(len(x),int(rate*1.2))
    threshold=np.max(abs(x))*.015
    start=np.argmax(abs(x)>threshold)
    a=max(0,int(start)-int(.01*rate))
    x=x[a:]
    rms=np.sqrt(np.mean(x[:window]**2))
    peak=float(np.max(abs(x)))
    if note=='one':
        midi=0;frac=0.
    else:
        xx=x[:window];nfft=2**int(np.ceil(np.log2(len(xx)*4)))
        e=abs(np.fft.rfft(xx*np.hanning(len(xx)),nfft))
        f=np.fft.rfftfreq(nfft,1./rate)
        e[f<25]=0
        if note[0] in 'CDEFGAB' and re.fullmatch(r'[A-G][#b]?-?\d',note):
            pitchClass={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[note[0]]+int('#' in note)-int('b' in note)
            # The ensemble stems name middle C as C3; the solo fiddle,
            # concert harp and upright use scientific octave numbering.
            octave=int(note[-1])+(1 if voice in ('harp','solo','piano') else 2)
            midi=12*octave+pitchClass
        else:
            # The shell modes are near 1 : 1.5 : 2. Tune to the sustained mode.
            midi=[41,47,49,52,54][int(note[-1])-1]
        hz=440.*2.**((midi-69)/12.)
        # Resolve the pitch centre using the actual strongest harmonics in cents.
        offsets=np.linspace(-.66,.66,265)
        hs=np.arange(1,9)
        freqs=hz*hs[None,:]*2.**(offsets[:,None]/12.)
        partials=np.interp(freqs.ravel(),f,e).reshape(freqs.shape)
        frac=offsets[np.argmax((partials/np.sqrt(hs[None,:])).sum(1))]
    return dict(name=p.stem,midi=int(midi),pitch=float(midi+frac),start=a/rate,duration=len(x)/rate,
                peak=peak,rms=float(rms),channels=int(stereo.shape[1]),rate=rate)

if __name__=='__main__':
    def go(p):
        result=analyse(p)
        return result
    notes=sorted(BANK.glob('*.wav'))
    data={}
    t0=time.monotonic()
    with pool.ThreadPoolExecutor(max_workers=5) as jobs:
        for n,entry in enumerate(jobs.map(go,notes),1):
            voice=entry['name'].split('-')[0];data.setdefault(voice,[]).append(entry)
            if n in (1,9,50,100,150,200,len(notes)):print(n,'/',len(notes),'elapsed',round(time.monotonic()-t0,2),flush=True)
    for voice,notes in data.items():
        notes.sort(key=lambda r:r['midi'])
        print(voice,len(notes),' '.join(str(r['midi']) for r in notes))
    (BANK/'analysis.json').write_text(json.dumps(data,indent=1),encoding='utf8')
