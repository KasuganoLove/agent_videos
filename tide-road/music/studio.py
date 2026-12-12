"""Offline 48 kHz orchestra, spatial mix and printed cues for The Tide Road."""
from pathlib import Path
from functools import lru_cache
from math import sqrt,sin,cos,pi
import numpy as np
import soundfile as sf
from scipy import signal,ndimage
import json
from instruments import CACHE,BANK

RATE=48000
SECS=280.8
BEAT=.6
BAR=2.4
LEN=round(RATE*SECS)
TAU=2*pi
F=np.float32
ROOT=Path(__file__).resolve().parents[2]
MIX=CACHE/'mix'
MIX.mkdir(exist_ok=True,parents=True)
catalog=json.loads((BANK/'analysis.json').read_text(encoding='utf8'))

panorama={
    'vln':-.46,'solo':-.18,'vla':-.085,'vc':.26,'bass':.33,'bow':-.31,'chop':.28,'pizz':-.25,
    'horn':.20,'horns':.24,'trumpet':-.19,'bones':.18,'tuba':.05,'timps':-.27,
    'flute':-.14,'reed':.11,'oboe':.075,'trem':-.3,'piano':.02,'harp':-.45,'glock':.39,
    'snap':-.29,'gong':.3,'clang':-.13,'swish':-.12,'tamb':.57,'shaker':.43
}
limits={
    'vln':(55,89),'vla':(48,82),'vc':(36,74),'solo':(55,91),'bass':(29,56),
    'horn':(34,73),'horns':(34,69),'trumpet':(53,84),'tuba':(28,57),'bones':(34,65),
    'flute':(60,92),'oboe':(58,88),'trem':(55,84),'reed':(50,84),
    'bow':(55,86),'chop':(36,76),'harp':(32,93),'pizz':(36,77),'glock':(75,100),
    'piano':(32,91),'timps':(37,54)
}
desk_eq={
    'vln':(.71,135,11000),'vc':(.92,53,8600),'vla':(.80,90,8800),'solo':(.75,120,9900),
    'bass':(1.06,26,3600),'horn':(.87,46,6700),'bones':(.79,38,6300),'trumpet':(.64,110,7600),
    'tuba':(.94,34,5100),'flute':(.60,150,9500),'oboe':(.59,162,7800),'reed':(.67,95,8400),
    'harp':(.69,59,11300),'glock':(.38,360,10200),'piano':(.81,44,10000),
    'bow':(.63,135,8000),'chop':(.75,66,9000),'pizz':(.75,52,9000),'horns':(.77,70,7350),
    'timps':(1.05,34,4400),'trem':(.55,178,8900),'low':(1.18,26,2900),'clang':(.59,330,12500),
    'gong':(.71,45,6700),'metal':(.47,220,8500),'swish':(.6,120,14000),
    'shaker':(.65,1800,12800),'tamb':(.65,480,14000)
}
legato={'vln','solo','vc','vla','bass','trem','flute','oboe','reed','horn','bones','trumpet','tuba'}
drums={'timps','boom','low','clang','rattle','snap','swish','tamb','shaker','metal','gong'}

def hz(note):return 440.*2**((note-69)/12)
def db(db):return 10.**(db/20.)
def seconds(d):
    return np.arange(round(d*RATE),dtype=np.float64)/RATE
def ensure_pitch(key,note):
    a,b=limits.get(key,(0,140))
    while note<a:note+=12
    while note>b:note-=12
    return note

def fade(x,attack=.003,release=.05):
    a=min(len(x)//2,round(RATE*attack));r=min(len(x)//2,round(RATE*release))
    if a>0:x[:a]*=np.sin(np.linspace(0,pi/2,a))**2
    if r>0:x[-r:]*=np.cos(np.linspace(0,pi/2,r))**2
    return x

def filt(x,freq,mode='lowpass',order=2):
    sos=signal.butter(order,freq,btype=mode,output='sos',fs=RATE)
    return signal.sosfilt(sos,x,axis=0).astype(F)

def noise(d,seed,low,high):
    x=np.random.default_rng(seed).normal(0.,1.,round(RATE*d)).astype(F)
    x=filt(x,[low,high],'bandpass')
    return x/max(np.std(x),1e-6)

def level(a,width=.05):
    step=int(RATE*width)
    if len(a)<step:return np.mean(a*a)**.5
    return np.max(np.mean(a[:len(a)//step*step].reshape(-1,step)**2,axis=1))**.5

@lru_cache(maxsize=250)
def source(voice,name):
    stereo,sr=sf.read(BANK/(name+'.wav'),dtype='float32',always_2d=True)
    x=stereo.mean(axis=1)
    if np.std(x)<.35*np.std(stereo[:,0]):x=stereo[:,0]
    if sr!=RATE:
        n=np.gcd(sr,RATE)
        x=signal.resample_poly(x,RATE//n,sr//n).astype(F)
    strength,high,low=desk_eq.get(voice,(.82,45,12000))
    x=filt(x,[high,low],'bandpass',order=2)
    # Place the musical transient, not the start of the recorded pre-roll, on the beat.
    block=int(.003*RATE)
    levels=np.mean(x[:len(x)//block*block].reshape(-1,block)**2,1)
    onset=int(np.argmax(levels>np.max(levels)*(.035 if voice in legato else .02))*block)
    if voice in legato:
        start=max(0,onset-int(.095*RATE))
    else:start=max(0,onset-int(.011*RATE))
    if voice in ('swish','rattle','gong'):start=0
    delay=(onset-start)/RATE
    x=x[start:].copy()
    x*=strength/max(level(x,.045 if voice not in legato else .155),.00001)
    return x,delay

def sample(voice,midi,duration,velocity,rng,detune=0.,force=False):
    notes=catalog[voice]
    midi=ensure_pitch(voice,midi)
    options=sorted(notes,key=lambda n:abs(midi-n['midi']))
    note=options[0]
    # Alternate bow strokes and reed attacks by also sampling a neighbouring
    # recorded pitch, repitched to the same concert note.
    if voice in ('chop','pizz','bow','horns','timps') and len(options)>1 and abs(midi-options[1]['midi'])<=3:
        if rng.random()<.29:note=options[1]
    x,delay=source(voice,note['name'])
    if voice not in drums or voice=='timps':
        rate=2**((midi-note['pitch']+detune/100.)/12.)
    else:rate=2**((midi-60)/12.)
    if voice in drums:rate*=rng.uniform(.982,1.018)
    if voice in legato:
        pre=delay/rate+.018
        tail=min(.37,.124+duration*.18)
        size=round((pre+duration+tail)*RATE)
    else:
        pre=delay/rate
        decay=.15 if voice in ('bow','chop','horns','pizz') else min(1.,duration*.33)
        tail=min(duration*.31,decay)
        size=round((pre+duration+tail)*RATE)
    size=max(128,min(int((len(x)-1)/rate),size))
    u=np.arange(size,dtype=np.float64)
    if voice in legato:
        speed=rate*(1.+rng.uniform(-.0019,.0019))
        q=u*speed
        # Very small differences between desks and the pitch centre of a held note.
        q+=np.sin(u*(TAU*rng.uniform(.74,1.18)/RATE))*7.4
    else:q=u*rate
    q=np.minimum(q,len(x)-1.001)
    nearby=np.minimum(q.astype(np.int32),len(x)-2)
    fraction=(q-np.floor(q)).astype(F)
    y=x[nearby]+(x[nearby+1]-x[nearby])*fraction
    if voice in legato:
        attack=min(size*.24/RATE,.048+duration*.044)
        fade(y,attack,tail)
        bend=rng.uniform(.82,1.25)
        curve=.62+.38*np.sin(np.linspace(.11,pi*.96,size,dtype=F)**bend*pi**(1.-bend))
        y*=curve
    else:
        fade(y,.0016,tail)
    if voice in ['flute','solo','reed','oboe','vln'] and midi>=78:y*=.87
    if voice in ('vln','horn','flute','solo','oboe','trumpet','vla','horns'):
        air=.051+.245*np.clip((.57-velocity)/.43,0.,1.)
        y-=air*filt(y,2180.,'highpass')
    if voice in ['piano','harp','bass'] and midi<44:y*=.85
    if not force:pre=min(.26,pre)
    return y,pre

def add(bus,x,at,level,pan=0.):
    first=round(at*RATE)
    if first>=len(bus) or first+len(x)<1:return
    i=max(0,first);j=min(len(bus),first+len(x))
    cut=x[i-first:j-first]
    if x.ndim==2:
        bus[i:j]+=cut*level
    else:
        pan=min(.96,max(-.96,pan))
        bus[i:j,0]+=cut*(sqrt(1.-pan)*level)
        bus[i:j,1]+=cut*(sqrt(1.+pan)*level)

def blank():
    return np.zeros((LEN,2),dtype=F)

def ambience(signal_in,length,depth,seed):
    """A stereo room with diffuse early bounces and a frequency-dependent tail."""
    result=blank()
    rng=np.random.default_rng(seed)
    count=round(length*RATE)
    t=np.arange(count)/RATE
    for i in [0,1]:
        impulse=np.zeros(len(t),dtype=F)
        for lo,hi,s,coef in [(55.,630.,.98,.73),(630.,3200.,.87,.35),(3200.,9500.,.54,.16)]:
            values=noise(length,982+i+int(lo),lo,hi)
            values*=(np.exp(-6.9*t/(length*s))*np.minimum(1.,np.maximum(0.,(t-.024)/.047)))
            impulse+=coef*(values/np.sqrt((values*values).sum()))
        for q in [.012,.027,.039,.054,.068,.084,.115,.155]:
            impulse[round((q+rng.uniform(-.003,.003))*RATE)]=rng.uniform(-.176,.18)
        feed=signal_in[:,i]*.67+signal_in[:,1-i]*.33
        result[:,i]=signal.oaconvolve(feed,impulse,mode='full')[:LEN]
    # Equalise room energy, preserving the level difference between scenes.
    result*=depth*np.sqrt(np.mean(signal_in**2)/max(1e-12,np.mean(result**2)))
    return result

def vocal(note,duration,seed,vowel=.5):
    """Original wordless choir. Voices have related but independent pitch motion."""
    r=np.random.default_rng(seed)
    t=seconds(duration)
    out=np.zeros_like(t,dtype=F)
    f0=hz(note)
    for k in range(4):
        rise=r.uniform(-.006,.006)
        phase=TAU*f0*(t*(1.+rise)+.00017*np.sin(t*r.uniform(25.,34.)+r.random()*6)-.001*np.minimum(.7,t)) + r.random()*6.28
        for j in range(1,min(32,1+int(5000/f0))):
            f=j*f0
            a=.038/j**1.16
            for center,width,strength in [(560+vowel*148,105,.122),(1020+vowel*198,122,.041),(2450,227,.015),(3210,304,.01)]:
                a+=strength*np.exp(-.5*((f-center)/width)**2)
            out+=a*np.sin(phase*j)
    fade(out,min(duration*.264,.57),min(duration*.47,.79))
    return out/level(out,.14)

class Orchestra:
    def __init__(self,seed=78355):
        self.rng=np.random.default_rng(seed)
        self.sections={k:blank() for k in ('strings','brass','winds','keys','percussion','choir')}
        self.events=[]
        self.conductor=[]

    def note(self,bar,beat,name,midi,beats,touch,pan=None,detune=0,delay=0.,precise=False):
        start=bar*BAR+beat*BEAT
        length=beats*BEAT
        rng=self.rng
        if pan is None:pan=panorama.get(name,0)
        if name=='voice':
            key='choir';samples=vocal(midi,length,len(self.events)+456,bar%3/2)
            lead=.06
        else:
            if name in drums:key='percussion'
            elif name in ('horn','horns','bones','tuba','trumpet'):key='brass'
            elif name in ('vln','vla','vc','solo','bow','chop','pizz','trem','bass'):key='strings'
            elif name in ('piano','harp','glock'):key='keys'
            else:key='winds'
            cents=detune+(rng.normal(0,2.1) if name not in drums else .0)
            samples,lead=sample(name,midi,length,touch,rng,cents)
        if bar==109 and name in legato:
            # The desks release individually across the cut back to stone.
            release=np.clip((np.arange(len(samples))/RATE-1.07)/2.21,0.,1.)
            samples*=np.cos(release*1.57)**1.51
        lag=0 if precise else rng.uniform(-.013,.015)
        at=start+delay+lag-lead
        volume=touch*(1. if precise else float(rng.uniform(.947,1.034)))
        add(self.sections[key],samples,at,volume,pan+rng.uniform(-.046,.046))
        self.events.append((round(start,4),name,midi,beats,touch))

    def swell(self,at,amount,stretch,pan):
        roll,_=source('swish',catalog['swish'][0]['name'])
        lead=int(np.argmax(abs(roll)))
        target=int(len(roll)*stretch)
        pos=np.arange(min(target,round(7.61*RATE)))/stretch
        signal=np.interp(pos,np.arange(len(roll)),roll).astype(F)
        fade(signal,.41,1.76)
        add(self.sections['percussion'],signal,at-lead*stretch/RATE,amount,pan)

    def render(self):
        buses=self.sections
        bed=blank();send=blank()
        for name,mix,depth in [('strings',1.,.72),('brass',.96,1.0),('winds',1.06,.85),('keys',1.,.79),
                               ('percussion',1.,.75),('choir',.87,1.23)]:
            path=buses[name]
            bed+=path*mix;send+=path*depth
        bed+=ambience(send,4.66,.34,951)
        # An additional late return in the quiet passages and closing cadence.
        end=np.clip((np.arange(LEN)/RATE-261.72)/2.39,0.,1.).astype(F)
        bed+=ambience(send*end[:,None],5.81,.31,5122)
        bed+=ambience(buses['choir']+buses['keys']*.47,6.20,.27,793)
        sf.write(MIX/'orchestra.wav',bed,RATE,subtype='FLOAT')
        (MIX/'score.json').write_text(json.dumps(self.events,ensure_ascii=False),encoding='utf8')
        return bed
