"""A theatre of pierced hide. Every pinhole is cut out of the shadow mesh."""
from panel import *
from bicycle import LAMP

DYE='251215';EDGE='180f12';ROSE='7c2217';BROWN='472018';GOLD='bc6121';LIGHT='ffbf59'
def ellipse(x,y,w,h,n=19):
    a=np.arange(n)*TAU/n
    return np.stack([x+np.cos(a)*w,y+np.sin(a)*h],1)
def hide(m,p,holes=(),c=DYE,z=.0,thin=.012):
    loops=[np.array(p)]+[ellipse(x,y,d,d,10) for x,y,d in holes]
    vertices=np.concatenate(loops)
    ends=np.cumsum([len(a) for a in loops],dtype=np.uint32)
    index=mapbox_earcut.triangulate_float32(vertices.astype('float32'),ends)
    top=np.column_stack([vertices,np.zeros(len(vertices))+z])
    m.add(top,index,c,41,flat=True)
    # The openings are never approximated by yellow dots. Their projected
    # position and shadows are determined by the lamp and layer separation.
    if thin>0.:
        m.add(top-Z*thin,index,EDGE,41,flat=True)
        for a in loops:
            v=np.column_stack([a,np.zeros(len(a))+z])
            m.grid(np.stack([v,v-Z*thin]),EDGE,41,wrap=True,flat=True)
def punch(x,y,r,n,size,offset=0.,ry=None):
    return [(x+r*cos(a+offset),y+(ry or r)*sin(a+offset),size) for a in np.arange(n)*TAU/n]
def rivet(m,x,y,r,z=.0):
    dot(m,(x,y),r,r,GOLD,z)
    dot(m,(x,y),r*.65,r*.65,EDGE,z+.011)
    dot(m,(x,y),r*.231,r*.231,LIGHT,z+.023)
def flex(m,x,y,k):
    for side in [-1.,1.]:
        with m.group(shift([x,y,.0])@scale([side*k,k,1.])) as a:
            for j in range(6):
                t=np.linspace(.0,1.,14)
                p=np.stack([.081*j+.29*t*t,.01+.15*j-.094*np.sin(t*pi)+.39*t**2.66,t*0],-1)
                a.tube(p,np.linspace(.034,.002,len(p)),DYE,CUT,6)
def blossom(m,x,y,r,z,seed=0):
    a=np.linspace(0.,TAU,89,endpoint=False)
    rr=r*(.78+.21*np.cos(8*a+seed))
    hide(m,np.stack([x+rr*np.cos(a),y+rr*np.sin(a)],1),punch(x,y,r*.53,16,r*.064),ROSE,z,.006)
    ring(m,x,y,r*.393,.009,DYE,z+.012)
    rivet(m,x,y,r*.24,z+.022)
def puppet(m,rig):
    with m.group(bone=rig.get('body')) as b:
        hide(b,[(-1.11,1.463),(-.84,1.42),(-.67,1.561),(-.437,1.631),(-.176,1.561),(-.081,1.477),
            (-.047,1.753),(-.166,1.925),(-.056,2.088),(.181,2.147),(.254,1.98),(.113,1.73),
            (.187,1.536),(.146,1.281),(-.101,1.168),(-.327,1.077),(-.52,1.131),(-.722,1.304)],
            punch(-.34,1.351,.221,21,.016,ry=.173)+punch(-.34,1.351,.124,13,.013)+
            [(.026+.024*sin(j),1.66+j*.051,.013) for j in range(6)],DYE,.029)
        for j in range(3):
            line(b,[(-.12,1.63-.051*j),(.023,1.56-.051*j),(.19,1.61-.051*j)],[.011,.02,.011],GOLD if j==1 else ROSE,.05)
        line(b,[(-.446,1.102),(-.31,1.063),(-.266,.631),(-.478,-.337),(-.882,-3.)],[.017,.024,.023,.032,.024],DYE,-.08,0)
        line(b,[(-.46,1.131),(-.108,1.25),(.061,1.63),(.116,2.34)],.01,EDGE,-.06,0)
        blossom(b,-.314,1.358,.158,.112)
    with m.group(bone=rig.get('head')) as a:
        hide(a,[(-.159,1.93),(-.134,2.124),(-.046,2.281),(.206,2.296),(.335,2.188),
                 (.402,2.042),(.327,1.941),(.144,1.861),(.006,1.937)],
             punch(.124,2.116,.187,16,.012,ry=.142)+[(.237,2.061,.058)],DYE,.144)
        hide(a,[(.31,2.051),(.487,2.126),(1.198,1.957),(1.35,1.936),(1.351,1.843),(1.29,1.777),
                (1.272,1.883),(1.,1.836),(.771,1.65),(.573,1.661),(.381,1.842),(.275,1.931)],
             [(.458+.058*j,1.922-.061*cos(.63*j)-.013*j,.012) for j in range(10)]+
             [(.492+.05*j,1.772-.028*sin(.64*j),.014) for j in range(8)],DYE,.171)
        line(a,[(.339,1.974),(.653,1.956),(1.27,1.923)],.012,GOLD,.195)
        line(a,[(.411,1.856),(.634,1.706),(.814,1.761),(1.08,1.875)],[.006,.023,.018,.004],ROSE,.195)
        ring(a,.234,2.06,.086,.014,ROSE,.204)
        dot(a,(.259,2.066),.026,.031,DYE,.211)
        line(a,[(.079,2.125),(.239,2.19),(.37,2.154)],[.016,.021,.003],GOLD,.192)
        # Curled, tiered crown, stamped petals and an ear pendant.
        ribbon=[(-.09,2.168),(-.197,2.372),(-.117,2.548),(-.172,2.698),(.023,2.61),
              (.16,2.467),(.196,2.319),(.331,2.217),(.259,2.166)]
        hide(a,ribbon,punch(.003,2.421,.121,13,.014),DYE,.173)
        blossom(a,.0,2.436,.098,.196)
        line(a,[(-.136,2.219),(-.022,2.294),(.18,2.265),(.326,2.186)],[.007,.026,.016,.006],GOLD,.219)
        for k in range(6):
            petal(a,[(-.121,2.211),(-.337-.057*k,2.048+k*.07),(-.557-.033*k,2.198+.07*k)],
                  [.024,.039,.002],DYE,.114+.022*k)
        blossom(a,-.074,1.984,.131,.222,3)
        for j in range(4):rivet(a,-.116+.037*cos(j*1.67),1.878-j*.044,.022,.16)
    with m.group(bone=rig.get(('wing',1))) as a:
        for i in range(7):
            p=vec(-.205,1.412,.127+i*.014)
            with a.group(shift(p)@rz(-.63+i*.13)) as f:
                q=np.linspace(0.,1.,19)
                w=np.sin(q*pi)*.071
                shape=np.column_stack([-.868*q,.176*q*q+w])
                reverse=np.column_stack([-.868*q,.176*q*q-w])
                hole=[(-.86*t,.176*t*t,.012+.004*sin(4*t)) for t in np.linspace(.145,.89,9)]
                hide(f,np.concatenate([shape,reverse[-2:0:-1]]),hole,DYE if i%2 else BROWN,0.)
                line(f,[(-.133,-.034),(-.526,.019),(-.761,.115)],.006,GOLD,.013)
        blossom(a,-.201,1.416,.222,.236)
    for s in [-1,1]:
        with m.group(bone=rig.get(('reach',s))) as a:
            points=[(-.131,1.44),(.16,1.143),(.451,1.159)]
            line(a,points,[.048,.041,.023],DYE,.34*s,0)
            for x,y in points:rivet(a,x,y,.041,.382*s)
            x,y=points[-1]
            line(a,[(x,y),(.735,.74),(1.323+.32*s,-.132),(2.524+.81*s,-2.1)],[.014,.018,.018,.022],DYE,-.19,0)
        for name in ['upper','lower']:
            with m.group(bone=rig.get((name,s))) as a:
                hide(a,[(-.034,-.502),(.062,-.502),(.013,.18),(.028,.484),(-.028,.484)],
                     [(.0,j*.104-.391,.009) for j in range(6)],DYE)
                rivet(a,0.,.48,.041,.026)
        with m.group(bone=rig.get(('toe',s))) as a:
            line(a,[(-.094,.04),(.048,.012),(.206,.066)],[.02,.022,.004],DYE)
    for name,x in [('fw',.649),('rw',-.649)]:
        with m.group(bone=rig.get(name)) as a:
            hide(a,ellipse(x,.357,.151,.151,38),punch(x,.357,.108,12,.019),DYE,.123)
            rivet(a,x,.357,.073,.14)
    with m.group(bone=rig.get('lamp')) as a:
        blossom(a,.71,.957,.17,.146)
def tree(m,size):
    with m.group(scale(size)) as a:
        # A symmetric pierced leaf around the tree of life.
        half=[(.0,.0),(.29,.088),(.37,.337),(.317,.56),(.063,.945),(.0,1.07)]
        pts=half+[(-x,y) for x,y in half[-2:0:-1]]
        holes=[]
        for j in range(9):
            y=.138+j*.088
            for s in [-1.,1.]:
                w=min(.314,.698*(.95-y))
                for x in np.arange(.051,w-.016,.058):holes.append((x*s,y,.013+.008*sin(x*14)**2))
        hide(a,pts,holes,BROWN,.0,.004)
        line(a,[(.0,.019),(.0,.96)],.021,GOLD,.021)
        for j in range(7):
            for s in [-1.,1.]:
                x=s*(.26-.029*j)
                line(a,[(.0,.051+j*.106),(x*.73,.132+j*.106),(x,.191+j*.106)],[.013,.009,.002],ROSE,.031)
        blossom(a,0,.333,.141,.061)
        blossom(a,0,.617,.082,.061)
def make(world):
    m=world.solids
    slab(m,16,1.4,-2.08,123.,13.,'ffc980')
    frieze(m,3.377,-1.76,-12,58,.374,3,[DYE,GOLD,ROSE])
    frieze(m,-.096,-1.76,-12,58,.184,2,[ROSE,DYE,GOLD])
    for j,x in enumerate([-5.78,-3.919,4.154,6.112]):
        def pivot_tree(t,a,x=x,j=j):
            return shift([x+world.route.distance(t)+.18*sin(a*1.33+j),.0,-1.72])@rz(.094*sin(t*.97+j))
        with world.animated(('gunungan',j),pivot_tree) as a:tree(a,2.6+.35*sin(j))
    for x in np.arange(-4,51,3.24):
        with m.group(shift([x,.0,-1.3])) as q:
            # A small hand rail for the puppeteer's other figures.
            line(q,[(-.641,-.107),(-.66,.092),(-.461,.193),(-.396,.394)],.012,BROWN)
            for j in range(5):
                t=j*.716
                petal(q,[(-.469,.187),(-.768+.26*j,.34),(-1.15+.336*j,.472+.145*sin(t))],[.016,.047,.001],BROWN)
    ribbon(m,world.route,-30,86,-.028,.028,.0,.0,DYE,PRINT)
    frieze(m,-.653,-1.76,-11.,51.,.24,0,[ROSE,GOLD,DYE])
