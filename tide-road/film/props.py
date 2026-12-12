"""Cut stone, stylised vegetation and hand-inked iconography for the road."""
from geometry import *
from terrain import *

def seal(m,p,r,sun='d68739',edge='7f3523',axis='z',rays=18,mat=MATTE):
    u,v,n={'x':(UP,Z,X),'z':(X,UP,Z),'y':(X,Z,UP)}[axis]
    p=np.asarray(p)
    m.bars(p,p+n*.012,r*.58,sun,mat,seg=30)
    m.ring(p+.014*n,r*.681,r*.032,edge,mat,axis,40,5)
    for j in range(rays):
        a=j*TAU/rays
        d=u*cos(a)+v*sin(a);w=v*cos(a)-u*sin(a)
        point=p+.016*n
        m.poly([point+d*.76*r-w*.036*r,point+d*r,point+d*.76*r+w*.036*r],edge,mat)

def carving(m,x,y,z,size=1.,col='a34324',mat=MATTE,with_bike=True):
    def stroke(points,r=.012,close=False,smooth=3):
        p=[(x+size*u,y+size*v,z) for u,v in points]
        if close:p.append(p[0])
        m.tube(p,r*size,col,mat,seg=6,curve=smooth)
    def block(points,offset=0):
        m.poly([(x+size*u,y+size*v,z+offset) for u,v in points],col,mat)
    if with_bike:
        for j in [-1,1]:
            u=.41*j
            stroke([(u+.241*cos(a),.259+.24*sin(a)) for a in np.linspace(0,TAU,22)],.012)
            for a in [.0,.74,1.52,2.24]:
                stroke([(u-.226*cos(a),.259-.226*sin(a)),(u+.226*cos(a),.259+.226*sin(a))],.0075,smooth=0)
        stroke([(-.41,.26),(-.161,.59),(-.04,.26),(-.41,.26)],.013,smooth=0)
        stroke([(-.04,.26),(.281,.591),(-.16,.592),(-.22,.686)],.014,smooth=0)
        stroke([(.41,.26),(.281,.591),(.25,.68),(.352,.707)],.013,smooth=0)
    stroke([(-.19,.803),(.03,.61),(-.055,.36)],.025,smooth=0)
    stroke([(-.23,.781),(-.08,.60),(.063,.18)],.019,smooth=0)
    block([(-.666,.963),(-.457,.971),(-.29,1.049),(-.123,1.066),(.03,.946),(.089,1.09),(.061,1.286),
           (.133,1.396),(.233,1.385),(.265,1.302),(.213,1.23),(.184,1.266),(.189,1.07),(.123,.879),
           (-.017,.742),(-.198,.739),(-.363,.799),(-.512,.902),(-.631,.912),(-.571,.934)])
    block([(.211,1.34),(.421,1.315),(.84,1.234),(.788,1.197),(.7,1.192),(.523,1.064),(.389,1.09),(.271,1.183)],.0012)
    stroke([(.018,.914),(.151,.768),(.323,.699)],.021)
    stroke([(.126,1.366),(.042,1.38),(-.026,1.423)],.014)
    stroke([(-.125,.971),(-.272,.917),(-.416,.913)],.01)
    m.ball([x+.189*size,y+1.327*size,z+.007],[size*.021,size*.018,.003],'f9c578',MATTE,seg=12)

def hiker(m,x,y,z,s,facing=1,col='793927'):
    def line(a,r=.024):
        m.tube([(x+facing*u*s,y+v*s,z) for u,v in a],r*s,col,MATTE,6)
    m.ball((x,y+.90*s,z),(.059*s,.084*s,.009),col,seg=10)
    line([(0,.855),(.016,.72),(-.015,.51)],.037)
    line([(-.015,.51),(.084,.276),(.164,.04),(.235,.036)])
    line([(-.015,.51),(-.115,.262),(-.201,.01),(-.128,0.)])
    line([(0,.771),(.126,.649),(.242,.69)],.015)
    line([(0,.77),(-.127,.6),(-.195,.617)],.014)
    line([(.241,.85),(.229,.66),(.258,0.)],.009)
    m.poly([(x-.048*s,y+.65*s,z),(x-.085*s,y+.43*s,z),(x+.078*s,y+.428*s,z),(x+.047*s,y+.633*s,z)],col)

def antelope(m,x,y,z,s,flip=1,col='954429'):
    with m.group(shift([x,y,z])@scale([s*flip,s,s])) as a:
        a.ball([0,.47,0],[.461,.116,.008],col,seg=17)
        a.tube([[.237,.481,0],[.364,.598,0],[.54,.759,0]],[.107,.067,.037],col,MATTE,8,4)
        a.ball([.581,.759,0],[.142,.056,.017],col,r=rz(-.2),seg=12)
        for j in [0.,.052]:
            a.tube([[.513+j,.791,0],[.477+j,.931,0],[.284+j,1.057,0],[.216+j,1.193,0]],[.014,.012,.008,.0016],col,MATTE,6,4)
        for sign in [-1,1]:
            for k in [0,1]:
                u=sign*.30+k*.046
                a.tube([[u,.466,0],[u+.057*sign,.234,.0],[u+.12*k-.039,.02,0],[u+.11*k+.013,.0,0]],[.042,.014,.009,.007],col,MATTE,6)
        a.tube([[-.429,.49,0],[-.551,.581,0],[-.639,.56,0]],[.014,.019,.003],col,MATTE,5,3)

def copper_arch(m,r=3.9,depth=.23,finish='9a603f',line='d9a650',split=False,lit=False):
    phase=(0,TAU) if not split else (.12,TAU-.08)
    y=r-.54
    m.ring([0,y,0],r,depth,finish,ROCK,'x',94,9,phase)
    for dx,extra,size in [(.06,.9,.074),(-.06,.9,.074),(.81,.20,.065),(-.81,.20,.065),(0,-.91,.084)]:
        m.ring([dx*depth,y,0],r+extra*depth,depth*size,line,GOLD if not lit else GLOW,'x',94,6,phase,aux=.75)
    for i in range(48):
        a=i*TAU/48
        if split and i in (0,1,2,47):continue
        v=vec(0,cos(a),sin(a))
        s=(.105 if i%4 else .21)*depth
        m.box([0,y,0]+v*r,[2.05*depth,2.14*depth,s],line if i%4==0 else rgb(finish)*.81,
              MATTE,rx(a))
        if i%4==0:
            for sign in [-1,1]:
                m.bars(v*r+[sign*depth,y,0],v*r+[sign*depth*1.1,y,0],depth*.31,line,GOLD,8)
    for j in [-1,1]:
        m.box([0,.24,j*r*.645],[depth*2.8,2.46,depth*2.54],finish,ROCK)
        for ht in [.1,.26,1.26,1.37]:
            m.box([0,ht,j*r*.645],[depth*3.25,.08,depth*2.98],line,ROCK)

def boatshell(m,size=1.,colorA='70402a',cream='eecea0',sail=True):
    with m.group(scale(size)) as a:
        a.loft([[-2.7,.71,0,.01,.03],[-2.41,.486,0,.341,.49],[-1.68,.254,0,.389,.68],
                [0,.147,0,.405,.734],[1.27,.228,0,.426,.692],[2.26,.48,0,.27,.416],
                [2.76,.81,0,.035,.009]],colorA,TIMBER,'x',12,2,True)
        for s in [-1,1]:
            a.tube([[-2.7,.71,.041*s],[-1.93,.62,.661*s],[-1,.52,.698*s],[.03,.52,.716*s],[1.33,.54,.686*s],
                    [2.26,.67,.38*s],[2.76,.81,0]],.047,cream,TIMBER,7,3)
        a.bars([-.17,.45,0],[-.27,4.6,0],.046,'554332',TIMBER,8,r2=.026)
        for s in [-1,1]:
            a.bars([-.239,4.31,0],[s*2.3,.62,s*.22],.009,'6e5540',ROPE,5)
        if sail:
            for x,side,length in [(-.3,-1,1.82),(-.15,1,1.91)]:
                u=np.linspace(0,1,14)[:,None];v=np.linspace(0,1,10)[None,:]
                xx=x+side*length*v*(1.-.75*u)+.13*(1-u)
                yy=.882+(3.54 if side>0 else 3.06)*u-.27*v
                zz=.35*np.sin(pi*v)+.06*v+u*.1
                a.grid(np.stack([xx,yy,zz],-1),cream,CANOPY,aux=np.broadcast_to(v*.13,xx.shape))
                for j in range(0,len(xx),3):
                    a.tube(np.stack([xx[j],yy[j],zz[j]],-1),.012,'987b5f',TIMBER,5)
        flag(a,4.42,.71,.16,'b43629')

def wavelet(m,p,size,tint,kind=FOAM):
    q=np.linspace(-1,1,9)
    verts=[]
    for k in [-1,1]:
        y=(.1+.6*np.cos(q*2.1))*(1.-q*q)*.071
        z=(1.-q*q)*.076*k+.16*np.sin(q*2.2)
        verts.append(p+size*np.stack([q,y,z],-1))
    m.grid(verts,tint,kind)

def seabird(m,col='f8f0da',dark='445b68',part='body'):
    if part=='body':
        m.loft([[-.379,0,0,.01,.013],[-.22,.003,0,.043,.064],[.077,.021,0,.081,.066],[.184,.052,0,.041,.043],
                [.234,.073,0,.049,.051],[.274,.076,0,.013,.012]],col,FEATHER,'x',10,2)
        m.bars([.239,.075,0],[.351,.059,0],.02,'d88d3e',MATTE,7,.0016)
        m.poly([[-.11,.02,0],[-.377,.025,.066],[-.31,.025,0],[-.37,.025,-.066]],col)
    else:
        for s in [-1,1]:
            p=[]
            for x,y,z,w in [(0,.02,0,.16),(.077,.14,.28,.22),(.123,.20,.47,.175),(.066,.17,.656,.11),(-.13,.10,.92,.015)]:
                p.append([[x,y,z*s],[x-w*.46,y+.022,z*s],[x-w,y,z*s]])
            m.grid(p[:4],col,FEATHER)
            m.grid(p[3:],dark,FEATHER)
            for i in range(4):
                m.poly([[.05-i*.02,.18,.654*s],[-.157-i*.038,.087,(.93-i*.041)*s],[-.013-i*.026,.16,.679*s]],dark,FEATHER)

def particles(m,seed,kind,n,tones,diameter):
    rng=np.random.default_rng(seed)
    origins=rng.uniform([-22.5,-8,-13.5],[22.5,8,13.5],size=(n,3))
    if kind==24:points=np.array([[-.14,.47,0],[-.004,.016,0],[-.12,.42,.004]])
    elif kind==25:points=np.array([[0,.75,0],[-.55,-.45,.15],[.65,-.27,.07]])
    else:points=np.array([[.068,1.,0],[-.51,-.48,.13],[.57,-.83,.16]])
    data=points[None,...]*diameter*rng.uniform(.26,1.,(n,1,1))
    v=np.repeat(origins,3,axis=0)
    c=np.array([rgb(t) for t in tones])[rng.integers(0,len(tones),n)]
    m.add(v,np.arange(n*3).reshape(-1,3),np.repeat(c,3,axis=0),kind,n=data,aux=np.repeat(rng.random(n),3))

def garland(m,p1,p2,drop,n,cols,mat=CLOTH):
    t=np.linspace(0,1,32)[:,None]
    a=np.array(p1,dtype=F);b=np.array(p2,dtype=F)
    m.tube(a+(b-a)*t-UP*drop*4*t*(1.-t),.013,'42382d',TIMBER,6)
    for j in range(n):
        f=(j+.25)/n
        p=a+(b-a)*f-UP*drop*4*f*(1-f)
        v=(b-a)/n*.67
        m.poly([p,p+v,p+.48*v-UP*(np.linalg.norm(v)*1.32)+vec(-.14,0,0)],cols[j%len(cols)],mat,aux=.32)
