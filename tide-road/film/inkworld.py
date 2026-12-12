"""Wind through brushed silk and a pond in blank paper."""
from panel import *
from inkride import stroke

GRAY='6a6a6a';I='232323';S='5e5e5e';P='f9f9f9';W='fcfcfc'
def flying_ribbon(m,p,width,edge=I,flutter=0.):
    a=catmull(np.column_stack([p,width]),8)
    d=norm(np.cross(np.gradient(a[:,:3],axis=0),Z))
    h=np.maximum(.0001,a[:,3,None])
    u=np.linspace(0.,pi,len(a))[:,None]
    # Signed pressure twists the flat silk onto its narrow side at each turn.
    d=d*np.cos(u*2.48+.38)+Z*np.sin(u*2.48+.38)
    front=a[:,:3]+d*h;back=a[:,:3]-d*h
    m.grid(np.stack([front,back],1),P,PRINT)
    for x in (front,back):m.tube(x,.0056,edge,CUT,6)
    m.tube(mix(front,back,.21)+Z*.003,.0022,S,CUT,5)

def scroll_cloud(m,x,y,z,size,seed):
    r=random.Random(seed)
    with m.group(shift([x,y,z])@scale(size)) as g:
        coords=[]
        for i in range(5):
            v=vec(.34*i,.25+.2*sin(i*2.2),.0)
            radius=r.uniform(.166,.342)
            arc=np.linspace(.0,1.96*pi,36)
            q=radius*np.linspace(.41,1.,36)
            pts=v+np.stack([q*np.cos(arc),q*np.sin(arc),arc*0],1)
            g.tube(pts,np.linspace(.001,.009,36),'767676',CUT,5)
            coords.append(v+[0,-radius*.22,.0])
        coords.extend([[2,.13,0.],[2.77,.19,0.],[3.56,.32,0.]])
        for j in range(3):
            pts=np.array(coords)
            pts[:,1]-=.055*j
            stroke(g,pts,np.linspace(.007,.002,len(pts)),'818181')
def court_player(g,pose):
    # Musicians in floating robes. The small hooked nose and high hair are
    # unpainted outlines against a mass of black, as on a line drawing.
    region(g,[(-.13,1.1),(-.16,.793),(-.289,.41),(-.63,.209),(-1.106,.14),(-.73,-.123),(-.198,-.022),
              (.393,.184),(.251,.52),(.001,.806),(.017,1.1)],P,.02,I)
    for j in range(11):
        x=-.11+.03*j
        line(g,[(x,.704),(.011+j*.017,.391),(-.156+j*.02,.213),
             (-.35-j*.025,.112-.011*j),(-.886+j*.038,.106-.016*j)],
             [.001,.0027,.005,.0041,.001],I,.043+j*.0001)
    for up in [-1,1]:
        outline=[(-.047,.977),(-.248,.898),(-.392,.758),(-.456,.836),(-.524,.76),(-.626,.43),
                  (-.432,.32),(-.129,.49),(.018,.808)]
        with g.group(scale([up,1,1])) as sleeve:
            region(sleeve,outline,P,.064,I)
            for j in range(4):
                line(sleeve,[(-.122,.84-j*.037),(-.337,.618-j*.038),(-.479,.673-j*.064),(-.555,.5-j*.018)],
                     [.004,.002,.004,.002],I,.078)
    dot(g,(.071,1.144),.18,.197,I,.071,angle=-.41)
    dot(g,(.071,1.141),.17,.19,P,.081,angle=-.41)
    dot(g,(-.081,1.24),.192,.146,I,.09)
    dot(g,(-.188,1.351),.124,.129,I,.08)
    dot(g,(-.149,1.45),.105,.078,I,.083)
    line(g,[(.161,1.173),(.193,1.106),(.211,1.099),(.19,1.083)],.005,I,.117)
    for x in [.038,.149]:
        line(g,[(x,1.157),(x+.03,1.17),(x+.056,1.164)],.006,I,.122)
        line(g,[(x,1.137),(x+.031,1.131),(x+.047,1.142)],.005,I,.122)
    line(g,[(.112,1.036),(.156,1.033),(.178,1.042)],.006,I,.125)
    for j in range(7):
        dot(g,(-.059+.042*cos(j*TAU/7),1.329+.042*sin(j*TAU/7)),.026,.017,W,.113,angle=j*TAU/7)
    stroke(g,[[-.21,1.308,.113],[-.027,1.274,.113],[.117,1.415,.111]],.005,GRAY)
    for j in range(4):
        ring(g,-.067,1.115-j*.021,.025,.005,I,.116)
    with g.group(shift([.089,.536,.167])@rz(-.618+.15*pose)) as lute:
        dot(lute,(0.,.0),.152,.216,I)
        dot(lute,(0.,0.),.142,.205,W,.026)
        ring(lute,.0,-.044,.032,.008,I,.047)
        line(lute,[(0.,.153),(0.,.621),(.051,.676)],.019,I,.02)
        for j in range(4):line(lute,[(-.03+j*.02,-.136),(-.028+j*.019,.614)],.0024,I,.051)
        for j in range(3):line(lute,[(-.061,.563+.034*j),(.043,.563+.034*j)],.006,I,.046)
        dot(lute,(.02,.35),.057,.039,P,.067)
    for j in range(3):
        flying_ribbon(g,[[.16,.751,-.04],[-.324,.73,-.04],[-.658,1.14,-.14],
            [-1.36,1.141+.19*j,-.09],[-1.717,.53+j*.24,.09],[-2.61,.693+.36*j,.17]],[.016,.053,.056,.035,.093,.006])
    for j in range(2):
        flying_ribbon(g,[[-.12,.74,.15],[-.72,.36,.1],[-1.062,.49+j*.17,.13],[-1.234,.29+j*.12,.1],[-1.76,.31+j*.073,-.011]],
                     [.042,.061,.091,.023,.004])

def ink_line(world):
    r=world.rng;m=world.solids
    classic_road(m,world.route,W,'9d9d9d','bdbdbd')
    for j in range(27):
        x=r.uniform(-13.,56.)
        y=r.uniform(.07,5.1)
        scroll_cloud(m,x,y,r.uniform(-12.,-6.),r.uniform(.49,1.74),447+j)
    for i,x in enumerate([-8.,2.,10.1,15.56,24.14,33.,41.]):
        side=(-1 if i%3 else 1)
        def flight(t,age,x=x,i=i,s=side):
            v=age-3.6
            return shift([x+v*1.407,1.12+.29*sin(t*1.7+i)+.36*(i%2),-1.92-(i%3)*1.39])@rz(.12*cos(t*.63+i))@scale([s*1.36,1.36,1.36])
        with world.animated(('silk',i),flight) as q:court_player(q,i%3)
    for j in range(28):
        pos=vec(r.uniform(-21,57),r.uniform(.27,3.71),r.uniform(-11,-6.3))
        size=r.uniform(.23,.68)
        with m.group(shift(pos)@scale(size)@rz(.09*cos(j))) as a:
            for k in range(8):
                t=k*TAU/8
                dot(a,(.24*cos(t),.24*sin(t)),.187,.106,'585858',angle=t)
                dot(a,(.24*cos(t),.24*sin(t)),.171,.09,W,.016,t)
            ring(a,0,0,.129,.011,I,.026)
    world.airborne(23,1192,['525252','484848','919191'],.043)

def lotus(m,r):
    for i in range(7):
        x=r.uniform(-1.37,1.3);y=r.uniform(.616,2.8)
        a=r.uniform(-.531,.532)
        stroke(m,[[x-.26,-.4,0],[x-.137,.3,0],[x+.026*sin(x*7),y*.68,0],[x,y,0]],
               [.027,.021,.016,.008],I,43)
        if i in [2,5]:
            for k in range(-4,5):
                offset=k*.091
                with m.group(shift([x,y,.106+.011*k])@rz(-.365*k)) as b:
                    blade=.36+r.uniform(.0,.26)
                    brush(b,[[0,0,0],[0,.36*blade,0],[0,.74*blade,0],[.037,blade,0]],
                          [.016,.096,.072,.003],P,1,k,I)
            for u in range(14):dot(m,(x+r.uniform(-.18,.184),y+.075*cos(u)),.023,.018,I,.31)
        else:
            with m.group(shift([x,y,.091*i])@rz(a)) as b:
                w=r.uniform(.36,.79);shade=r.choice(['0a0a0a','4a4a4a','737373'])
                for k in range(6):
                    u=k*1.346
                    stroke(b,[[.0,-.09,0],[.52*w*cos(u),.07*sin(u),0],[w*cos(u),.181*sin(u),.02]],
                        [.086,.156,.045],shade,43)
                for j in range(5):
                    t=j*.63
                    stroke(b,[[.0,-.082,.171],[.42*w*cos(t),.053,.182],[w*cos(t),.107+.034*cos(j*4),.174]],
                         [.006,.004,.002],'b1b1b1')
def fish(m):
    brush(m,[[-.517,.116,0.],[-.24,.022,.0],[.039,0.,0],[.254,.031,.0]],
           [.013,.086,.17,.018],'636363',12,519,None,43)
    for s in [-1,1]:
        brush(m,[[-.394,.047,.0],[-.543,.117,.0],[-.68,.048+s*.207,0.]],
              [.007,.059,.002],I,4,230,None,43)
    dot(m,(.127,.077),.077,.069,I,.041)
    dot(m,(.127,.077),.063,.056,P,.052)
    dot(m,(.136,.112),.024,.021,I,.062)
    line(m,[(.184,.043),(.25,.051),(.33,.081)],[.008,.006,.001],I,.065)
def sparse(world):
    r=world.rng;m=world.solids
    ribbon(m,world.route,-21,45,-4.,4.,.0,.0,'fbfbfb',PRINT)
    for x in [-3.6,4.96,16.46,27.63,32.]:
        with m.group(shift([x,.0,-2.6])) as plant:lotus(plant,r)
    for j in range(24):
        x=r.uniform(-5,32);s=r.uniform(.3,2.5)
        line(m,[(x,-.028),(x+s*.4,.0),(x+s,.012)], [.002,.014,.001],GRAY,.0)
    for j in range(3):
        def move(t,age,j=j):
            x=world.route.distance(t)+[-2.216,2.35,2.71][j]
            return shift([x,.61+.096*sin(t*1.81+j)+.281*j,-1.36])@rz(.16*sin(t*2.+j))@scale(1.12 if j!=2 else .68)@scale([-1 if j else 1,1,1])
        with world.animated(('fish',j),move) as a:fish(a)
    for j in range(159):
        x=r.uniform(-5.,33.);z=r.uniform(-.16,.183)
        m.bars([x,.001,z],[x+r.uniform(.03,.92),.002,z-.005],r.uniform(.002,.011),r.choice(['181818','7d7d7d','cfcfcf']),CUT,5,.0001)
