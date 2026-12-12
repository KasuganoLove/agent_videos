"""An accordion-fold book. The living glyph and the tally share the crank angle."""
from panel import *
from bicycle import LAMP

INK='222927';PARCH='f6dcac';SKIN='eec484';RED='ad3823';PALE='fbecce';GREEN='2b9488';BLUE='3a7775';LEMON='f1aa37'

def tablet(m,x,y,w,h,c,z=.0,stroke=INK):
    # An asymmetrical brush rectangle with cropped corners.
    pts=[(-.5,-.36),(-.485,-.458),(-.38,-.5),(.36,-.49),(.472,-.423),(.5,-.31),
           (.498,.29),(.463,.453),(.37,.498),(-.314,.5),(-.49,.43)]
    region(m,[(x+u*w,y+v*h) for u,v in pts],c,z,stroke,min(w,h)*.043)
def mark(m,x,y,r,c,z=.04):
    dot(m,(x,y),r,r,INK,z)
    dot(m,(x,y),r*.78,r*.75,c,z+.015)
    if r>.032:dot(m,(x,y),r*.34,r*.37,INK,z+.028)
def glyph(m,x,y,w,id):
    with m.group(shift([x,y,0])@scale([w,w,1.])) as a:
        tablet(a,0,0,.94,.911,PALE)
        if id%4==0:
            tablet(a,.0,.13,.67,.39,RED,.029)
            for j in range(3):dot(a,(-.21+j*.21,.141),.057,.068,PARCH,.06)
            for j in range(2):line(a,[(-.287,-.13-j*.123),(.25,-.132-j*.12)],.041,INK,.049)
        elif id%4==1:
            mark(a,-.041,.003,.296,GREEN)
            for j in range(4):dot(a,(-.309+j*.186,.326),.05,.039,INK,.04)
            tablet(a,.289,-.174,.141,.31,RED,.068)
        elif id%4==2:
            tablet(a,.055,-.021,.539,.657,LEMON,.047)
            line(a,[(-.29,.274),(.227,.277),(.314,.017),(.006,-.185),(-.122,-.066),(-.03,.034)],
                 [.014,.043,.059,.044,.041,.013],INK,.081)
            mark(a,-.259,-.274,.083,RED,.06)
        else:
            for i in range(3):
                line(a,[(-.32+.261*i,-.066),(-.299+.261*i,.22),(-.157+.261*i,.235),(-.14+.261*i,-.116)],
                     [.031,.05,.043,.023],INK,.04)
            mark(a,-.237,-.266,.071,INK)
            line(a,[(-.119,-.247),(.233,-.247)],.054,RED,.042)
def face(m,x,y,size,z,r):
    with m.group(shift([x,y,z])@scale([size,size,1.])) as a:
        tablet(a,0.,0.,.944,.957,SKIN)
        mark(a,-.151,.063,.217,PALE)
        region(a,[(.15,.27),(.51,.27),(.653,-.136),(.319,-.089)],GREEN,.063,INK,.026)
        line(a,[(-.31,-.289),(-.044,-.221),(.41,-.258)],.021,INK,.092)
        for j in range(4):dot(a,(-.16+.101*j,-.32),.039,.062,PALE,.103)
        for j in range(6):
            p=vec(-.45+.15*j,.44,-.04)
            v=vec(-.33+j*.13,.37+.14*sin(j),0)
            a.bars(p,p+v,.078,INK,CUT,8,.014)
            a.bars(p+Z*.022,p+.91*v+Z*.022,.068,r.choice([GREEN,RED,BLUE]),CUT,8,.004)
        mark(a,-.47,-.16,.12,GREEN)
def rider(m,rig):
    with m.group(bone=rig.get('body')) as b:
        poly=[(-.956,1.371),(-.664,1.566),(-.32,1.603),(-.1,1.519),(-.066,1.823),(-.053,2.064),(.187,2.006),
            (.126,1.571),(.213,1.412),(.127,1.207),(-.184,1.058),(-.512,1.087),(-.787,1.315)]
        region(b,poly,PALE,.091,INK,.014)
        tablet(b,-.007,1.586,.329,.108,RED,.184)
        for j in range(5):dot(b,(-.133+.062*j,1.584),.023,.029,GREEN,.213)
        for j in range(11):
            k=j/10
            region(b,[(-.25,1.458),(-.57-.537*k,1.208+.129*k),(-.673-.511*k,1.314+.319*k)],GREEN if j%2 else RED,.127-j*.008,INK,.012)
    with m.group(bone=rig.get('head')) as a:
        tablet(a,.122,2.044,.481,.341,PALE,.121)
        for j in range(8):
            t=.1+j*.201
            v=vec(-.676*cos(t),.61*sin(t),0.)
            p=vec(-.088+.039*j,2.109,.064)
            n=norm(np.cross(v,Z))*.056
            a.poly([p,p+.75*v+n,p+v,p+.84*v-n],INK,PRINT)
            a.poly([p+Z*.021,p+.71*v+n*.78+Z*.021,p+v*.94+Z*.021,p+.81*v-n*.77+Z*.021],
                   [BLUE,RED,GREEN,GREEN,RED][j%5],PRINT)
            a.bars(p+Z*.026,p+.825*v+Z*.026,.006,PALE,CUT,6)
        tablet(a,.031,2.185,.491,.131,RED,.168)
        for j in range(4):mark(a,-.161+j*.122,2.19,.05,GREEN,.189)
        mark(a,-.106,1.99,.128,GREEN,.176)
        mark(a,-.102,1.79,.069,RED,.151)
        for j in range(3):line(a,[(-.144+.038*j,1.923),(-.147+.037*j,1.776)],.006,INK,.139+j*.004)
        # Stylised mouth sign: black hooked upper mandible, red throat, jade cap.
        region(a,[(.183,2.036),(.61,2.051),(1.111,1.971),(1.228,1.978),(1.295,1.899),
             (1.257,1.783),(1.196,1.853),(.926,1.776),(.731,1.619),(.526,1.632),(.324,1.771)],RED,.196,INK,.018)
        region(a,[(.266,2.036),(.719,2.042),(1.188,1.975),(1.228,1.902),(.988,1.88),(.628,1.936),(.287,1.915)],SKIN,.221,INK,.012)
        line(a,[(.344,1.889),(.476,1.718),(.713,1.695),(.924,1.829)],.021,PALE,.226)
        for j in range(5):dot(a,(.482+j*.081,1.831+.021*sin(1.8*j)),.022,.031,INK,.23)
        mark(a,.222,2.039,.127,PALE,.252)
        line(a,[(.07,2.058),(.158,2.155),(.348,2.178)],.014,INK,.286)
        for j in range(3):line(a,[(.099,.034*j+1.944),(.052,.034*j+1.91)],.009,INK,.234)
    with m.group(bone=rig.get(('wing',1))) as a:
        for i in range(7):
            t=i/6.
            petal(a,[(-.133,1.49),(-.398,1.36+.147*t),(-.74-.232*t,1.246+.42*t)],
                  [.012,.087,.006],[BLUE,GREEN,LEMON,RED][i%4],.294+.012*i,edge=INK)
        tablet(a,-.312,1.392,.445,.312,GREEN,.398)
        for j in range(4):mark(a,-.434+.083*j,1.41,.039,PALE,.439)
        line(a,[(-.49,1.296),(-.135,1.296)],.016,INK,.431)
    for side in [-1.,1.]:
        z=.433*side
        with m.group(bone=rig.get(('reach',side))) as a:
            line(a,[(-.116,1.405),(.04,1.286),(.342,1.152),(.449,1.153)],[.101,.079,.051,.037],INK,.336*side)
            line(a,[(-.116,1.405),(.04,1.286),(.342,1.152),(.449,1.153)],[.08,.064,.036,.019],SKIN,.361*side)
            mark(a,.271,1.17,.067,RED,.39*side)
        for name in ['upper','lower']:
            with m.group(bone=rig.get((name,side))) as a:
                a.bars([0,-.53,0],[0,.536,0],.031,INK,PRINT,9)
                a.bars([0,-.345,0],[0,.23,0],.032,RED,PRINT,9)
                a.bars([0,.123,0],[0,.211,0],.034,GREEN,PRINT,9)
        with m.group(bone=rig.get(('toe',side))) as a:
            region(a,[(-.054,.092),(.101,.049),(.184,.014),(.014,.012),(-.098,.062)],SKIN,0,INK,.009)
    with m.group(bone=rig.get('frame')) as a:glyph(a,-.761,.911,.293,3)
def make(world):
    m=world.solids;r=world.rng;route=world.route
    # Keep the harmonica folds in real depth. A taller screen a little
    # further from the road lets the reader follow the pedal tally.
    mag=1.59
    for i in range(-5,10):
        x=(i*4.137-.82)*mag
        tilt=.216*(-1 if i%2 else 1)
        with m.group(shift([x,1.26*(1.-mag),-1.86-6.91*(mag-1.)])@ry(tilt)@scale(mag)) as page:
            slab(page,0.,1.04,-.124,4.26,11.6,r.choice(['e0b478','f0ce9c','e1b982','e7be86']))
            for k in range(-2,3):
                glyph(page,k*.804,2.92,.732,k+i*4)
                glyph(page,k*.805,-.598,.684,k+i*3)
            for dy in [-.122,2.442,3.423]:
                slab(page,.0,dy,.01,4.23,.029,INK)
                slab(page,.0,dy+.073,.01,4.21,.065,RED)
            for sign in [-1,1]:
                line(page,[(sign*2.09,-1.2),(sign*2.09,3.6)],.026,INK)
            for j in [0,1]:
                if j==1:
                    with page.group(shift([1.166,.127,0])@scale(.869)) as a:
                        face(a,0.,1.4,.815,.14,r)
                        region(a,[(-.33,.88),(.11,.934),(.221,.337),(.356,.1),(-.31,.092),(-.517,.339)],r.choice([RED,GREEN]),.022,INK,.021)
                        line(a,[(-.27,.82),(-.68,.671),(-.753,1.09)],.051,INK,.037)
                        line(a,[(-.27,.82),(-.68,.671),(-.753,1.09)],.032,SKIN,.076)
                        line(a,[(-.38,.479),(.169,.43)],.04,PALE,.056)
                else:
                    glyph(page,-1.34,1.884,.611,i+3)
                    glyph(page,-1.34,1.14,.61,i)
                    glyph(page,-1.34,.43,.575,i*3+1)
            for k in range(21):
                t=k/21
                dot(page,(-.54+.646*sin(pi*t),.318+2.14*t),.022,.022,INK,.041)
    classic_road(m,route,'dfb87c',INK,RED)
    # Count complete turns using the same continuous crank integral as the feet.
    def tally(t,_):
        return shift(route.sample(route.distance(t))+vec(2.364,1.243,.037))@scale(1.23)
    with world.animated('tally',tally) as q:
        tablet(q,0.,.0,.541,1.24,PARCH,-.08)
        tablet(q,0.,.382,.427,.347,RED,-.029)
        mark(q,0.,.382,.125,GREEN,.01)
        line(q,[(-.173,.12),(.177,.12)],.008,INK)
    def symbol(i,bar):
        def travel(t,_):
            completed=max(0,int((pedal_phase(t)-pedal_phase(route.start))/TAU))%20
            show=completed//5 if bar else completed%5
            if show<=i:return shift([0,-222,0])
            dy=-.416+.126*(i if bar else completed//5)
            dx=0. if bar else (i-(show-1)*.5)*.098
            return tally(t,None)@shift([dx,dy,.028])
        return travel
    for i in range(4):
        with world.animated(('dot',i),symbol(i,False)) as q:dot(q,(0,0),.041,.041,INK)
        if i<3:
            with world.animated(('bar',i),symbol(i,True)) as q:slab(q,0.,0.,0.,.358,.073,INK)
