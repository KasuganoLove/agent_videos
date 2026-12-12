"""A drowned shopping arcade. Compose at concert +4, print, then drive the tape transport."""
from studio import *
from score import A

SPEED=.7937
TAKE_BEAT=60./126.
DURATION=9.6

def keys(k,d):
    t=seconds(d)
    a=TAU*t*hz(k+4)
    tine=(2.14*np.exp(-t*14)+.48*np.exp(-t*2.38))*np.sin(3.001*a)
    body=np.sin(a+tine+.37*np.sin(a*2.005))
    bloom=.28*np.sin(a*1.0041+.081*np.sin(t*17.))+.166*np.sin(a*2.012)
    return fade((body+bloom)*np.exp(-t*.961),.004,.14)

def reed(k,d,seed):
    t=seconds(d)
    articulation=.69+.28*np.sin(np.linspace(0,pi,len(t)))
    amp=articulation*(.957+.043*np.sin(t*25.7))
    bend=.0105*np.sin(t*33.)*np.clip((t-.083)*6.,0.,1.)-.074*np.exp(-29.*t)
    if d>.32:bend-=.033*np.clip((t-d+.084)*12.,0.,1.)**2
    a=TAU*hz(k+4)*np.cumsum(1.+bend)/RATE
    pipe=(.63+.154*np.exp(-t*13.))*np.sin(a+.26*np.sin(2.*a))
    body=np.sin(a+.78*pipe)+.33*np.sin(2.*a+.92*pipe)+.097*np.sin(4.*a+pipe)
    body+=.046*noise(d,seed,247.,3800.)*(.7+.45*np.exp(-t*19.))
    return fade(filt(body*amp,3100),.041,.094)

def fretless(k,d,slide):
    t=seconds(d)
    envelope=.976-.038*np.sin(t*32.7)
    f=hz(k+4)*(1.-slide*np.exp(-t*24.)+.0008*np.sin(t*21.))
    a=TAU*np.cumsum(f)/RATE
    note=np.sin(a+.48*np.sin(a*2.)*np.exp(-5.*t))+.23*np.sin(2.*a)+.104*np.sin(3.*a)
    return fade(note*envelope*np.exp(-t*1.47),.011,.076)

def gated(i):
    t=seconds(.424)
    head=np.sin(TAU*(177.*t+.92*(1.-np.exp(-85.*t))))*np.exp(-31.*t)
    snare=noise(.424,i,400.,9818.)*np.exp(-24.*t)+.58*head
    ir=noise(.424,566,159.,6771.)*np.exp(-t*3.9)*np.clip(t*56.,0.,1.)
    reflections=signal.fftconvolve(snare,ir/np.linalg.norm(ir))[:len(t)]
    return fade(snare+.67*reflections*np.clip((.224-t)*45.,0.,1.),.001,.077)

def takes():
    # Dm9, Fmaj9, Bbmaj9, A13sus resolving into the D-major phone cue.
    chordbook=[[53,57,60,64,69],[53,57,60,64,67],[50,53,57,60,65],[50,55,59,64,66]]
    roots=[38,41,34,33]
    raw=np.zeros((round(10.6*RATE),2),F)
    def place(x,beat,gain,pan=0.):add(raw,x,.48+beat*TAKE_BEAT,gain,pan)
    for j in range(4):
        root=roots[j];chord=chordbook[j];pos=j*4.
        for k,n in enumerate(chord):
            place(keys(n,2.51),pos+k*.016,.171,-.38+k*.107)
            place(keys(n,.824),pos+2.735+k*.017,.105,.28-k*.104)
            if k%2:place(keys(n+12,1.29),pos+1.522+k*.016,.077,.49)
        for i,(at,step,length,slide) in enumerate([(0.,0,1.36,.17),(1.5,7,.4,-.061),(2.,12,.63,.06),
                                                   (2.75,7,.69,.04),(3.61,0,.413,-.163)]):
            place(fretless(root+step,length*TAKE_BEAT,slide),pos+at,.73 if i==0 else .493)
        for i,(at,n,length) in enumerate(A[j]):
            if j==1 and i==0:n=72
            place(reed(n,(length+.07)*TAKE_BEAT,5219+13*i+j),pos+at+.047,.498,.15)
        for i in range(8):
            t=seconds(.255)
            tap=noise(.255,21+i+j*17,4009.,12895.)*np.exp(-t*(17. if i==5 else 64.))
            place(fade(tap,.001,.063),pos+i*.5+.026*(i%2),.127 if i%2 else .074,.37)
        for i in (1.,3.):place(gated(85+j*9+int(i)),pos+i+.017,.413,-.06)
        for i in (0.,1.761,2.5):
            t=seconds(.346)
            kick=np.sin(TAU*(61.*t+1.422*(1.-np.exp(-81.*t))))*np.exp(-11.1*t)
            place(fade(kick,.002,.056),pos+i,1.13 if not i else .735)
    return raw

def tape():
    raw=takes()
    t=seconds(DURATION)
    u=np.clip(t/.417,0.,1.)
    v=np.clip((DURATION-t)/.384,0.,1.)
    slew=.5+.5*np.cos(pi*np.minimum(u,v))
    ratio=(SPEED+(1.-SPEED)*slew)*2**((6.9*np.sin(TAU*.5*t)+1.73*np.sin(TAU*4.37*t))/1200.)
    # Anchor the transport at the first sample of the repeated half-beat.
    q=np.cumsum(ratio)
    q+=RATE*(.48+4.*TAKE_BEAT)-q[round(2.4*RATE)]
    dry=np.column_stack([np.interp(q,np.arange(len(raw)),raw[:,j]) for j in range(2)]).astype(F)
    wet=np.zeros_like(dry)
    tau=seconds(4.32)
    for j in (0,1):
        early=np.clip((tau-.054)*29.,0.,1.)
        ir=noise(4.32,66+j,57.,2760.)*np.exp(-tau*1.64)*early
        ir+=.28*noise(4.32,68+j,620.,6610.)*np.exp(-tau*3.19)*early
        feed=.566*dry[:,j]+.434*dry[:,1-j]
        wet[:,j]=signal.oaconvolve(feed,ir/np.linalg.norm(ir))[:len(dry)]
        wet[round(.453*RATE):,j]+=.281*dry[:-round(.453*RATE),1-j]
    wet*=np.sqrt(np.mean(dry**2)/np.mean(wet**2))
    mix=filt(.79*dry+.51*wet,3990.,order=3)
    mix=.976*np.tanh(mix*1.19)
    for j in (0,1):mix[:,j]+=.0057*noise(DURATION,15441+j,801.,8164.)
    return mix*np.minimum(np.clip(t/.064,0.,1.),np.clip((DURATION-t)/.114,0.,1.))[:,None]
