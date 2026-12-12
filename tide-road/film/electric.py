"""The same cut-out profile climbs the stair wall, then drives the CRT.
The display face, X/Y deflection system, moving knobs and operator's hand
are all evaluated from the timeline. No feedback from a previous frame."""
from panel import *
from vestments import taper
from bicycle import LAMP

INK='0f111b'
CHALK='ece2bd'
DARKGRAY='4b4744'

def silhouette(m,rig):
    with m.group(bone=rig.get('head')) as a:
        for i in [-1.,1.]:
            taper(a,[[.12,2.178,.06*i],[-.018,2.247,.0],[-.17,2.418+i*.029,.11*i]],.066,INK)
        a.tube([[.364,2.084,.0],[.79,2.023,.0],[1.345,1.92,.0],[1.409,1.819,.0]],
               [.039,.031,.021,.004],INK,MATTE,7,5)
    with m.group(bone=rig.get('body')) as a:
        line(a,[(.055,1.573),(-.186,1.694),(-.471,1.903)],[.13,.084,.004],INK,.081)
        region(a,[(.013,1.53),(-.466,1.897),(-.33,1.56),(-.61,1.48),(-.917,1.482),
              (-1.22,1.26),(-1.565,1.281),(-1.447,1.113),(-1.183,1.013),
              (-1.336,.885),(-.942,.99),(-.68,1.006),(-.344,1.279)],INK,-.011)
    with m.group(bone=rig.get('frame')) as a:
        a.bars([-.724,.363,.063],[-.721,.91,.074],.019,INK,MATTE,8)
    with m.group(bone=rig.get('lamp')) as a:
        a.ring([.707,1.143,0],.066,.009,INK,seg=24,sides=5)

def stairwell(world):
    m=world.solids
    r=world.rng
    slope=.262
    def up(x):return slope*x
    # Oblique rafters and lancet windows throw long diagonal light fans across a wall.
    slab(m,18,4.,-.69,96.,36.,'989177')
    for j in range(-3,12):
        x=j*7.24;y=up(x)
        p=[(x-3.173,y-.3),(x+1.62,y+3.18),(x+1.73,y+4.07),
           (x+2.423,y+4.68),(x+3.39,y+4.066),(x+3.47,y+2.917),(x-1.21,y-.46)]
        region(m,p,CHALK,-.613)
        line(m,[(x-2.36,y-.293),(x+2.46,y+3.017),(x+2.46,y+4.73)],.066,DARKGRAY,-.592,0)
        line(m,[(x-.35,y+1.777),(x+1.33,y+1.492)],.053,DARKGRAY,-.566,0)
        for i in range(3):
            dx=x+3.2+.32*i
            line(m,[(dx,y+4.28),(dx+.81,y+1.28),(dx+1.657,y+1.536)],[.006,.068,.018],DARKGRAY,-.56,1)
    for j in range(-31,109):
        x=j*.543;y=up(x)
        slab(m,x+.043,y-.661,-.381,.556,1.114,'201d23')
        slab(m,x+.043,y-.142,-.357,.633,.044,'40383a')
        if j%4==1:
            p=vec(x,y,-.287)
            m.bars(p-UP*.27,p+UP*.706,.023,'484242',CUT,6,.044)
            m.ball(p+UP*.73,.067,'484242',CUT,seg=10)
    line(m,[(-15,up(-15)+.674),(57,up(57)+.674)],.059,'4a4646',-.316,0)
    line(m,[(-15,up(-15)-.087),(57,up(57)-.087)],.031,'191a1d',-.306,0)
    ribbon(m,world.route,-12.,60,-.1,.04,.0,.0,INK,PRINT)
    for i in range(26):
        x=r.uniform(-7,53)
        line(m,[(x,up(x)+r.uniform(.4,3.01)),(x+.063,up(x)+1.886),(x-.074,up(x)+1.407)],
             [.0012,.005,.001],'625c57',-.564,0)

def dial(m,r):
    m.bars([0,0,-.02],[0,0,.09],r,'2e3b40',METAL,42,r*.96)
    m.bars([0,0,.09],[0,0,.157],r*.817,'64757a',METAL,40,r*.702)
    m.bars([0,0,.159],[0,0,.183],r*.691,'334e56',ENAMEL,44)
    for k in range(27):
        a=k*TAU/27;d=vec(cos(a),sin(a),0)
        m.bars(r*.916*d+[0,0,.03],r*.754*d+[0,0,.144],r*.027,'829497',METAL,6)
    m.box([0,r*.42,.188],[r*.063,r*.467,.011],'dfdeaf',GLOW,aux=.64)

def operator(m):
    # Thumb and index approach the ridged brass rim from opposite sides.
    skin='ce8d60';light='f5bf8d';crease='9b5f41'
    m.loft([[.074,-.028,.32,.067,.064],[.224,.017,.286,.277,.114],
        [.533,.0,.236,.368,.155],[.803,-.051,.183,.248,.147],[1.15,-.077,.156,.191,.127]],
        skin,FEATHER,'x',23,4)
    for j in [3,2,1,0]:
        x=.509-j*.042
        y=.234-j*.116
        z=.263+j*.018
        uv=[(x+.019,y,z),(.336,y+.079,z+.049),(.182,y+.051+.023*j,z+.071)]
        if j==0:uv+=[(-.018,.331,.264),(-.147,.267,.166),(-.134,.228,.112)]
        else:uv+=[(.189-.035*j,y-.012,z+.031),(.241-.006*j,y-.074,z-.035)]
        m.tube(uv,[.084,.077,.067]+([.069,.065,.044] if j==0 else [.064,.051]),light if j==0 else skin,FEATHER,13,5)
        m.ball(uv[-1],.05,light,FEATHER,seg=13)
        m.tube([[.359,y+.018,z+.126],[.358,y+.038,z+.121],[.327,y+.056,z+.115]],.0039,crease,MATTE,5)
    path=[[.56,-.184,.359],[.302,-.289,.41],[.082,-.29,.398],[-.112,-.174,.279],[-.146,-.122,.201]]
    m.tube(path,[.156,.114,.098,.084,.066],light,FEATHER,17,4)
    m.ball(path[-1],.067,light,FEATHER,seg=13)
    m.ball([-.093,-.155,.342],[.053,.076,.018],'f3c49e',FEATHER,rz(-.876),seg=11)
    m.bars([.823,-.053,.189],[1.141,-.04,.171],.274,'d1c6aa',CLOTH,18)
    m.bars([.918,-.045,.174],[2.079,-.153,.138],.317,'475068',CLOTH,19,.394)
    m.ball([.892,-.162,.444],.038,'c7ae89',GOLD,seg=13)
def hardware(world):
    # Screen-space placement uses actual cylindrical knobs and a moving 3D hand.
    def adjust(t,a):
        kick=ease(4.32,4.82,a)*(1.-ease(5.18,5.48,a))
        return -.634+kick*1.315
    def relative(t,a):
        return shift(world.route.sample(world.route.distance(t))+[2.204,1.201,.66])
    def twist(t,a):
        return relative(t,a)@rz(adjust(t,a))
    with world.animated('XY adjust',twist) as m:dial(m,.333)
    def hand(t,a):
        open_=1.-ease(3.21,4.21,a)*(1.-ease(5.51,6.48,a))
        return relative(t,a)@shift([2.74*open_,-.923*open_,.013])@rz((adjust(t,a)+.34)*.53)
    with world.animated('operator',hand) as m:operator(m)
    for j,y in enumerate([.328,2.092]):
        def other(t,a,y=y):
            return relative(t,a)@shift([-.013,y-1.202,.0])@rz(.49 if y<1. else -.195)
        with world.animated(('trim',j),other) as m:dial(m,.182)
    m=world.effects
    # Two vertices per sample of the oscilloscope beam. Their positions are
    # evaluated from phase and input frequency at projection time.
    n=1441
    stroke=np.repeat(np.arange(n)*TAU/(n-1),2)
    v=np.zeros((2*n,3));v[:,0]=stroke;v[:,1]=np.tile([1.,-1.],n)
    m.add(v,grid_indices(n,2),'83ffb8',56,n=np.tile(Z,(2*n,1)))
def make(world):
    if world.route.era==18:stairwell(world)
    else:hardware(world)
