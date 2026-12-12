"""Jewel colours, gilt stems, a cusped arcade and a hand-embroidered riding coat."""
from panel import *
from vestments import vane,star,plume,plaque,collar
from bicycle import LAMP

INK='34212d'
PEARL='fff2cd'
GOLD='f2c25c'
RUBY='b42142'
GOLD_MAT=18;RED='b43130';CREAM='ead399';TIMBER2='5c382c';TURQ='0a7577'
JADE='144c46'
BLUE='214569'
PLUM='802947'
GREEN='488057'
TERRA='b05a40'
PINK='edad90'
PEACH='e6af72'

def rosette(m,x,y,z,r,col,petals=7):
    a=np.arange(petals)*TAU/petals
    for t in a:
        dot(m,(x+r*.51*cos(t),y+r*.51*sin(t)),r*.49,r*.24,col,z,t,depth=r*.113)
    dot(m,(x,y),r*.237,r*.237,GOLD,z+r*.124,depth=r*.073)

def costume(m,rig):
    with m.group(bone=rig.get('head')) as a:
        with a.group(shift([.123,2.236,0])@rz(-.093)) as turban:
            turban.ball([0,0,0],[.296,.166,.244],RUBY,CLOTH,seg=27)
            for i in range(7):
                with turban.group(shift([0,(i-3)*.029,0])@rz(.327 if i>3 else -.216)) as fold:
                    fold.ring([0,0,0],.216-.027*abs(i-3),.056,PLUM if i%2 else RUBY,CLOTH,'y',32,8)
                    fold.ring([0,.026,0],.265-.027*abs(i-3),.0062,GOLD,GOLD_MAT,'y',38,7)
            for i in range(3):
                plume(turban,[.129,.047,.067],[.243-i*.167,.431+.073*i,.164],.044,TURQ if i!=1 else PEARL,.058)
            plaque(turban,[.089,.046,.274],.081,GOLD,INK)
            plaque(turban,[.089,.046,.286],.058,TURQ,GOLD)
            star(turban,[.089,.046,.301],.037,PEARL,6)
            for i in range(13):
                t=i/12
                turban.ball([-.266+.316*t,.106-.083*sin(t*pi)-.05*t,.117+.136*sin(t*1.79)],.014,PEARL,MATTE,seg=8)
            for j in range(13):
                t=j/12;v=vec(-.179-.091*t,-.062-.251*t,.163)
                turban.ball(v,.015+.004*sin(t*4.),PEARL if j!=12 else GOLD,MATTE,seg=8)
        for i in [1,-1]:
            a.tube([[.092,2.088,.193*i],[.193,2.131,.215*i],[.295,2.129,.215*i]],[.002,.009,.003],INK,CUT,7,5)
            a.ring([.071,1.946,.167*i],.053,.009,GOLD,GOLD_MAT,seg=19,sides=6)
            a.ball([.071,1.871,.167*i],[.015,.029,.012],RUBY,GOLD_MAT,seg=11)
    with m.group(bone=rig.get('body')) as a:
        a.loft([[-.696,1.196,0,.108,.156],[-.526,1.289,0,.243,.314],
          [-.273,1.315,0,.31,.311],[-.069,1.356,0,.276,.269],[.117,1.409,0,.211,.177]],
          TURQ,CLOTH,seg=31,curve=5)
        collar(a,1.598,.213,.097,BLUE,GOLD)
        for j in range(3):
            for i in range(29):
                t=i/28.
                a.ball([-.113+.351*t,1.592-.16*sin(.81*pi*t)-.029*j,.092+.15*sin(2.83*t)],.011,PEARL,MATTE,seg=8)
        plaque(a,[.118,1.382,.31],.056,PLUM,GOLD)
        for side in [-1.,1.]:
            with a.group(scale([1,1,side])) as q:
                for j in range(10):
                    f=j/10
                    vane(q,[-.144,1.447,.29+j*.004],[-.631-f*.497,1.149+f*.483,.316+j*.004],
                         .063,[TURQ,BLUE,JADE][j%3],GOLD)
                    plaque(q,[-.541-f*.451,1.205+f*.371,.349+j*.005],.028,BLUE,GOLD)
                q.ball([-.216,1.38,.351],[.261,.178,.033],RUBY,CLOTH,rz(-.091),seg=21)
                for k in range(6):
                    rosette(q,-.216+.193*cos(k*TAU/6),1.372+.134*sin(k*TAU/6),.388,.035,PEARL,5)
                rosette(q,-.217,1.382,.396,.098,GOLD,10)
                plaque(q,[-.216,1.382,.419],.051,TURQ,GOLD)
    for side in [-1,1]:
        with m.group(bone=rig.get(('reach',side))) as a:
            a.loft([[-.119,1.436,.223*side,.096,.064],[.032,1.334,.286*side,.133,.112],
                [.138,1.237,.313*side,.096,.074],[.31,1.196,.317*side,.049,.054]],RUBY,CLOTH,seg=17,curve=4)
            a.ring([.313,1.189,.317*side],.053,.012,GOLD,GOLD_MAT,'x',19,6)
    with m.group(bone=rig.get('frame')) as a:
        a.box([-.731,.911,0],[.307,.216,.21],RUBY,PRINT)
        for j in range(3):
            a.box([-.843+.101*j,.911,.11],[.016,.228,.019],GOLD,CUT)
        plaque(a,[-.747,.918,.144],.049,BLUE,GOLD)
    with m.group(bone=rig.get('lamp')) as a:
        a.ring(LAMP,.139,.015,GOLD,GOLD_MAT,seg=27)
        a.ball([.709,1.124,0],[.062,.087,.062],TURQ,ENAMEL,seg=14)
        a.ball([.709,1.202,0],.018,GOLD,GOLD_MAT,seg=9)

def column(m):
    m.bars([0,-3,0],[0,4.44,0],.232,'e9ad76',ROCK,13,.147)
    for y,radius,h,c in [(.019,.329,.22,TURQ),(.262,.296,.141,PEACH),(.394,.261,.081,PLUM),
           (.464,.236,.072,GOLD),(2.79,.209,.063,RED),(3.423,.241,.108,TURQ),(3.53,.281,.062,GOLD),(3.65,.366,.117,PLUM)]:
        m.bars([0,y,0],[0,y+h,0],radius,c,PRINT,15)
        m.ring([0,y,0],radius,.013,GOLD,GOLD_MAT,'y',16,5)
    for x in [-.16,-.1,.0,.10,.16]:line(m,[(x,.486),(x*.71,3.393)],.007,'aa5240',.167)
    for j in range(8):rosette(m,0,.71+.288*j,.224,.091,TURQ if j%2 else RUBY,6)
def cusped(m):
    x=np.linspace(-1,1,133)
    h=np.sqrt(np.maximum(.0,1.-x*x))
    y=2.78+1.63*h**1.37+.133*np.sin(np.linspace(0.,11*pi,len(x)))**2-.326*np.abs(x)**.31
    pts=np.stack([x*2.37,y,x*0],-1)
    for z,c in [(0,'d7835d'),(-.4,'914338')]:
        low=pts+Z*z;high=low.copy();high[:,1]=5.028
        m.grid(np.stack([low,high],1),c,PRINT)
        m.tube(pts+Z*(z+.038),.064,JADE,CUT,6)
        m.tube(pts+Z*(z+.071)+UP*.037,.018,GOLD,CUT,6)
        m.tube(pts+Z*(z+.067)+UP*.178,.022,PEARL,CUT,6)
    m.grid(np.stack([pts,pts-.4*Z],1),'844033',PRINT)
    for sign in [-1.,1.]:
        for i in range(7):
            x=sign*(1.21+i*.143)
            rosette(m,x,4.45+.203*sin(3*x),.071,.097,PEARL,6)
    slab(m,0,5.002,.03,4.78,.226,JADE)
    for j in range(-7,8):rosette(m,j*.316,5.0,.063,.081,GOLD,5)

def noble(m,c,headdress,var,world,s,x,placement):
    region(m,[(-.138,1.),(-.212,.932),(-.168,.679),(-.308,.153),(-.113,.063),(.31,.124),(.19,.63),
              (.138,.818),(.211,.958),(.043,1.047)],c,0.,INK,.009)
    for j in range(5):
        line(m,[(.051*j-.112,.669),(.08*j-.137,.41),(.126*j-.253,.164)],.004,GOLD,.019)
    line(m,[(-.158,.616),(.03,.598),(.18,.605)],.034,GOLD,.027)
    line(m,[(-.267,.184),(-.079,.138),(.074,.137),(.27,.172)],.009,GOLD,.023)
    for j in range(7):
        dot(m,(-.226+.075*j,.207+.037*abs(3-j)),.009,.018,CREAM,.045,.426*(j-3))
    line(m,[(-.146,.954),(.012,.873),(.132,.947)],.01,GOLD,.047)
    for j in range(9):
        u=j/8
        dot(m,(-.142+.291*u,1.-.152*sin(u*pi)),.012,.012,PEARL,.052)
    skin=[PEACH,'d59569','e1ac83','bd7842'][var]
    def turn(t,age):
        distance=world.route.distance(t)
        dx=(distance-x)*s
        # The heads painted in profile lean towards the traveller. A frontal
        # spectator shares the same sight line from the opposite arcade.
        yaw=(.11 if var!=2 else -.29)+.44*np.tanh(dx*.65)
        return placement@pivot([0.,1.036,.0],rz(-.235*np.exp(-dx**2*.43))@ry(yaw))
    with world.animated(('noble',x),turn) as g:
        dot(g,(.0,1.176),.156,.201,INK,.003)
        dot(g,(.003,1.178),.149,.194,skin,.021)
        region(g,[(-.096,1.267),(-.126,1.077),(-.069,1.074),(-.021,1.21),(.012,1.294)],INK,.046)
        if var!=2:
            region(g,[(.121,1.213),(.203,1.127),(.117,1.115)],skin,.038,INK,.003)
        else:line(g,[(.032,1.192),(.06,1.131),(.017,1.117)],.006,INK,.041)
        if var!=1:
            region(g,[(.012,1.073),(.122,1.068),(.15,1.045),(.128,.934+.069*(var==2)),(.02,.969),(-.097,1.127),
                 (-.073,1.166)],INK,.051)
            for j in range(3):
                line(g,[(-.047+.052*j,1.092),(.074+.019*j,1.004)],[.002,.0008],PEACH,.074)
        else:
            dot(g,(-.097,1.148),.034,.046,skin,.066)
            ring(g,-.091,1.089,.031,.007,GOLD,.102)
        for eye in ([.078] if var!=2 else [-.046,.09]):
            dot(g,(eye,1.185),.036,.015,PEARL,.073)
            dot(g,(eye+.009,1.184),.013,.016,INK,.087)
            line(g,[(eye-.052,1.218),(eye-.014,1.228),(eye+.044,1.22)],[.002,.009,.002],INK,.092)
            line(g,[(eye-.043,1.185),(eye-.004,1.2),(eye+.041,1.19)],.005,INK,.095)
        lip=.026 if var==2 else .118
        line(g,[(lip-.028,1.086),(lip+.018,1.082),(lip+.032,1.089)],.007,RUBY,.082)
        dot(g,(.0,1.356),.203,.116,headdress,.03,.077)
        for j in range(3):
            line(g,[(-.174,1.316+.024*j),(-.067,1.334+.023*j),(.16,1.395+.024*j)],.007,GOLD,.062)
        dot(g,(.142,1.383),.031,.039,PEARL,.068)
        if var in (1,2):
            petal(g,[(.156,1.406),(.159,1.522),(.038,1.621)],[.008,.041,.001],
               TURQ if var==2 else GOLD,.097,edge=INK)
            dot(g,(.142,1.392),.019,.024,RUBY,.105)
    line(m,[(-.099,.932),(-.026,.726),(.264,.815),(.354,.934)],[.079,.068,.052,.026],PEACH,.074)
    line(m,[(-.08,.948),(-.014,.732),(.219,.806)],[.083,.081,.062],c,.115)
    line(m,[(.194,.769),(.217,.846)],.013,GOLD,.128)
    if var==2:
        # A minute version of the wheel appears in the courtier's hand.
        ring(m,.37,1.054,.117,.017,JADE,.143)
        ring(m,.37,1.054,.104,.005,GOLD,.168)
        for k in range(8):
            a=k*TAU/8
            line(m,[(.37,1.054),(.37+.118*cos(a),1.054+.118*sin(a))],.005,INK,.15)
    elif var==1:
        for j in range(8):
            a=(j-3.5)*.213
            petal(m,[(.353,.926),(.353+.235*sin(a),.926+.235*cos(a)),(.353+.296*sin(a),.926+.296*cos(a))],
                  [.006,.034,.001],JADE if j%2 else TURQ,.143+.001*j,edge=GOLD)
    else:rosette(m,.369,.982,.145,.092,PEARL if var==3 else RUBY,7)
def cypress(m,h):
    m.bars([0.,-.7,0],[0.,h*.6,0],.071,TIMBER2,TIMBER,7)
    m.loft([[0.,.29,0,.24,.11],[0.,.76,.0,.542,.214],[0.,h*.52,.0,.38,.184],
            [0.,h*.85,.0,.164,.071],[0.,h,.0,.006,.017]],JADE,PRINT,'y',18,5)
    for k in range(47):
        u=.31+k*(h-.45)/47
        x=.427*(1.-u/h)**.6*cos(k*2.43)
        dot(m,(x,u),.041,.083,'7ca053',.24,.63*sin(k))
def make(world):
    m=world.solids;r=world.rng;rail=world.route
    roadbed(m,rail,-29,98,'d9ae7a','7c402a',.61)
    ribbon(m,rail,-24,91,-1.87,1.87,.003,.003,'b05446',PRINT)
    for sign in [-1.,1.]:
        for j,c in enumerate([GOLD,'134f51','fcdeb1',GOLD,'385d50']):
            ribbon(m,rail,-24,91,sign*(1.48+.075*j),sign*(1.53+.075*j),.008,.008,c,PRINT)
    # Geometric carpet runs uninterrupted beneath the tyre anchors.
    for j in range(-21,114):
        s=j*.538
        for y in (-1.,1.):
            p=rail.side(s,.916*y,.012)
            with m.group(shift(p)@rx(pi*.5)) as tile:rosette(tile,0,0,0.,.159,'e7ab68',7)
    for j in range(-5,18):
        x=j*4.74-1.61
        with m.group(shift([x,-.15,-3.56])) as pillar:column(pillar)
        with m.group(shift([x+2.37,-.15,-3.56])) as span:cusped(span)
        col=r.choice([TURQ,RUBY,PLUM])
        slab(m,x+2.37,.377,-3.81,4.74,.98,JADE)
        for k in range(11):
            with m.group(shift([x+k*.387+.466,.372,-3.64])) as flower:
                rosette(flower,0,0,.013,.164,PEARL,9)
                ring(flower,0,0,.198,.014,GOLD,.032)
        for i in [0,1]:
            p=vec(x+.914+i*2.73,.74,-3.78)
            s=1 if i==0 else -1
            place=shift(p)@scale([s*1.24,1.24,1.])
            with m.group(place) as guest:
                noble(guest,r.choice([PLUM,BLUE,JADE,'dc9732']),r.choice([RUBY,PEARL,PEACH]),(j+2*i)%4,world,s,p[0],place)
        with m.group(shift([x+2.37,-.15,-7.41])) as tree:cypress(tree,r.uniform(3.54,5.4))
        # Reflection of the gallery in an inset pool.
        with m.group(shift([x+2.37,-.12,-2.96])) as quay:
            quay.box([0.,.0,0],[4.76,.14,1.56],'326967',PRINT)
            for u in [-1.41,-.47,.47,1.41]:
                with quay.group(shift([u,.03,.2])@scale([.51,.51,.51])) as v:
                    v.bars([0,.03,0],[0,.86,0],.033,'5d774c',PRINT,8)
                    rosette(v,.0,.886,.012,.164,r.choice([RUBY,GOLD,PEARL]),8)
    far=world.far
    for j in range(27):
        x=j*4.-18.
        h=r.uniform(2.9,6.1)
        with far.group(shift([x,-1.,-15.+r.uniform(-3,3)])) as palace:
            palace.box([.0,.5*h,0],[5.,h,2.8],'c07958',PRINT)
            palace.loft([[0,h,.0,1.54,1.54],[0,h+.712,0.,1.83,1.83],
                        [0,h+1.682,0.,1.071,1.071],[0,h+2.364,0.,.021,.021]],
                    r.choice(['8fa785',TURQ,CREAM]),MATTE,'y',27,4)
            palace.bars([0,h+2.32,0],[0,h+3.,0],.066,GOLD,GOLD_MAT,8,.011)
            for row in range(2):
                y=h-.89-1.41*row
                for k in range(7):
                    xx=-2.+k*.64
                    palace.box([xx,y,1.411],[.31,.677,.018],JADE,PRINT)
                    dot(palace,(xx,y+.331),.155,.218,JADE,1.423)
                    line(palace,[(xx-.173,y+.248),(xx,y+.583),(xx+.174,y+.248)],.01,GOLD,1.449)
                    slab(palace,xx,y-.364,1.423,.41,.04,PEARL)
                    if (j+k)%4==0:
                        dot(palace,(xx,y+.159),.073,.086,CREAM,1.467)
                        dot(palace,(xx,y+.211),.081,.04,RUBY,1.473)
                        region(palace,[(xx-.118,y-.32),(xx-.069,y+.071),(xx+.062,y+.104),(xx+.113,y-.32)],
                                PEACH if k%2 else GOLD,1.473)
                slab(palace,0,y-.52,1.44,4.997,.054,CREAM)
    world.airborne(23,788,['edbf6a','ffc476','c43546'],.054)
