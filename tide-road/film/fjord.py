"""The painted estuary. All the bridge posts, brush marks and bystanders
occupy a moving 3-D space. Wind bends the verticals in the material stage."""
from panel import *
from vestments import taper
from route import *

COAL='18242d';RED='ac4024';PINK='e29d63';EARTH='693421';PINE='0d363b'
def costume(m,rig):
    # The tyre follows the road exactly. Inside it, bent strokes pick up
    # the rhythm and changing direction of the river of colour in the sky.
    for x,key in [(-.649,'rw'),(.649,'fw')]:
        with m.group(bone=rig.get(key)) as a:
            for side in (-1,1):
                for i in range(3):
                    u=np.linspace(0,1,74)
                    angle=TAU*(u*.591+.333*i)
                    r=.294+.014*np.sin(6.61*angle+.647*i)+.016*np.cos(angle*3.)
                    path=np.stack([x+r*np.cos(angle),.357+r*np.sin(angle),u*.004+.034*side],-1)
                    a.tube(path,.0013+.0097*np.sin(u*pi)**.707,[PINK,'963b20','c86a27'][i],CUT,6)
                for i in range(7):
                    u=np.linspace(0.,1.,16)
                    angle=TAU*i/7.+.986*u+.103*np.sin(u*8.)
                    r=.038+u*.253
                    path=np.stack([x+r*np.cos(angle),.357+r*np.sin(angle),.078*side-.039*u*side],-1)
                    a.tube(path,.0019+.0076*np.sin(u*pi)**.831,'eea661' if i%2 else '46807a',CUT,6)
    with m.group(bone=rig.get('head')) as a:
        for j in range(8):
            x=.081-.041*j
            taper(a,[[.185,2.19,.033],[x,2.203+.045*j,.042],[-.211,2.244+.027*j,.016],
                 [-.39,2.07+.023*j,.107],[-.603-.024*j,2.205+.036*j,.114]],
                .049,[RED,COAL,'e5942d','e8ad77'][j%4])
        for s in [1,-1]:
            a.ring([.28,2.068,.192*s],.092,.013,COAL,FEATHER,seg=23)
            a.ring([.28,2.068,.194*s],.109,.008,RED,FEATHER,seg=24,arc=(-2.5,1.8))
    with m.group(bone=rig.get('body')) as b:
        for j in range(8):
            t=j/7.
            taper(b,[[-.065,1.423,.28],[-.281,1.401+.097*t,.357],[-.568,1.268+.185*t,.368],
               [-.944,1.375+.187*t,.307],[-1.146,1.284+.241*t,.214]],.031,
                [PINE,'2f4c4c','813526','cf7744'][j%4])

def figure(m,k):
    col=['1c3541','263037','23423f','191b2d'][k%4]
    m.loft([[-.083,-.011,0,.277,.151],[-.073,.414,.003,.224,.171],[.008,.683,0,.189,.16],
        [.026,1.067,0,.254,.152],[.014,1.236,0,.274,.159],[.009,1.36,0,.11,.09]],
        col,41,'y',17,4)
    for i in range(8):
        dx=-.15+.046*i
        stroke_color=['233937','334657','433e2d','71442e'][i%4]
        m.tube([[dx,1.273,.149],[dx+.097,1.02,.144],[dx-.07,.442,.146],[dx-.071,.039,.123]],
               [.009,.016,.011,.008],stroke_color,41,6,5)
    m.bars([.019,1.27,0],[.017,1.46,0],.078,PINK,41,9)
    m.loft([[.0,1.317,.027,.031,.038],[.027,1.381,0,.136,.124],
      [.012,1.56,0,.182,.135],[.002,1.726,0,.202,.142],[-.034,1.831,0,.11,.112],
      [-.041,1.852,0,.033,.043]],'e2ad72',41,'y',22,4)
    for s in [-1,1]:
        m.ball([.074*s,1.628,.125],[.054,.079,.021],'62402c',41,rz(.31*s),seg=14)
        m.ball([.074*s,1.629,.147],[.038,.057,.019],'f7d69a',41,seg=13)
        m.ball([.081*s,1.63,.165],[.019,.028,.01],COAL,41,seg=11)
        line(m,[(.014*s,1.731),(.062*s,1.778),(.154*s,1.721)],.012,'552b24',.119)
    m.ball([.014,1.552,.14],[.027,.043,.018],'af5838',41,seg=11)
    m.tube([[-.148,1.751,.0],[-.093,1.819,.0],[.027,1.844,.04],[.146,1.791,.0]],
        [.046,.071,.086,.051],COAL,41,7,3)

def scream(world):
    r=world.rng;m=world.solids;far=world.far;rail=world.route
    roadbed(m,rail,-61.,138.,'9f5736','3a312b',.61)
    cols=['8a503c','743c2e','bc783c','ab5b31','803921']
    for j in range(15):
        z=(j-7)*.207
        ribbon(m,rail,-42.,126.,z-.101,z+.099,.006,.006,cols[j%5],41,.33)
    for z in [-1.673,1.65]:
        stations=np.arange(-23.,84.,1.69)
        p=rail.side(stations,z)
        ht=.848 if z<0 else .124
        m.bars(p-UP*.36,p+UP*ht,.062,'492224',TIMBER,6)
        for y in ([.32,.627,.815] if z<0 else [.117]):
            m.bars(p[:-1]+UP*y,p[1:]+UP*y,.051,EARTH,TIMBER,6)
            m.bars(p[:-1]+UP*(y+.047),p[1:]+UP*(y+.047),.012,'dd9652',41,6)
    # A few dark, recognisably solid silhouettes on the other side of the fjord.
    for j in range(34):
        x=r.uniform(-71.,139.);z=r.uniform(-63.,-19.)
        h=r.uniform(2.71,9.)
        bluff(far,x,-5.,z,r.uniform(4.,19.),h,r.uniform(4.,7.),r.choice(['304649','182739','172331','26323b']),r,13,9,.3)
    for j in range(35):
        x=r.uniform(-40,92);z=r.uniform(-32,-12.)
        with far.group(shift([x,-3.978,z])@ry(r.random()*1.36)@scale(r.uniform(.46,1.22))) as ship:
            boatshell(ship,cream='92482e')
    for i,s in enumerate([-9.7,-5.63,6.,7.63,25.93,27.61,38.,40.2,48.56]):
        peak=162.01 if i in (4,5) else 158.4+s/6.
        pos=rail.point(s,-1.131)
        H=1.17 if i==4 else .964+.081*sin(i)
        def pose(t,_,p=pos,i=i,s=s,h=H):
            dist=rail.distance(t)-s
            angle=np.clip(.69*np.tanh(dist/3.9),-.62,.62)
            y=ease(-6.2,-1.,dist)
            return shift(p)@ry(angle)@rz(.12*sin(t*1.76+i)+.12*y)@scale(h)
        with world.animated(('watch',i),pose) as a:figure(a,i)
        def mouth(t,_,fn=pose,peak=peak):
            u=ease(peak-.44,peak+.04,t)
            return fn(t,0)@shift([.016,1.467,.142])@scale([1.,.14+u*.92,1.])
        with world.animated(('mouth',i),mouth) as a:
            a.ball([0,0,0],[.062,.089,.014],RED,41,seg=17)
            a.ball([0,0,.013],[.047,.082,.011],'27161b',41,seg=16)
        for sgn in [-1.,1.]:
            def hands(t,_,fn=pose,sign=sgn,peak=peak):
                u=ease(peak-.349,peak+.195,t)
                return fn(t,0)@pivot([.241*sign,1.137,.02],rz(-sign*(1.-u)*2.41))
            with world.animated(('hands',i,sgn),hands) as a:
                with a.group(scale([sgn,1.,1.])) as b:
                    b.tube([[.201,1.217,.0],[.362,1.087,.065],[.389,1.193,.115],[.241,1.471,.134]],
                           [.119,.09,.073,.044],COAL,CLOTH,11,3)
                    b.tube([[.252,1.432,.143],[.183,1.514,.126],[.201,1.699,.092]],[.052,.057,.031],PINK,41,8,4)
                    for k in range(3):b.bars([.154+k*.019,1.54,.158],[.153+k*.023,1.695+.011*k,.115],.008,EARTH,41,6)
