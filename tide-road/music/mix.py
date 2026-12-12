"""Stereo master. Silence, hall decay and the final overtones are in the picture timebase."""
from studio import *

def envelope(p):
    return np.interp(np.arange(LEN)/RATE,[a for a,b in p],[b for a,b in p]).astype(F)[:,None]

def stereo_width(x,w):
    diff=(x[:,0]-x[:,1])*(.5*(w-1.))
    x[:,0]+=diff;x[:,1]-=diff

def section(name):
    data,rate=sf.read(MIX/(name+'.wav'),dtype=F,always_2d=True)
    assert rate==RATE and len(data)==LEN
    return data

def skip(audio):
    """Four identical half beats. Crossfade on the *inside* of the loop's tail."""
    first=round(199.2*RATE);size=round(BEAT*.5*RATE)
    length=round(.009*RATE)
    panel=audio[first:first+size].copy()
    v=np.sin(np.linspace(0.,pi*.5,length))[:,None]**2
    panel[-length:]=panel[-length:]*(1.-v)+v*audio[first-length:first]
    end=first+size*4
    audio[first:end]=np.tile(panel,(4,1))
    audio[end:end+length]=audio[first:first+length]*(1.-v)+v*audio[end:end+length]

def print_mix(gain=1.102,music_only=False):
    orchestra=section('orchestra')
    colors=section('colors')
    stereo_width(orchestra,1.13)
    stereo_width(colors,1.08)
    # The exposed colours have their own dynamic rather than competing
    # against a continuous fortissimo string desk.
    orchestra*=envelope([(0,.77),(4.7,.89),(13.,.97),(14.4,.94),(28.,.98),
                         (38.,.97),(38.4,.83),(45.6,.89),(52.8,.96),(55.4,.86),(71.,.98),
                         (72.,1.11),(81.6,.96),(88.8,.79),(96.,.93),(98.4,.95),(105.6,.89),
                         (112.8,1.02),(121.,1.02),(131.2,.98),(134.4,.85),(139.2,1.02),
                         (141.2,.74),(145.2,.85),(151.2,.92),(158.4,.89),(165.6,.99),
                         (172.8,.87),(174.,.1),(210.,.1),(213.6,.97),(223.2,.96),
                         (237.,.93),(243.,.94),(252.,1.),(255.,.76),(256.32,.51),
                         (256.8,.91),(262.,.93),(264.,.81),(267.,.77),
                         (268.8,.94),(271.2,.91),(273.6,.71),(275.55,.36),(276.2,0.)])
    colors*=envelope([(0.,.89),(38.4,.98),(45.6,.81),(52.8,.83),(53.9,1.17),(81.6,1.1),
                      (88.8,1.03),(98.4,.95),(105.6,.96),(112.8,1.13),(127.2,1.22),
                      (158.4,1.23),(165.6,1.),(172.8,1.28),(182.4,1.01),(189.6,1.22),
                      (196.8,1.28),(206.4,1.15),(213.6,1.16),(223.2,.95)])
    music=orchestra+colors
    if not music_only:
        weather=section('weather')
        detail=section('detail')
        stereo_width(weather,1.19)
        # Close microphones fade on long shots. Cut all ambience before the bell.
        detail*=envelope([(0,.46),(4.75,.65),(5.3,1.15),(8.,.63),(10.8,1.1),(14.,.69),
                          (19.,.57),(24.,.88),(34.,.77),(38.4,1.05),(52.8,.38),
                          (59.9,.39),(60.8,.71),(72.,1.13),(81.6,1.17),(105.6,1.06),
                          (112.8,.79),(126.2,.9),(132.2,.77),(138.2,.41),(140.2,.81),
                          (148.2,.75),(152.8,.395),(156.2,.88),(164.,.97),
                          (172.8,1.36),(182.4,1.09),(189.6,1.18),(213.6,1.26),(223.2,.91),
                          (245.,.91),(249.8,1.04),(254.,.58),(262.,.40),(264.,.67),(268.8,1.),(277.,1.17)])
        weather*=envelope([(0,1.),(14.,1.35),(59.4,1.17),(72.,1.09),(112.8,1.37),(126.2,1.27),
                           (129.2,.96),(132.2,1.06),(134.5,.22),(137.3,.35),(139.2,1.),
                           (142.1,.63),(143.99,.20),(149.2,.88),(160.2,1.0),(223.2,1.09),
                           (238.,1.12),(253.,.97),(257.,1.17),(264.,1.12),(266.21,.51),
                           (266.40,.12),(267.02,.02),(273.55,.02),(274.0,1.),(275.97,0.)])
        music+=detail+weather
    # A gentle high-pass and split shelf; retain the wide string desks, the
    # bowed metal highs and the low articulation of the bass drum.
    music=filt(music,26.,'highpass')
    music+=.077*filt(music,2600.,'highpass')-.115*filt(music,[200.,520.],'bandpass')
    # Conservative feed-forward level control. The two channels share gain.
    block=240
    amplitude=np.sqrt(np.mean(np.sum(music.reshape(-1,block,2)**2,axis=-1),axis=1)*.5)
    loudness=ndimage.gaussian_filter1d(amplitude,22.)
    control=(np.minimum(1.,.79/np.maximum(.01,loudness)))**.37
    control=ndimage.gaussian_filter1d(control,8.)
    music*=np.repeat(control,block)[:,None]
    music*=gain*.212
    future=ndimage.maximum_filter1d(np.max(abs(music),axis=1),int(.019*RATE),origin=-int(.008*RATE))
    limit=np.minimum(1.,.801/np.maximum(future,.01))
    # Smooth the reduction in 1ms blocks. Rise and release are both continuous.
    gainCurve=limit.reshape(-1,48).min(axis=1)
    gainCurve=ndimage.minimum_filter1d(gainCurve,28,origin=8)
    gainCurve=ndimage.gaussian_filter1d(gainCurve,4.0)
    music*=np.interp(np.arange(LEN),np.arange(len(gainCurve))*48,gainCurve).astype(F)[:,None]
    music=np.clip(music,-.827,.827)
    music*=envelope([(0,0),(.28,1.),(280.34,1.),(280.76,0.),(280.8,0.)])
    skip(music)
    sf.write(MIX/('album.wav' if music_only else 'tide.wav'),music,RATE,subtype='PCM_24')
    print('Mix',music.shape,'peak dBFS',round(float(20*np.log10(abs(music).max())),2),
          'rms',round(float(10*np.log10(np.mean(music**2))),2))
    return music

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--gain',type=float,default=1.102)
    print_mix(p.parse_args().gain)
