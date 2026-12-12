"""An original great white pelican with a fitted messenger's scarf and flying goggles."""
from math import sqrt
from geometry import *
from bicycle import BB, LAMP, LUG, GILT, SILVER, SADDLE, GRIP, HIGHLIGHT
from cloth import Ribbons

CREAM='fff7dc'
WHITE='fffbea'
PALE='e5e4d1'
MID='bacdca'
SLATE='557b8b'
RAVEN='233a4b'
CHAR='16273a'
CORAL='ee5834'
RED='dd3122'
FOLD='9e2421'
PUMPKIN='f79937'
AMBER='ffc65d'
FLESH='d76434'
THROAT='ea6831'
PINK='c94730'
WEB='e78a36'
LEATHER='754638'
EYE='143345'
HEAD=vec(.196,2.028,0.)
COLLAR=vec(.02,1.622,0.)
def flight_feather(m,start,end,w,d,col,up=UP,quill=None,bow=.0,sharp=.0,seg=10):
    """Tapered, slightly bowed vane along a rachis, with depth along both edges."""
    a=np.array(start); b=np.array(end)
    axis=norm(b-a)
    n=norm(np.cross(axis,up));u=np.cross(n,axis)
    t=np.array([0.,.11,.27,.49,.70,.88,.96,.995,1.])
    amp=np.array([.11,.59,.9,1,.89,.62,.34,.10,.002])*(1.-sharp*t**3)
    mid=a+(b-a)*t[:,None]+u*(t*(1-t)*bow*4.)[:,None]
    phase=(np.arange(seg)*TAU/seg)[None,:,None]
    p=mid[:,None,:]+amp[:,None,None]*(u*w*np.cos(phase)+n*d*np.sin(phase))
    m.grid(p,col,FEATHER,wrap=True)
    if quill is not None:
        rachis=mid[1:-1]+n*d*amp[1:-1,None]*.97
        m.tube(rachis,np.linspace(.0025,.0004,len(rachis)),quill,FEATHER,5)

def breast(m):
    m.loft([[-.910,1.346,0,.007,.012],[-.752,1.395,0,.097,.123],[-.584,1.35,0,.197,.211],
            [-.384,1.32,0,.271,.261],[-.19,1.322,0,.299,.269],[-.019,1.345,0,.257,.239],
            [.091,1.402,0,.206,.194],[.179,1.436,0,.133,.109],[.196,1.453,0,.011,.013]],
            WHITE,FEATHER,seg=42,curve=4)
    for j in range(-4,5):
        off=j/4
        flight_feather(m,[-.536,1.401,off*.093],[-1.052+abs(off)*.145,1.423+.03*cos(j*1.8),off*.168],
                       .079,.026,PALE if abs(j)>2 else CREAM,up=Z,bow=.015,sharp=.35)
    # The neck is an overlapping spline loft. White feathers overlie the scarf knot.
    m.loft([[-.111,1.27,0,.241,.206],[-.066,1.406,0,.253,.222],
            [-.022,1.509,0,.213,.19],[.009,1.585,0,.168,.152],[.046,1.657,0,.146,.127],
            [.057,1.745,0,.139,.128],[.05,1.838,0,.148,.136],[.082,1.934,0,.162,.154],
            [.143,2.009,0,.158,.157],[.182,2.068,0,.134,.134],[.19,2.136,0,.060,.078]],
            WHITE,FEATHER,axis='y',seg=36,curve=4)
    for s in [-1,1]:
        for i in range(4):
            flight_feather(m,[.062+.02*i,1.928,.094*s],
                       [.028*i-.109,1.73+.018*i,(.092+.009*i)*s],.036,.018,
                       PALE if i==0 else CREAM,bow=-.01,sharp=.52)
    for i in range(-3,4):
        a=i/3
        flight_feather(m,[.104-.016*abs(i),1.523,a*.125],
                       [.147-.012*abs(i),1.277+.029*abs(i),a*.141],.057,.021,
                       CREAM if i%2 else WHITE,up=Z,bow=.006,sharp=.63)

def scarf(m):
    m.loft([[.009,1.556,0,.197,.18],[.018,1.574,0,.208,.191],[.025,1.618,0,.193,.183],
            [.04,1.65,0,.179,.166],[.042,1.675,0,.172,.152]],RED,CLOTH,'y',44,2)
    for i,shade in enumerate([FOLD,'ef4725','ff6a37']):
        t=np.linspace(0,TAU,39)
        p=np.stack([.03+(.189-.011*i)*np.cos(t),1.58+.037*i-.022*np.cos(t)+.008*np.sin(t*3),(.183-.008*i)*np.sin(t)],1)
        m.tube(p,.010 if i!=1 else .014,shade,CLOTH,8)
    m.ball([-.122,1.644,.115],[.078,.066,.057],CORAL,CLOTH,rz(-.34),seg=18)
    m.ball([-.156,1.648,.116],[.059,.046,.053],FOLD,CLOTH,rz(.31),seg=16)
    # A compass brooch: dark inset, a four point star and a gilded lip.
    p=vec(.004,1.609,.188)
    m.bars(p-[0,0,.016],p+[0,0,.005],.043,LUG,GOLD,24)
    m.ball(p+[0,0,.006],[.036,.036,.009],RAVEN,ENAMEL,seg=24)
    for j in range(4):
        m.poly([p+[0,0,.017]+rz(j*pi/2)[:3,:3]@v for v in [[-.008,0,0],[0,.033,0],[.009,0,0],[0,-.005,0]]],GILT,GOLD)
    m.ring(p+[0,0,.01],.04,.0033,'f9d478',GOLD,seg=26,sides=6)

def head(m,era=1):
    m.loft([[-.078,2.019,0,.026,.02],[-.041,2.046,0,.119,.118],[.037,2.047,0,.181,.177],
            [.164,2.054,0,.215,.207],[.23,2.06,0,.205,.193],[.329,2.051,0,.151,.154],
            [.395,2.025,0,.101,.12],[.42,2.012,0,.049,.056],[.427,2.011,0,.01,.01]],
           WHITE,FEATHER,seg=44,curve=4)
    for i,(x,y,z) in enumerate([(-.257,2.19,0.),(-.179,2.26,.046),(-.158,2.303,-.021),(-.223,2.136,.072),(-.224,2.125,-.08),(-.172,2.063,.078)]):
        flight_feather(m,[.132,2.17-.018*i,z*.68],[x,y,z],.047+.007*(i%2),.05,WHITE if i%2==0 else CREAM,bow=.015,sharp=.83)
    for s in [-1,1]:
        # The ochre facial crescent sweeps into the bill hinge.
        m.ball([.266,2.06,.147*s],[.117,.094,.048],'f5c570',FEATHER,ry(s*.4),seg=32)
        m.tube([[.275,2.023,.188*s],[.243,2.005,.184*s],[.198,1.997,.173*s],[.169,2.003,.162*s]],
               [.019,.016,.008,.0015],'bb6641',FEATHER,8,4)
        for i in range(3):
            m.tube([[.17-.029*i,2.034-i*.009,.206*s],[.142-.026*i,2.029-i*.013,.205*s]],
                   [.0033,.0007],'baa584',FEATHER,6)
    bill(m)
    if era==1:goggles(m)

def bill(m):
    # A wide, elastic gular sac suspended from a straight mandible. Its folded
    # corners and warm backlit pleats are large enough for the portrait shots.
    s=np.array([[.268,1.989,0,.012,.02],[.309,1.945,0,.069,.112],[.409,1.878,0,.14,.141],
              [.512,1.827,0,.174,.150],[.627,1.818,0,.172,.143],[.76,1.824,0,.147,.113],
              [.915,1.84,0,.10,.077],[1.063,1.865,0,.055,.052],[1.181,1.886,0,.023,.029],
              [1.226,1.896,0,.005,.004]])
    profile=catmull(s,5)
    t=np.linspace(0,TAU,41,endpoint=False)[None,:]
    ratio=np.linspace(0,1,len(profile))[:,None]
    y=profile[:,1,None]+profile[:,3,None]*np.cos(t)
    z=profile[:,4,None]*np.sin(t)*(1+.019*np.sin(ratio*38.+np.cos(t)*1.8))
    x=profile[:,0,None]+np.zeros_like(y)
    p=np.stack([x,y,z],-1)
    c=mix(color('dd482d'),color('ffc259'),sat_array((np.cos(t)+.85)*.58)[...,None])
    c=np.broadcast_to(c,p.shape).copy()
    c+=np.sin(ratio*37+np.cos(t)*1.8)[...,None]*np.array([.009,.017,.014])
    m.grid(p,c,FEATHER,True)
    for sign in [-1,1]:
        for index in [9,13,17,21,25,29,33]:
            points=[]
            for j,a in enumerate(np.linspace(.59,2.67,24)):
                u=index+j*.168
                sample=mix(profile[int(u)],profile[int(u)+1],u%1.)
                mult=1+.019*sin((u/(len(profile)-1))*38+cos(a)*1.8)
                points.append([sample[0],sample[1]+sample[3]*cos(a),sign*(sample[4]*mult*sin(a)+.00275)])
            m.tube(points,np.linspace(.0026,.0005,24),'cf6130',FEATHER,6)
        coords=[[.26,2.017,.149*sign],[.332,2.006,.136*sign],[.465,1.999,.134*sign],
                [.65,1.978,.102*sign],[.826,1.96,.080*sign],[1.022,1.928,.051*sign],[1.192,1.904,.028*sign]]
        m.tube(coords,[.011,.012,.01,.009,.008,.006,.0035],'6b312c',DARK,9,5)
    m.loft([[.27,2.008,0,.017,.121],[.33,2.006,0,.021,.135],[.48,1.996,0,.016,.127],
            [.731,1.977,0,.015,.092],[.89,1.94,0,.018,.075],[1.096,1.918,0,.019,.043],[1.219,1.897,0,.01,.016]],
            'aa4731',MATTE,'x',24,3)
    m.loft([[.239,2.043,0,.012,.024],[.304,2.053,0,.055,.112],[.363,2.056,0,.066,.136],
            [.461,2.054,0,.065,.134],[.573,2.038,0,.06,.116],[.728,2.012,0,.051,.099],
            [.935,1.972,0,.04,.075],[1.102,1.94,0,.03,.053],[1.202,1.925,0,.025,.038],
            [1.234,1.915,0,.021,.028],[1.242,1.904,0,.009,.015]],'ffbd50',FEATHER,'x',36,3)
    m.loft([[1.148,1.932,0,.017,.045],[1.194,1.927,0,.028,.042],
            [1.232,1.914,0,.026,.032],[1.247,1.89,0,.018,.024],[1.24,1.871,0,.005,.012]],
           'c94826',ENAMEL,'x',20,4)
    m.tube([[.356,2.12,0],[.51,2.111,0],[.781,2.053,0],[1.132,1.962,0]],[.005,.006,.004,.001],'ffdc81',FEATHER,7,5)
    for s in [-1,1]:
        m.ball([.423,2.082,.119*s],[.025,.006,.005],'9f6334',MATTE,rz(-.15),seg=12)

def sat_array(x):
    return np.clip(x,0.,1.)

def goggles(m):
    # The pilot wears the glasses high on the brow, keeping the gaze readable.
    m.tube([[-.012,2.111,.146],[-.046,2.11,.099],[-.064,2.101,.001],
            [-.046,2.11,-.099],[-.012,2.111,-.146]],.021,LEATHER,CLOTH,9,4)
    m.box([-.079,2.104,-.04],[.032,.054,.069],LUG,GOLD,ry(-.13))
    m.box([-.094,2.104,-.04],[.007,.035,.05],LEATHER,CLOTH,ry(-.13))
    m.bars([-.098,2.104,-.069],[-.098,2.104,-.022],.004,LUG,GOLD,6)
    for s in [-1,1]:
        m.tube([[-.049,2.092,.08*s],[.012,2.115,.173*s],[.094,2.138,.198*s],
                [.182,2.158,.184*s],[.252,2.165,.147*s]],
               [.022,.025,.026,.024,.022],LEATHER,CLOTH,10,4)
        m.bars([.097,2.145,.182*s],[.099,2.145,.224*s],.031,'b88951',GOLD,14)
        m.ball([.098,2.145,.222*s],.015,GILT,GOLD,seg=10)
        with m.group(shift([.238,2.219,.104*s])@ry(-s*.506)@rz(.06)@rx(-.57)) as a:
            # Lens is built in a local XY plane then tipped into the brow.
            with a.group(ry(1.52)@rx(-.96)) as b:
                b.ring([0,0,-.006],.087,.024,'673f33',CLOTH,seg=36,sides=12)
                b.ring([0,0,.018],.082,.014,'ca984e',GOLD,seg=40,sides=10)
                b.ring([0,0,.026],.068,.004,'f8c676',GOLD,seg=36,sides=8)
                b.ball([0,0,.018],[.079,.079,.027],'2c5360',GLASS,seg=32)
                b.tube([[-.034,.043,.039],[-.01,.06,.034],[.018,.06,.032]],[.003,.005,.002],'d3f1e5',FEATHER,6,4)
    m.tube([[.305,2.26,-.078],[.318,2.271,0],[.305,2.26,.078]],.012,LUG,GOLD,9,3)

def eye(m):
    m.ball([0,0,0],[.055,.057,.022],'563628',DARK,seg=32)
    m.ball([.001,-.002,.006],[.050,.051,.022],'fff6c8',FEATHER,seg=32)
    m.tube([[-.064,.011,.002],[-.032,.049,.011],[.014,.053,.009],[.045,.037,.008],[.056,.015,.004]],
           [.002,.006,.006,.004,.001],'412e27',DARK,7,4)

def iris(m):
    m.ball([.013,.000,.021],[.032,.036,.015],'21363b',DARK,seg=32)
    m.ball([.013,-.002,.0235],[.030,.034,.015],'39938d',ENAMEL,seg=32)
    m.ball([.016,.002,.032],[.023,.029,.009],'142334',DARK,seg=24)
    for j,a in enumerate(np.linspace(3.85,5.75,8)):
        p=vec(.014+.025*cos(a),-.001+.028*sin(a),.031)
        m.ball(p,[.0019,.0033,.0011],'7cd1b9',FEATHER,rz(a-1.57),seg=7)
    m.ball([.024,.016,.040],[.0079,.009,.004],'fffcdb',GLOW,seg=14,aux=.42)
    m.ball([.006,-.012,.040],[.0037,.004,.002],'c1ecee',GLOW,seg=12,aux=.24)

def brow(m):
    m.tube([[-.054,.043,-.003],[-.032,.061,.001],[-.006,.068,.009],[.026,.062,.010],[.043,.052,.009]],
           [.001,.004,.006,.006,.002],'834328',DARK,8,4)

def sleeping(m):
    m.tube([[-.055,.002,.024],[-.033,-.009,.035],[.001,-.013,.041],[.033,-.004,.038],[.054,.01,.023]],
           [.002,.005,.0054,.004,.001],'442325',DARK,8,5)

def wing(m,s):
    # Coverts follow the shoulder. The long primary fan opens during the gap jump.
    m.loft([[-.589,1.360,.204*s,.011,.011],[-.435,1.374,.226*s,.137,.065],[-.266,1.421,.233*s,.152,.075],
            [-.11,1.447,.211*s,.144,.086],[.015,1.453,.187*s,.102,.052],[.063,1.415,.204*s,.026,.027]],
           PALE,FEATHER,'x',24,3)
    for j in range(8):
        t=j/7.
        flight_feather(m,[-.15-.037*j,1.458-.044*t,.25*s],
                       [-.48-.22*t,1.275+.119*t,.30*s],.049,.021,
                       ['b7cccd','cfdcd3','e5e5d4','d1dad0'][j%4],up=UP,bow=-.02,sharp=.3)
    for row in range(2):
        for j in range(7-row):
            x=-.032-j*.058-row*.023
            y=1.506-.042*row-.044*j/7.
            flight_feather(m,[x,y,.268*s],[x-.146,y-.117+.011*j,.301*s],.042,.019,
                           'f9f2da' if row==0 else 'e7e7d7',bow=-.014,sharp=.35)

def long_feathers(m,s):
    for i in range(10):
        f=i/9
        a=[-.145-.25*f,1.428+.013*cos(4*f),(.212+.031*f)*s]
        b=[-.708-.334*(1-f)**.45,1.246+.195*(1-f)**1.4,(.268-.112*f)*s]
        flight_feather(m,a,b,.069,.033,['233b50','2e475b','577384','1d3447'][i%4],
                       bow=-.014,sharp=.52,quill='779498' if s<0 else None)
    for i in range(9):
        f=i/8
        flight_feather(m,[-.308,1.47,.26*s],[-.604-.24*f,1.279+.147*f,.308*s],.055,.027,
                       ['8eaab0','607e88','516d7c'][i%3],bow=-.018,sharp=.39)

def reaching_wing(m,s):
    lead=[-.087,1.468,.207*s]
    edge=[.453,1.154,.31*s]
    m.loft([[-.129,1.453,.233*s,.049,.027],[-.015,1.439,.251*s,.095,.066],
             [.121,1.329,.28*s,.064,.053],[.253,1.239,.311*s,.043,.035],
             [.369,1.191,.319*s,.033,.022],[.462,1.166,.317*s,.018,.017]],CREAM,FEATHER,'x',18,4)
    for j in range(5):
        y=.027*j
        a=[-.008,1.463-y,.284*s]
        b=[.486-j*.018,1.157-j*.009,(.313+.005*j)*s]
        flight_feather(m,a,b,.032-j*.001,.012,'fdf2dc' if j%2==0 else PALE,
                       up=UP,bow=-.023-.008*j,sharp=.83)
    for j in range(3):
        m.tube([[.362,1.20+j*.006,.319*s],[.447,1.177,.335*s],[.476,1.159,(.335-j*.009)*s]],
               [.005,.009,.004],PALE,FEATHER,8,4)
    # Last three coverts drape across the grip, their tips hook underneath.
    for j in range(3):
        u=(j-1)*.021
        m.tube([[.407+u,1.187+u*.31,(.30-u*.42)*s],
                [.45+u,1.183+u*.31,(.322-u*.42)*s],
                [.463+u,1.158+u*.31,(.343-u*.42)*s],
                [.466+u,1.141+u*.31,(.335-u*.42)*s]],
               [.012,.013,.008,.002],CREAM if j!=2 else PALE,FEATHER,9,4)

def flight_panel(m,s):
    # Secondary and primary plumes form a layered, tapered dihedral surface.
    for i in range(25):
        a=i/24.
        z=.17+1.37*a
        root=[-.014-.132*a,1.465+.17*sin(a*pi*.86),z*s]
        end=[-.688-.16*sin(a*3.14)+.292*a**3,1.35+.25*sin(a*pi*.9)+.10*a, (z+.23*a**2)*s]
        flight_feather(m,root,end,.069,.026,[PALE,'e1e0ce','b9cdcf'][i%3] if i<16 else [CHAR,SLATE,RAVEN][i%3],
                       up=Z,bow=.036*s,sharp=.47)
    for i in range(6):
        a=i/5.
        flight_feather(m,[-.15,1.58,1.32*s],[-.63+.65*a,1.605+.10*a,(1.81+.19*a)*s],.08,.026,
                       [CHAR,SLATE,RAVEN][i%3],up=norm(vec(1,0,.22*s)),bow=.04,sharp=.82)
    for i in range(18):
        a=i/17.
        z=.18+1.31*a
        flight_feather(m,[.107-.07*a,1.48+.17*sin(a*pi*.86),z*s],
                    [-.405,1.45+.20*sin(a*pi*.87),(z+.055)*s],.093,.048,
                    WHITE if i%3 else CREAM,up=Z,bow=.024,sharp=.45)
    curve=[]
    for a in np.linspace(0,1,10):
        curve.append([.083-.104*a,1.454+.17*sin(a*pi*.86),(.171+1.38*a)*s])
    m.tube(curve,np.linspace(.105,.036,len(curve)),CREAM,FEATHER,12,2)

def ankle(m,s):
    m.loft([[-.073,.031,0,.007,.014],[-.046,.04,0,.028,.038],[-.021,.028,0,.021,.055],
            [.051,.023,0,.012,.072],[.109,.027,0,.011,.079],[.129,.026,0,.002,.029]],WEB,FEATHER,'x',16,2)
    for i in [-1,0,1]:
        end=.158-.026*abs(i)
        m.tube([[-.034,.04,0],[.062,.037,i*.035],[end-.025,.033,i*.072],[end,.029,i*.085]],
               [.012,.009,.007,.004],AMBER,FEATHER,8,3)
        m.tube([[end-.009,.028,i*.08],[end+.012,.021,i*.09]],[.006,.001],'744132',DARK,6)
    for i in [-1,1]:
        m.poly([[-.04,.035,0],[.073,.025,i*.058],[.134,.03,i*.082],[.11,.025,i*.05],[.147,.025,.0]],'d97934',FEATHER)

def leg_shape(m,upper):
    r=.046 if upper else .025
    m.loft([[0,-.508,0,.004,.004],[0,-.476,0,r*.75,r*.75],[0,-.38,0,r,r],[0,.29,0,r*.68,r*.70],
            [0,.465,0,r*.82,r*.82],[0,.501,0,.003,.003]],'d28740' if upper else 'cb7132',FEATHER,'y',14,2)
    if upper:
        m.loft([[0,-.61,0,.025,.025],[0,-.48,0,.068,.06],[0,-.37,0,.091,.065],
                [0,-.15,0,.067,.048],[0,-.055,0,.051,.044],[0,.0,0,.028,.026]],
                PALE,FEATHER,'y',18,3)
        for j in range(9):
            a=j*TAU/9
            flight_feather(m,[.059*cos(a),-.38,.055*sin(a)],[.046*cos(a),-.044+.051*sin(3*a),.043*sin(a)],
                           .025,.016,CREAM if j%2==0 else PALE,up=vec(-sin(a),0,cos(a)),sharp=.5)
    else:
        for y in [.26,.32,.40]:
            m.bars([0,y,0],[0,y+.016,0],.0195,'a65429',MATTE,14)
        m.bars([0,-.34,0],[0,-.236,0],.028,'137d7d',ENAMEL,16)
        m.ring([0,-.288,0],.029,.003,LUG,GOLD,'y',seg=14,sides=5)

def joint_knee(a,b,la,lb,front=-1):
    d=b-a
    l=np.linalg.norm(d)
    u=d/l
    along=(la*la-lb*lb+l*l)/(2*l)
    rise=sqrt(max(.0,la*la-along*along))
    ortho=norm(np.cross(u,Z))*front
    return a+u*along+rise*ortho

class Courier:
    def __init__(self,mesh,rig,era=1):
        self.rig=rig
        self.era=era
        with mesh.group(bone=rig.get('body')) as m:
            breast(m)
            if era not in (0,2,7,10,12,13,14,15,16,18,19):scarf(m)
        with mesh.group(bone=rig.get('head')) as m:head(m,era)
        for side in [-1,1]:
            for name,method in [('wing',wing),('back',long_feathers),('reach',reaching_wing),
                                ('eye',lambda m,s:eye(m)),('toe',ankle),('flight',flight_panel),
                                ('iris',lambda m,s:iris(m)),('brow',lambda m,s:brow(m)),('closed',lambda m,s:sleeping(m)),
                                ('upper',lambda m,s:leg_shape(m,True)),('lower',lambda m,s:leg_shape(m,False))]:
                with mesh.group(bone=rig.get((name,side))) as m:method(m,side)
        self.silk=Ribbons(mesh,rig)
        self.contacts=[]

    def pose(self,root,feet,front,t,phase,lean,spread,gaze,pitch,effort,blink=0.,clothTime=None,expression=(0.,0.,0.)):
        rig=self.rig
        heave=.008*sin(2*phase-.17)+.004*sin(t*2.9)
        posture=-.023-.016*cos(phase*2)-effort*.135+lean*.28
        center=shift([0.,heave,.023*sin(phase-.45)])@pivot(SADDLE,rz(posture)@rx(.037*sin(phase)))
        body=root@center
        rig.set('body',body)
        nod=pitch+.019*sin(phase*2+.35)+.008*sin(t*3.1)
        headMatrix=body@pivot(HEAD-vec(.06,.13,0),ry(gaze)@rz(nod))
        rig.set('head',headMatrix)
        self.contacts=[]
        sx,sy,tension=expression
        for s in [-1,1]:
            socket=headMatrix@shift([.272,2.068,.185*s])@ry(s*.43)@scale([1.,1.,s])
            blinkPose=socket@scale([1.-.999*blink**4,.998-.995*blink-.131*tension*(1.-blink),1.])
            rig.set(('eye',s),blinkPose)
            rig.set(('iris',s),blinkPose@shift([.010*sx,.014*sy,-.0018*abs(sy)]))
            rig.set(('brow',s),socket@shift([0.,.005*sy-.011*tension-.014*blink,0.])@pivot([0,.063,0],rz(-.391*tension+.078*sy)))
            rig.set(('closed',s),socket@scale(.00001+ease(.532,.97,blink)))
            hip=local([-.28,1.15,.159*s],center)
            a=.075*cos(phase-.42)*s-.039
            sole=shift(feet[s])@rz(a)
            hock=local([-.048,.053,0],sole)
            knee=joint_knee(hip,hock,.514,.481)
            rig.set(('upper',s),root@align_y(hip,knee))
            rig.set(('lower',s),root@align_y(knee,hock))
            rig.set(('toe',s),root@sole)
            self.contacts.append((hip,knee,hock,feet[s],sole))
            shoulder=vec(-.088,1.461,.211*s)
            grip=vec(.449,1.155,.316*s)
            target=local(grip,front)
            source=local(shoulder,center)
            # Fit grip to steering angle and shoulder pivot, then open the wing.
            delta=target-source
            baseline=grip-shoulder
            wrist=I.copy()
            wrist[:3,:3]+=np.outer(delta-baseline,baseline)/np.dot(baseline,baseline)
            hand=shift(source)@wrist@shift(-shoulder)
            rig.set(('reach',s),root@hand@pivot(shoulder,ry(-s*.74*spread)@rz(.38*spread)@scale(1.-.88*spread)))
            rig.set(('wing',s),body@pivot(shoulder,rx(-.2*s*spread)))
            rig.set(('back',s),body@pivot(shoulder,ry(.38*s*spread)@rz(-.07*spread)@scale(1.-.79*spread)))
            # One preparatory upstroke, a downstroke at the lip and a glide.
            flight=t-55.2
            flap=spread*(.24+.75*np.exp(-((flight-79.142)/.159)**2)
                     -.36*np.exp(-((flight-79.38)/.12)**2)+.13*np.exp(-((flight-79.73)/.176)**2))
            opening=scale([.16+.84*spread,.24+.76*spread,.026+spread*.974])
            if spread<.002:opening=scale(.00005)
            rig.set(('flight',s),body@pivot(shoulder,rx(-s*flap)@ry(-s*.71*(1-spread))@opening))
        self.silk.pose(body,t if clothTime is None else clothTime,spread)
