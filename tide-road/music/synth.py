"""Colours for the new plates. All time constants are in seconds, pitches in concert MIDI."""
from studio import *
from score import A,B,SUN,H
def stroke(kind,midi,duration,seed):
    t=seconds(duration)
    f=hz(midi)
    rng=np.random.default_rng(seed)
    sample=np.zeros_like(t)
    if kind in ('stone','bronze','blade'):
        ratios={'stone':[(1.,1),(.999,.41),(1.515,.34),(2.37,.21),(2.72,.053),(3.93,.058),(5.5,.095)],
                'bronze':[(1.,1),(1.008,.56),(2.33,.28),(2.72,.12),(3.69,.092),(4.44,.119),(7.11,.062)],
                'blade':[(1.,1),(1.98,.15),(2.756,.26),(4.1,.112),(6.3,.061)]}[kind]
        decay={'stone':1.063,'bronze':1.31,'blade':.362}[kind]
        for j,(r,a) in enumerate(ratios):
            sample+=a*np.sin(TAU*f*r*t)*np.exp(-t*(.83+j*.431)/decay)
        sample+=noise(duration,seed,900,6610)*.169*np.exp(-98*t)
    if kind in ('silk','reed','buzz','plectrum'):
        # Inharmonic damped string. Reflection on the bridge and a weak
        # sympathetic string are offset from the exciter by a few milliseconds.
        av=.91 if kind=='silk' else .774 if kind=='buzz' else .56
        phase=t+.0007*np.sin(32.*t)*np.minimum(t*.46,.681)+.00081*(1.-np.exp(-t*32.))
        if kind=='buzz':phase+=.00143*np.sin(19.*t)+.0135*(1.-np.exp(-7.6*t))
        if kind=='reed':phase+=.00032*np.sin(26.*t)
        for j in range(1,min(32,int(12500/f))):
            depth=(1./j**(.92 if kind=='buzz' else 1.18))*(.611+.51*sin(j*1.134)**2)
            decay=(.83+j*.229)/av
            sample+=np.sin(TAU*f*j*phase*(1+.00004*j*j)+j*1.37)*depth*np.exp(-decay*t)
        if kind=='buzz':
            sample+=.34*np.tanh(3.*sample)*np.sin(2.01*f*TAU*t)
            sample+=.078*np.cos(TAU*hz(69)*t)*np.exp(-.44*t)
        sample+=noise(duration,seed,650.,6042.)*.178*np.exp(-93*t)
        if kind=='plectrum':sample+=.24*noise(duration,seed,269.,2221.)*np.exp(-35*t)
    if kind in ('clay','bamboo'):
        env=1.-np.exp(-t*6.)
        phase=TAU*f*(t+.00034*env*np.sin(30.6*t)-.000746*(1.-np.exp(-36.*t)))
        sample=np.sin(phase)+.11*np.sin(2.*phase)+(.075 if kind=='bamboo' else .021)*np.sin(3.*phase)
        sample+=noise(duration,seed,1140.,4887.)*(.082 if kind=='bamboo' else .021)
        fade(sample,duration*.174,duration*.27)
    if kind=='organ':
        for j,(rate,g) in enumerate([(.5,.62),(1.,.91),(1.499,.097),(2.,.41),(3.,.057),(4.,.092)]):
            sample+=np.sin(TAU*rate*f*t+.082*np.sin(t*31.2))*g
        fade(sample,.062,.19)
    if kind=='flint':
        sample=np.sin(TAU*(t*f+1.7*(1.-np.exp(-46.*t))))*np.exp(-14.*t)
        sample+=.37*noise(duration,seed,199.,1253.)*np.exp(-29.*t)
    if kind=='tabla':
        for j,a in enumerate([1.,.31,.171,.083,.071]):
            phase=TAU*f*(t+.01*np.minimum(1.,t*3.)*np.sin(20.*t)+.009*(1.-np.exp(-27*t)))
            sample+=np.sin((j+1.)*phase)*a*np.exp(-t*(6.9+1.4*j))
        sample+=.27*noise(duration,seed,115.,3702.)*np.exp(-t*61)
    if kind=='ep':
        sample=np.sin(TAU*f*t+.81*np.sin(TAU*f*1.999*t)*np.exp(-t*4.2))*np.exp(-t*2.74)
    return fade(sample.astype(F),.001,.056)

def oriental(bus):
    idx=543
    def n(t,kind,key,d,gain,pan=0.):
        nonlocal idx
        idx+=3
        add(bus,stroke(kind,key,d,idx),t,gain,pan)
    def song(bar,part,kind,touch,register=0,span=1.,p=.2):
        for j,(beat,key,d) in enumerate(part):
            n(BAR*bar+beat*BEAT,kind,key+register,d*BEAT*span,touch*(.73 if d<.6 else 1.),p*cos(j*1.235))
    for j in range(3):
        t=BAR*(16+j)
        song(16+j,A[j],'stone',.47,0,2.39)
        n(t,'bronze',H[['D','Bb','As'][j]][1],2.37,.44,-.27)
        for i in range(4):n(t+i*.6,'flint',54+j,.257,.24 if not i%2 else .134,.24)
    for j in range(3):
        song(19+j,B[j],'silk',.749,0,1.85)
        t=BAR*(19+j)
        for i,midi in enumerate([[50,57,62,69],[43,50,58,65],[45,52,57,62]][j]):
            n(t+.081*i,'silk',midi,1.9,.329,-.31)
        for i in range(10):
            n(t+1.34+.083*i,'silk',[69,65,61][j],.327,.324-i*.016,.26)
    for j in range(8):
        if j in (0,3,4,6):
            t=BAR*(22+j)
            n(t,'reed',[50,57,46,43,50,48,46,45][j],2.16,.361,.31)
    for j in range(4):
        t=BAR*(30+j)
        for i in range(8):
            n(t+i*.30,'flint',51+4*(i%2),.199,.37 if i%4==0 else .137,.31*cos(i))
        n(t+.913,'blade',[70,69,67,76][j],1.,.189,-.17)
    for j in range(3):
        t=BAR*(34+j)
        song(34+j,A[j],'clay',.571,0,1.09)
        for i in range(8):
            n(t+i*.3,'flint',[47,62,59,51,53,66,64,49][i],.188,.49 if i in (0,3,6) else .295,-.24*cos(i))
    for j in range(4):
        song(37+j,B[j],'buzz',.543,0,1.46)
        t=BAR*(37+j)
        for i in range(8):
            n(t+i*.3,'tabla',[43,55,58,50,45,59,50,47][i],.411,.367+.138*cos(i*2.37),.31*sin(i))
            if not (i+j)%3:n(t+i*.3+.141,'tabla',61,.291,.203,-.36)
    for j,phrase in enumerate([[(0,69,2.67),(3,65,.8)],[(0.,62,2.9),(3.43,60,.43)],[(0.,62,1.8),(2.18,61,1.676)]]):
        song(41+j,phrase,'bamboo',.376,0,1.02)
    for j in range(3):
        t=BAR*(44+j)
        for i in range(8):
            index=[62,69,65,69,74,69,65,64][(i+2*j)%8]
            n(t+i*.3,'bronze',index,.649,.281 if i%2 else .34,-.39)
            n(t+i*.30+.14,'blade',index+7,.318,.171,.47)
        n(t,'bronze',[53,55,57][j],2.21,.47)
    for j in range(6):
        t=BAR*(47+j)
        for k in [0.,.75,1.5,3.]:
            n(t+.6*k,'plectrum',H[['F','C','Bb','As','D','A7'][j]][1]+12,.51,.269,.34)
    for j in range(3):
        t=BAR*(69+j)
        for key in H[['D','Gm','A7'][j]][:-1]:
            n(t,'organ',key,2.227,.161,.42*cos(key*1.32))

def tube(bus):
    # Carrier and main line collapse into an unstable frequency ratio as
    # the hand turns. The oscillator is integrated, never reset by a frame.
    T=seconds(9.6)
    switch=np.interp(T,[0.,4.564,4.8,5.174,5.4,5.67,9.6],[0.,0.,1.,1.,.0,.0,.0])
    g=.144*np.sin(TAU*50.*T)+.063*np.sin(TAU*100.*T+.37)
    g+=.041*noise(9.6,7668,122,1388)
    add(bus,fade(g,.02,.21),172.8,.77)
    for j,phrase in enumerate(A):
        for i,(b,k,dur) in enumerate(phrase):
            t=seconds(dur*.60)
            time=t+(j*4+b)*.6
            u=np.interp(time,T,switch)
            freq=hz(k)*(1+.51*np.sin(time*TAU*4.5)*u+u*.29)
            ph=TAU*np.cumsum(freq)/RATE
            voice=np.sin(ph+.143*np.sin(ph*2.)+u*np.sin(ph*1.69)*2.43)
            voice+=np.sin(ph*.5)*.274
            fade(voice,.013,.053)
            add(bus,voice,172.8+time[0],.423,.34*cos(i+j))
    t=seconds(.604)
    p=TAU*np.cumsum(156.+407.*np.sin(pi*t/.604)**2+57.*np.sin(t*48.))/RATE
    add(bus,fade(np.sin(p)+np.sin(1.332*p)*.52),177.6,.268)
def handheld(bus):
    # Two pulse voices, one triangle bass and a clocked noise channel.
    for j in range(3):
        start=182.4+j*BAR
        for i,(beat,note,length) in enumerate(B[j]):
            t=seconds(.573*length)
            ph=t*hz(note+12)
            y=((ph%1.<.25).astype(F)-.25)*.87
            add(bus,fade(y,.0014,.018),start+beat*.6,.813,-.17)
        harmony=H[['D','F','Bb'][j]]
        for k in range(16):
            t=seconds(.129)
            ph=t*hz(harmony[[1,3,2,4][k%4]]+12)
            y=np.sign(np.sin(TAU*ph))*np.exp(-3.34*t)
            add(bus,fade(y),start+k*.15,.187,.34)
        for k in range(8):
            t=seconds(.261)
            note=hz(harmony[k%2]);phase=t*note
            tri=abs((phase%1.)-.5)*4.-1.
            add(bus,fade(tri),start+k*.30,.622)
            hit=noise(.169,3157+j*8+k,1210 if k%2 else 128,10902)
            add(bus,fade(hit*np.exp(-seconds(.169)*(51. if k%2 else 23.))),start+k*.30,.31 if k%4==0 else .135)
    for j,phrase in enumerate(A[:3]):
        start=189.6+BAR*j
        for i,(beat,key,span) in enumerate(phrase):
            midi=key+12
            add(bus,stroke('ep',midi,span*.67,168),start+beat*.6,.59,-.24)
            add(bus,stroke('ep',midi-12,span*.75,274),start+beat*.6+.011,.33,.27)
        for i in range(8):
            k=H[['DM','G','As'][j]][[0,1,3,1][i%4]]
            add(bus,stroke('ep',k,.522,91),start+i*.3,.421,.0)
            if i%2:add(bus,stroke('blade',[79,81,88][j],.271,815+i),start+i*.3,.127,.38)
    for j,phrase in enumerate(SUN[:3]):
        start=206.4+j*BAR
        for i,(beat,key,span) in enumerate(phrase):
            t=seconds(span*.588)
            y=np.sin(hz(key)*TAU*t+1.19*np.sin(hz(key)*TAU*t*.501))+np.sin(TAU*hz(key)*1.007*t)*.427
            add(bus,fade(y,.018,.068),start+.6*beat,.36,.22)
        for k in range(4):
            t=seconds(.414)
            kick=np.sin(TAU*(52.*t+2.91*(1.-np.exp(-t*43.))))*np.exp(-8.*t)
            add(bus,fade(kick,.001,.094),start+k*.6,1.36)
            x=noise(.16,4891+k+j*19,2171.,12101.)*np.exp(-33.*seconds(.16))
            add(bus,x,start+k*.6+.30,.172,-.43)
            bass=hz(H[['DM','B','G'][j]][0])
            add(bus,fade(.61*np.tanh(np.sin(TAU*t*bass)*2.84),.14,.068),start+k*.6+.031,.89)
            if k%2:
                add(bus,noise(.174,532+j*32+k,340.,6326.)*np.exp(-18.*seconds(.174)),start+k*.6,.326,.22)
    for j in range(4):
        for i in range(8):
            note=H[['D','C','Bb','As'][j]][[1,2,4,2][i%4]]
            add(bus,stroke('ep',note+12,.61,172),213.6+j*BAR+i*.30,.176,.37)
def cry(bus):
    # A short portamento, copied across four string desks in divergence.
    for j in range(4):
        t=seconds(1.684)
        target=hz(73+2*j)
        freq=target*(1.+(.25+.067*j)*np.sin(np.clip(t*1.6,0.,pi))+.028*np.sin(t*37.+j)+.081*np.tanh((t-.793)*9.))
        phase=TAU*np.cumsum(freq)/RATE
        tone=sum(np.sin(phase*i+j*.31)/i for i in range(1,9))
        add(bus,fade(tone,.223,.64),161.68+j*.034,.159,-.49+j*.32)
def render():
    wet=blank()
    oriental(wet);cry(wet)
    wet+=ambience(wet,2.83,.281,8111)
    dry=blank()
    tube(dry);handheld(dry)
    dry+=ambience(dry,1.17,.144,1942)
    wet+=dry
    from cassette import tape
    wet[round(196.8*RATE):round(206.4*RATE)]=tape()
    sf.write(MIX/'colors.wav',wet,RATE,subtype='FLOAT')
    print('Completed plate-specific instruments',wet.shape,round(float(abs(wet).max()),3))
if __name__=='__main__':render()
