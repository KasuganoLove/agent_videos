"""Mechanical, weather and narrative effects synthesized for the picture cut."""
import sys
from studio import *
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'film'))
from route import ARC,TIMES,VELOCITY,CRANK_ARC,Route

def curve(t,points):
    grid=np.asarray(points)
    return np.interp(t,grid[:,0],grid[:,1]).astype(F)

def bell(f,d,seed):
    t=seconds(d)
    signal=np.zeros_like(t)
    for freq,amp,ring in [(1.,.415,.424),(1.00326,.156,.47),(1.507,.200,.35),(1.997,.112,.294),
        (2.606,.075,.3),(3.84,.029,.11),(5.107,.062,.03)]:
        signal+=amp*np.sin(TAU*t*f*freq)*np.exp(-t/ring)
    signal+=.09*noise(d,seed,1800,10350)*np.exp(-t/.006)
    return fade(signal,.00028,.042).astype(F)

def thunk(note,d,drift,decay,seed):
    t=seconds(d)
    f=hz(note)
    phase=TAU*(f*t+drift*.037*(1-np.exp(-t/.037)))
    main=(np.sin(phase)+.34*np.sin(phase*1.97)+.22*np.sin(phase*2.67))*np.exp(-t/decay)
    main+=.31*noise(d,seed,90,5200)*np.exp(-t/.021)
    return fade(main,.0014,.04)

def signal_flare(d,up=True):
    t=seconds(d)
    key=np.array([38,50,57,62,66,69,74,81,86,93])
    data=np.zeros((len(t),2),dtype=F)
    for j,k in enumerate(key):
        freq=hz(k)
        pan=.68*cos(1.51*j)
        gate=np.sin(np.pi*np.clip((t-.0-.025*j)/(d-.027*j),0.,1.))**(.35+.011*j)
        amp=.94/(.67*j+1)
        voice=np.sin(TAU*freq*(t-.23*(1-np.exp(-t/.3))*(1 if up else -1))+.13*sin(j))
        data[:,0]+=voice*amp*gate*(1-pan)
        data[:,1]+=voice*amp*gate*(1+pan)
    return data

def place_wind(bus,start,length,level_,seed,band,pan=0.,rise=.11,release=.27):
    t=seconds(length)
    env=np.sin(pi*np.clip(t/rise,0.,1.)*.5)*np.sin(pi*np.clip((length-t)/release,0.,1.)*.5)
    env*=.79+.136*np.sin(t*1.53)+.06*np.sin(t*4.3)
    for c in [-1,1]:
        value=noise(length,seed+c+2,*band)
        add(bus,env*value,start,level_*.64,pan+c*.54)

def rolling(bus):
    # Produce tooth and plank contacts in distance space; their rhythm follows
    # the actual speed integral and the projected slow motion through the gap.
    rng=np.random.default_rng(1265)
    for wheel in [-.649,.649]:
        for era in [0,1,2,3,4,5,6,7,8]:
            route=Route(era)
            length=route.length
            period=[.78,.94,1.41,.292,.72,.34,.448,2.34,.31][era]
            start=[0,-11,-20,-40,-32,-35,-25,-33,-42][era]
            def boards(start,end,period):
                return np.linspace(start,end,round((end-start)/period),endpoint=False)
            seams=np.arange(start,start+length+64,period)
            if era==3:seams=boards(-40,138,.292)
            if era==5:
                seams=np.r_[boards(-35,route.gap0,.34),boards(route.gap1,135,.34)]
            if era==8:
                seams=np.r_[boards(-42.,length-18.,.31),np.arange(length-18.,length+8.,1.55)]
            contacts=seams-wheel
            contacts=contacts[(contacts>0)&(contacts<length-.05)]
            times=np.interp(contacts+route.offset,ARC,TIMES)
            for t in times:
                slow=1.-.63*max(.0,1-abs(t-136.8)/3.4)
                d=.095/slow
                pitch=[45,46,48,52,47,49,54,41,50][era]+rng.uniform(-3,3)+12*np.log2(slow)
                step=thunk(pitch,d,93.*slow,.013/slow,int(t*345+391))
                energy=[.031,.046,.075,.084,.031,.106,.032,.072,.085][era]
                if 139.91<t<144.01:energy*=.36
                if era in (0,1,4) and rng.random()<.65:continue
                amp=energy*min(1.,np.interp(t,TIMES,VELOCITY)/4.2)*rng.uniform(.61,1.28)
                place_real(bus,step,t,amp,pan=wheel*.31)
    # The steel chain's moving rollers have several metal body resonances.
    period=TAU*.357*(48/19)/48.
    lengths=np.arange(0.,CRANK_ARC[-1],period)
    cursors=np.interp(lengths,CRANK_ARC,TIMES)
    for j,t in enumerate(cursors):
        length=.030
        phase=np.arange(int(RATE*length),dtype=np.float64)/RATE
        base=1380+rng.uniform(-92,117)
        pin=(np.sin(TAU*phase*base)+.44*np.sin(TAU*phase*base*2.19)+.27*np.sin(TAU*phase*base*.37))
        pin*=np.exp(-phase/.0023)
        amp=.019*rng.uniform(.36,.99)*(1.65 if j%9==0 else 1.)
        if j%48 in (1,24):amp*=2.5
        if 10.8<=t<12.55 or 122.4<=t<124.8 or 247.2<=t<249.6:amp*=2.7
        if 134.64<=t<138.7:amp*=.07
        if 172.32<t<223.38:amp*=.097
        if t<4.5:amp*=.33
        amp*=min(1.,np.interp(t,TIMES,VELOCITY)/2.94)
        place_real(bus,fade(pin,.00021,.004),t,amp,.16)

def mechanical(bus):
    for t,g,p in [(5.48,.24,.18),(10.79,.31,-.36),(24.0,.21,.27),(37.86,.28,-.19),(60.07,.25,.30),
               (64.81,.23,-.16),(84.62,.21,-.08),(95.61,.45,.18),(120.08,.26,.27),(136.55,.34,.22)]:
        add(bus,bell(1471,2.064,round(211*t)),t,g,p)
    for t in [5.424,10.72,36.49,54.5,73.9,85.9,121.47,129.89]:
        add(bus,thunk(64,.27,180,.03,round(t*109)),t,.116,.12)
    # Creaking wheels, letter-scuff and what a passing lamp does to a microphone.
    for i,at in enumerate([4.8,14.4,19.5,24.,28.8,33.57,38.4,48.95,57.6,60.85,69.3,72.,79.21,84.,88.8,94.,103.2,110.38,114.52,117.6,132.2]):
        d=.63 if i%3 else .91;t=seconds(d)
        shape=np.exp(-((t-d*.64)/(.26*d))**2)
        pulse=noise(d,i+622,126,970)*shape
        tint=noise(d,i+489,689,3212)*shape
        sweeper=np.stack([(pulse+tint*.19)*np.cos(t/d*1.52),(pulse+tint*.19)*np.sin(t/d*1.52)],-1)
        amount=.077 if at in (38.4,72.,88.8,103.2,117.6) else .041
        add(bus,sweeper,at-d*.64,amount)
    for i,t in enumerate(np.arange(103.2,117.5,.6)):
        piece=thunk(76+i%3*3,.128,866,.037,210+i)
        add(bus,piece,t,.064 if i%2 else .147,.55*cos(i*.77))
    dc=seconds(14.4)
    freq=TAU*(36.71*dc+1.13*np.sin(1.23*dc))
    engine=.47*np.sin(freq)+.25*np.sin(freq*2.002)+.067*np.sin(freq*4.0)
    add(bus,fade(engine,.82,.58),103.2,.34)

def weather(bus):
    # Gentle surf, two independent near and far air bands.
    for start,end,amp in [(0.,14.5,.036),(13.8,24.6,.048),(37.7,57.8,.028),(56.8,72.6,.054),
                          (72,88.81,.148),(89.,103.2,.022),(117.3,148.7,.058)]:
        place_wind(bus,start,end-start,amp,round(start*968),(68,456),rise=1.2,release=1.085)
        place_wind(bus,start,end-start,.59*amp,round(start*634),(480,2400),rise=1.,release=1.18)
    for i,at in enumerate([.3,4.9,12.22,15.11,17.62,20.57,28.38,36.34,40.31,44.68,49.03,51.4,
                            54.8,58.7,61.3,63.2,65.8,68.9,71.46,73.5,76.77,78.6,83.85,85.22,117.8,121.5,
                            125.8,127.1,131.5,134.7,137.4,141.7,143.8]):
        d=2.86+sin(i)*.61
        intensity=.038 if at<71.4 else (.116 if at<88 else .056)
        place_wind(bus,at,d,intensity,i+238,(232,1560),.26*sin(i*1.4),.65*d,d*.36)
        place_wind(bus,at+.15,d-.41,intensity*.6,741+i,(1300,5560),.24*cos(i*2),.78*d,d*.3)
    # Dry bowing of wind against masonry; distant gulls answer over the water.
    for i,start in enumerate([16.92,18.15,20.44,42.3,46.7,51.8,52.33,60.6,65.24,66.91,120.33,123.08,131.95,138.,139.21,142.46,145.3]):
        d=.63+.2*cos(i*3)
        t=seconds(d)
        crest=.21+.036*sin(i)
        base=(680+121*sin(i*5)+440*np.exp(-((t-crest)*6)**2)+30*np.sin(t*46))
        a=TAU*np.cumsum(base)/RATE
        noiseBed=noise(d,2088+i,1123,5100)
        wheeze=(np.sin(a)+.26*np.sin(a*2.07)+.14*noiseBed)*np.sin(pi*t/d)**1.84
        add(bus,wheeze,start,.034 if i%2 else .044,.61*cos(i*2.48))
    d=17.2
    t=seconds(d)
    for i in range(2):
        wet=noise(d,77138+i,1800,10000)
        wet*=curve(t,[(0,0),(.43,.047),(3,.058),(6.61,.038),(8,.011),(11.5,.009),(12.29,.066),(15.92,.037),(17.2,0)])
        add(bus,wet,71.66,.71,-.84+1.68*i)
    for j,at in enumerate([73.913,77.85,81.603,84.618]):
        gain=[.51,.75,.31,.48][j]
        d=3.7-j*.14;t=seconds(d)
        body=noise(d,431+j,28,108)
        tail=noise(d,632+j,70,505)*.53+noise(d,757+j,660,2854)*.15
        y=body*np.exp(-t*1.08)+tail*np.exp(-t*1.93)
        add(bus,fade(y,.007,.81),at+.047,gain,.26*(-1)**j)
        add(bus,thunk(34,1.45,87,.34,5498+j),at,gain)
    # Water drops on the glass and the contact impulse when the wheel catches.
    for i in range(11):
        t=83.47+i*.047
        add(bus,thunk(47+i%4*4,.41,147+i*6,.042,716+i),t,.233*(1-i/15),.33*sin(i))
    place_wind(bus,83.6,1.46,.18,4556,(226,8532),.14,.07,1.09)
    add(bus,thunk(41,.63,158,.135,544),84.,.72)
    for j in range(3):
        at=79.30+.185*j
        add(bus,thunk(45-3*j,.286,383,.048,37+j),at,.51,.14*(j-1))

def design(bus):
    # A repeating natural resonance under the melody, tuned to the low D.
    for j,at in enumerate([.3,14.39,24.,38.4,57.63,72.04,79.2,84.,96.,103.21,117.6,127.2,136.8]):
        depth=[.116,.68,.48,.29,.43,.82,.48,.77,.37,.66,.81,.43,.83][j]
        t=seconds(3.24)
        phase=TAU*(36.708*t+.49*(1.-np.exp(-t/.092)))
        pulse=(np.sin(phase)+.28*np.sin(2*phase+.12))*np.exp(-1.6*t)
        add(bus,fade(pulse,.013,.44),at,depth)
    # The falling spring of the lamp and its tiny cold overtone.
    t=seconds(1.25)
    y=np.sin(TAU*(491.*t+145.*(1-np.exp(-t*3.17))))*np.exp(-t*4.7)
    add(bus,fade(y),84.91,.21,.27)
    for i in range(5):
        add(bus,thunk(85,.098,340,.013,32+i),85.25+i*.15,.124,.19)
    for i in range(14):
        at=91.38+i*.31
        f=hz([74,76,81,83,86,88,93][i%7])
        add(bus,bell(f,1.73,i+791),at,.095+.049*sin(i*2.19),.55*cos(i*.43))
    flare=signal_flare(4.62)
    add(bus,flare,132.16,.105)
    for i,note in enumerate([62,64,69,71,74,76,81,83,86,88,93]):
        add(bus,bell(hz(note),1.457,849+i),132.36+i*.36,.096,.35*sin(i*.67))
    # A felt, resonant Marconi horn as the lighthouse comes alive.
    t=seconds(6.38)
    rumble=(np.sin(TAU*73.416*t)+.2*np.sin(TAU*146.82*t)+.14*np.sin(TAU*221*t))
    add(bus,fade(rumble,.36,2.47),136.69,.16)

def flyby(bus,at,seconds_,direction,volume,pitch):
    # Sound of a moving source along a straight fly-by. The derivative of the
    # travel time gives the frequency bend, and the angular position drives pan.
    x=seconds(seconds_)
    local=x-seconds_*.5
    offset=local*direction*22.6
    distance=np.sqrt(offset*offset+5.81**2)
    lag=local-distance/343.
    pan=.89*offset/distance
    tone=.82*np.sin(TAU*pitch*lag)+.35*np.sin(TAU*pitch*2.005*lag)+.12*np.sin(TAU*pitch*4.02*lag)
    seed=round(at*100)
    wind=noise(seconds_,seed,103.,832.)+.31*noise(seconds_,seed+13,1560.,4500.)
    air=tone*.49+wind
    air*=np.sin(np.pi*x/seconds_)**1.37*(5.81/distance)**.72
    add(bus,np.stack([air*np.sqrt(1.-pan),air*np.sqrt(1.+pan)],1),at-seconds_*.5,volume)

def near_field(bus):
    for i,t in enumerate([40.86,41.39,43.16,43.67,46.22,48.41,50.74,52.96,54.57]):
        place_wind(bus,t,.34,.063,4401+i,(193,1803),.45*sin(i*1.59),.11,.23)
    # The long downstroke and the expanding air pocket underneath both wings.
    for t,g in [(79.78,.103),(80.26,.189),(80.92,.293),(82.91,.154),(83.33,.12)]:
        place_wind(bus,t-.19,.77,g,round(t*100),(53,1651),.41*sin(t*1.62),.26,.51)
        place_wind(bus,t,.5,g*.73,round(t*200),(660,5290),.45*cos(t*1.64),.12,.372)
    # A broad wash, followed by isolated drops on glass and lost wick pressure.
    flyby(bus,84.764,1.07,1,.195,59.)
    place_wind(bus,84.36,1.18,.116,218,(810,9361),.08,.41,.77)
    place_wind(bus,84.76,.53,.17,221,(2864.,7634.),.27,.021,.50)
    rng=np.random.default_rng(447)
    for j in range(109):
        t=rng.normal(84.819,.203)
        add(bus,thunk(rng.integers(68,99),.092,185.,.013,712314+j),t,rng.uniform(.006,.032),rng.uniform(-.88,.88))
    for j,t in enumerate([85.21,85.608,86.47,87.14,88.03]):
        f=[864,664,1731,1464,922][j]
        d=.151;x=seconds(d)
        drop=np.sin(TAU*(f*x+.31*(1.-np.exp(-x/.006))))*np.exp(-x*62.)
        add(bus,fade(drop,.0016,.022),t,.081,.31*cos(j*2.1))
    # Cross traffic and a low clock toll just as the emblem becomes legible.
    for i,(at,span,sign,level_) in enumerate([(104.65,1.64,-1,.063),(107.17,.91,1,.077),
            (109.43,1.34,-1,.096),(111.22,1.86,1,.078),(112.76,1.06,-1,.135),
            (114.74,.89,1,.075),(116.91,1.35,1,.09)]):
        flyby(bus,at,span,sign,level_,[73.41,110.,87.3,110.,130.8,97.99,110.][i])
    for index,f in enumerate([98.,146.83,195.99,291.33,394.,591.46]):
        x=seconds(4.02)
        value=np.sin(TAU*f*x)*np.exp(-x*(.96+.143*index))
        add(bus,fade(value,.027,.4),115.18,.27/(1.+.28*index),.166)
    place_wind(bus,117.23,.94,.12,2214,(272.,4915.),-.4,.36,.58)
    # A quiet strike on the stand. The last audible gesture belongs to the bell.
    add(bus,thunk(50,.43,180.,.041,1531),136.57,.15,.16)

from studio import add as place_real
def add(bus,x,at,level,pan=0.):
    # Only the original weather and cue score enter through this clock.
    # The contact and chain streams already measure the longer road.
    shift=0. if at<37.65 else 14.4 if at<56.79 else 55.2 if at<102.51 else 120.
    if 37.8<at<37.92:shift=0.
    place_real(bus,x,at+shift,level,pan)

def render():
    detail=blank()
    mechanical(detail)
    rolling(detail)
    space=blank()
    weather(space)
    design(space)
    near_field(space)
    from details import extras
    extras(detail,space,bell,thunk,place_real)
    detail+=ambience(detail,1.29,.22,4132)
    space+=ambience(space,3.71,.233,4197)
    sf.write(MIX/'detail.wav',detail,RATE,subtype='FLOAT')
    sf.write(MIX/'weather.wav',space,RATE,subtype='FLOAT')
    print('Effects:',round(level(detail[:,0]),3),round(level(space[:,1]),3))

if __name__=='__main__':render()
