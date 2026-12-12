"""An enamel touring bicycle, built in metres down to the nipples and crank pins."""
from geometry import *

R=.357
AX=.649
BB=vec(-.079,.353,0)
FRONT=vec(AX,R,0)
REAR=vec(-AX,R,0)
SADDLE=vec(-.307,1.012,0)
HEAD=vec(.39,.902,0)
LAMP=vec(.709,.956,0)
GRIP=vec(.475,1.157,0)
CRANK=.184
PEDAL_OFFSET=.172
big=.107
small=big*19/48
GEAR=big/small
chain_z=.087
HINGE=vec(-.285,.351,-.067)

TYRE='262938'
SIDES='e5bf8a'
SILVER='aebbb7'
HIGHLIGHT='e5dfc9'
WIRE='7b8384'
BLUE='137277'
LUG='c3944c'
GILT='f4c677'
INKBLUE='174155'
BRAKE='394044'
OXBLOOD='863b26'
LEATHER='9e4b2b'
HIDE='b26937'
SATCHEL='854932'
SAGE='739382'

class Armature:
    def __init__(self):
        self.transforms=[I]
        self.keys={}
    def get(self,k):
        if k not in self.keys:
            self.keys[k]=len(self.transforms)
            self.transforms.append(I)
        return self.keys[k]
    def set(self,k,m):
        self.transforms[self.get(k)]=m

def hub(m,x,front,era=1):
    if era not in (1,5,8,12,17,21,23,25):
        from livery import wheel
        return wheel(m,x,era)
    # Balanced crosses, with nipples, valve, twin stays and rolled fenders.
    m.ring([x,R,0],R-.0265,.0265,TYRE,DARK,seg=96,sides=14)
    m.ring([x,R,0],R-.047,.014,'647579',METAL,seg=88)
    m.ring([x,R,0],R-.058,.0052,'e5b35e',GOLD,seg=72)
    m.bars([x,R,-.079],[x,R,.079],.028,WIRE,METAL,24)
    for side in [-1,1]:
        m.ring([x,R,.0145*side],R-.050,.004,HIGHLIGHT,METAL,seg=72)
        m.ring([x,R,.0235*side],R-.031,.0054,SIDES,MATTE,seg=88)
        m.ring([x,R,.025*side],R-.022,.0017,'936644',MATTE,seg=88)
        a=np.arange(18)*TAU/18
        b=a+np.where(np.arange(18)%2,-.35,.35)+(side-1)*.0872
        spokeA=np.stack([x+.028*np.cos(a),R+.028*np.sin(a),a*0+.043*side],1)
        spokeB=np.stack([x+.300*np.cos(b),R+.300*np.sin(b),b*0+.006*side],1)
        m.bars(spokeA,spokeB,.00162,'abb4b1',METAL,5,cap=False)
        m.bars(spokeB*.965+spokeA*.035,spokeB,.0035,LUG,GOLD,6)
        m.bars([x,R,.037*side],[x,R,.048*side],.034,'b38d57',METAL,20)
        m.bars([x,R,.073*side],[x,R,.085*side],.016,HIGHLIGHT,METAL,6,flat=True)
        for j in range(2):
            t=j*pi+float(b[2])
            tip=[x+.247*cos(t),R+.247*sin(t),.008*side]
            m.ball(tip,[.027,.007,.006],'d48e41',GOLD,rz(t+pi*.5),seg=10)
    # The tiny valve and a pair of faded enamel maker's marks turn with the rim.
    m.bars([x,R+.279,0],[x,R+.303,0],.0045,'4d4747',METAL,6)

def edge(m,a,b,r,col=BLUE):
    a,b=np.asarray(a),np.asarray(b);delta=norm(b-a)
    m.bars(a,b,r,col,ENAMEL,16)
    for p,d in [(a,delta),(b,-delta)]:
        m.bars(p,p+d*.058,r+.0026,INKBLUE,ENAMEL,16)
        m.bars(p+d*.045,p+d*.052,r+.0035,LUG,GOLD,16)

def wheel_arch(m,x,front):
    start=1.02 if front else -.19
    end=3.19 if front else 2.96
    a=np.linspace(start,end,65)[:,None]
    trans=np.linspace(-1.24,1.24,12)[None,:]
    rr=R+.009+.022*np.cos(trans)
    cover=np.stack([x+rr*np.cos(a),R+rr*np.sin(a),.044*np.sin(trans)+a*0],-1)
    m.grid(cover,'245d64',ENAMEL)
    m.ring([x,R,0],R+.032,.0026,GILT,GOLD,seg=51,sides=6,arc=(start,end))
    for side in [-1,1]:
        m.ring([x,R,side*.042],R+.016,.0034,HIGHLIGHT,METAL,seg=44,sides=6,arc=(start,end))
        th=2.79 if front else 2.91
        m.bars([x,R,side*.063],[x+.37*cos(th),R+.37*sin(th),side*.042],.0035,SILVER,METAL,6)

def forks(m):
    wheel_arch(m,AX,True)
    a=vec(.456,.735,0)
    for side in [-1,1]:
        m.tube([[.641,R,.064*side],[.571,.437,.065*side],[.525,.563,.057*side],
                [.456,.738,.044*side],[.435,.789,.015*side]],[.010,.014,.017,.023,.025],BLUE,ENAMEL,12,5)
        m.bars([AX,R-.018,.063*side],[AX-.027,R+.028,.063*side],.014,LUG,GOLD,10)
        m.tube([[.464,.716,.044*side],[.449,.755,.041*side],[.433,.786,.019*side]],.024,LUG,GOLD,12,4)
    edge(m,a,vec(.345,1.032,0),.026)
    m.tube([[.350,1.02,0],[.35,1.091,0],[.388,1.118,0],[.461,1.12,0]],.0155,SILVER,METAL,16,4)
    m.bars([.465,1.119,-.042],[.465,1.119,.042],.025,LUG,GOLD,16)
    for side in [-1,1]:
        m.tube([[.464,1.119,0],[.494,1.125,.118*side],[.535,1.164,.205*side],[.51,1.172,.283*side],[.416,1.14,.327*side]],.012,HIGHLIGHT,METAL,12,5)
        a=vec(.500,1.17,side*.289);b=vec(.395,1.136,.333*side)
        m.bars(a,b,.022,LEATHER,CLOTH,16)
        for j in range(13):
            col='ca894f' if 0<j<12 else GILT
            m.bars(mix(a,b,j/13),mix(a,b,(j+.33)/13),.0228,col,GOLD if j in (0,12) else CLOTH,12)
        m.tube([[.52,1.14,.287*side],[.547,1.117,.313*side],[.487,1.09,.366*side]],.006,SILVER,METAL,10,4)
        m.tube([[.535,1.135,.293*side],[.671,1.033,.195*side],[.64,.86,.123*side],[.492,.773,.06*side]],.004,'353840',DARK,6,6)
    # A spun bronze bell and the spring-loaded lever, facing the rider.
    at=vec(.499,1.167,.188)
    m.bars(at-vec(0,.025,0),at,.012,INKBLUE,DARK)
    m.loft([[.499,1.161,.188,.038,.038],[.499,1.169,.188,.047,.047],[.499,1.187,.188,.043,.043],
            [.499,1.202,.188,.033,.033],[.499,1.212,.188,.012,.012],[.499,1.214,.188,.001,.001]],'e8ae54',GOLD,'y',28,2)
    m.ring(at+vec(0,.001,0),.046,.003,'542e22',METAL,'y',26)
    m.ball(at+vec(0,.048,0),[.007,.007,.007],SILVER,METAL,seg=12)
    m.bars(at+vec(-.02,-.012,0),at+vec(-.054,.022,0),.004,WIRE,METAL)
    m.ball(at+vec(-.052,.025,0),.009,'3a3231',DARK,seg=10)
    # A sprung front rack supports the messenger's storm lamp.
    m.tube([[.445,.772,0],[.54,.795,0],[.564,.822,0],[.727,.822,0]],.0135,INKBLUE,ENAMEL,12,4)
    for s in [-1,1]:
        m.tube([[AX,R,.061*s],[.739,.681,.081*s],[.681,.814,.05*s]],.0052,SILVER,METAL,8,4)
        m.bars([.564,.823,s*.064],[.743,.823,s*.064],.006,LUG,GOLD)
    m.bars([.725,.823,-.068],[.725,.823,.068],.006,LUG,GOLD)

def lantern(m):
    with m.group(shift(LAMP)) as a:
        a.loft([[0,-.13,0,.051,.051],[0,-.125,0,.095,.095],[0,-.109,0,.104,.104],[0,-.081,0,.087,.087],
                [0,-.072,0,.071,.071]],'815329',GOLD,'y',24)
        a.loft([[0,.089,0,.1,.1],[0,.105,0,.101,.101],[0,.116,0,.082,.082],[0,.139,0,.053,.053],
                [0,.165,0,.039,.039],[0,.17,0,.01,.01]],'825037',GOLD,'y',20)
        for y,r in [(-.113,.102),(-.087,.089),(.103,.103),(.125,.07),(.162,.04)]:
            a.ring([0,y,0],r,.0055,GILT,GOLD,'y',24,6)
        for i in range(6):
            t=i*TAU/6
            a.bars([.08*cos(t),-.08,.08*sin(t)],[.088*cos(t),.096,.088*sin(t)],.005,'9a6739',GOLD,7)
        a.ring([0,.184,0],.024,.0056,LUG,GOLD,seg=18)
        a.loft([[0,-.079,0,.069,.069],[0,-.036,0,.078,.078],[0,.06,0,.075,.075],[0,.091,0,.067,.067]],'ffad49',27,'y',20,aux=1.32)
        a.ring([0,.002,0],.083,.0025,LUG,GOLD,'y',28)

def rear_rack(m):
    wheel_arch(m,-AX,False)
    for s in [-1,1]:
        m.tube([[-AX,R,.071*s],[-.69,.51,.084*s],[-.827,.803,.109*s]],.007,'39535a',METAL,8,4)
        m.bars([-AX,R,.08*s],[-.555,.805,.099*s],.005,INKBLUE,ENAMEL)
        m.bars([-.96,.807,.11*s],[-.38,.807,.11*s],.009,'b79457',METAL)
        m.bars([-.57,.805,.105*s],[-.329,.94,.02*s],.006,'625339',METAL)
    for x in np.linspace(-.96,-.45,8):m.bars([x,.81,-.106],[x,.81,.106],.0065,INKBLUE,ENAMEL)
    # Two saddle bags, an envelope fastener, hand-stitched flaps and a rolled map.
    for s in [-1,1]:
        with m.group(shift([-.793,.69,s*.151])@rz(-.095)) as bag:
            bag.loft([[0,-.125,0,.103,.033],[0,-.109,0,.136,.051],[0,-.056,0,.144,.06],
                [0,.081,0,.147,.067],[0,.119,0,.133,.061],[0,.129,0,.085,.049]],SATCHEL,CLOTH,'y',20,2)
            bag.loft([[0,.008,.04*s,.066,.019],[0,.023,.043*s,.123,.023],[0,.092,.043*s,.146,.026],
                      [0,.121,.037*s,.136,.031],[0,.137,.017*s,.119,.03]],HIDE,CLOTH,'y',18,2)
            for dx in [-.075,.075]:
                bag.box([dx,.017,.058*s],[.023,.195,.023],'693c2e',CLOTH)
                bag.box([dx,-.01,.073*s],[.037,.035,.008],LUG,GOLD)
                bag.box([dx,-.01,.078*s],[.023,.024,.009],'844f31',CLOTH)
                for y in [-.048,.047,.071]:bag.ball([dx,y,.075*s],.0034,GILT,GOLD,seg=8)
            bag.ball([0,.053,.073*s],[.025,.025,.007],'b2361d',ENAMEL,seg=16)
            bag.ring([0,.053,.079*s],.019,.002,'f4a54b',GOLD,seg=18,sides=5)
            bag.tube([[-.012,.052,.081*s],[-.004,.046,.081*s],[.014,.062,.081*s]],.002,GILT,GOLD,5)
            for dx in np.linspace(-.104,.104,11):
                bag.bars([dx,-.071,.054*s],[dx+.008,-.071,.054*s],.0014,'e1b985',MATTE,5)
    m.bars([-.79,.888,-.228],[-.79,.888,.228],.074,'c8ad76',MATTE,22)
    for z in [-.126,.126]:
        m.bars([-.79,.888,z-.016],[-.79,.888,z+.016],.078,'573b30',CLOTH,22)
        m.box([-.79,.964,z],[.032,.008,.041],LUG,GOLD)
    for side in [-1,1]:
        m.bars([-.79,.888,.226*side],[-.79,.888,.233*side],.063,'f9dfac',MATTE,20)
        for r in [.015,.031,.043,.057]:
            m.ring([-.79,.888,.234*side],r,.0018,'926940',MATTE,seg=21,sides=5)
    m.bars([-.947,.803,0],[-.97,.803,0],.032,LUG,GOLD,20)
    m.ball([-.971,.803,0],[.012,.025,.025],'bb2c23',ENAMEL,seg=18)

def mainframe(m):
    seat=vec(-.266,.866,0)
    edge(m,BB,seat,.022)
    edge(m,BB,vec(.439,.775,0),.027)
    edge(m,seat,HEAD,.02)
    a,b=BB,vec(.438,.775,0)
    for f in [.38,.41,.45,.64]:
        m.bars(mix(a,b,f),mix(a,b,f+.012),.0276,GILT,GOLD,18)
    m.bars([BB[0],BB[1],-.073],[BB[0],BB[1],.073],.039,INKBLUE,ENAMEL,22)
    for side in [-1,1]:
        m.tube([[BB[0],.35,.029*side],[-.295,.349,.057*side],[-AX,R,.064*side]],[.014,.013,.009],BLUE,ENAMEL,10,4)
        m.tube([[-AX,R,.066*side],[-.471,.61,.056*side],[-.266,.884,.015*side]],[.009,.011,.012],BLUE,ENAMEL,10,3)
        m.bars([-.642,.343,.065*side],[-.618,.385,.063*side],.018,LUG,GOLD,8)
    m.bars(seat,[-.309,.996,0],.016,SILVER,METAL,14)
    m.bars([-.267,.86,0],[-.274,.89,0],.027,LUG,GOLD,14)
    m.tube([[-.402,.955,0],[-.339,.927,0],[-.234,.954,0],[-.19,.981,0]],.007,INKBLUE,METAL,8,4)
    for s in [-1,1]:
        theta=np.linspace(0,pi*7,34)
        spring=np.stack([-.386+.022*np.cos(theta),np.linspace(.94,.99,34),.063*s+.022*np.sin(theta)],1)
        m.tube(spring,.0045,WIRE,METAL,6)
    m.loft([[-.47,1,0,.006,.062],[-.45,1.,0,.029,.113],[-.391,1.003,0,.035,.118],
            [-.30,1,0,.029,.089],[-.216,.993,0,.024,.055],[-.147,.993,0,.015,.02],[-.14,.994,0,.004,.002]],OXBLOOD,CLOTH,'x',24,3)
    for s in [-1,1]:
        m.tube([[-.452,.99,.107*s],[-.391,.983,.109*s],[-.307,.977,.081*s],[-.216,.981,.048*s],[-.162,.987,.029*s]],.0027,'ecbb75',MATTE,6,4)
        for dx in [-.43,-.404,-.38]:m.ball([dx,.996,.116*s],.005,GILT,GOLD,seg=8)
    rear_rack(m)

def sprocket(m,x,y,z,r,teeth):
    for s in [-1,1]:
        m.ring([x,y,z+s*.006],r-.006,.006,'c29c58',GOLD,seg=teeth*2,sides=6)
    t=np.arange(teeth)*TAU/teeth
    radial=np.stack([np.cos(t),np.sin(t),0*t],axis=1)
    m.bars([x,y,z]+radial*(r-.009),[x,y,z]+radial*(r+.002),.0038,LUG,METAL,5)
    m.bars([x,y,z-.012],[x,y,z+.012],.025,SILVER,METAL,18)
    for a in np.arange(5)*TAU/5:
        m.bars([x,y,z],[x+(r-.009)*cos(a),y+(r-.009)*sin(a),z],.007,INKBLUE,METAL,8)

sep=float(np.linalg.norm((BB-REAR)[:2]))
base=atan2(BB[1]-REAR[1],BB[0]-REAR[0])
beta=np.arccos((small-big)/sep)
run=np.sqrt(sep*sep-(big-small)**2)
length=run*2+beta*big*2+(TAU-2*beta)*small
links=94
chain_dist=np.arange(links)*length/links

def chain_points(d):
    top=base+beta;bottom=base-beta
    def v(a):return np.stack([np.cos(a),np.sin(a)],axis=-1)
    result=np.zeros((len(d),3),dtype=F);result[:,2]=chain_z
    a=REAR[:2]+small*v(top);b=BB[:2]+big*v(top)
    c=BB[:2]+big*v(bottom);e=REAR[:2]+small*v(bottom)
    take=d<run;result[take,:2]=mix(a,b,(d[take]/run)[:,None])
    d=d-run;take=(d>=0)&(d<big*beta*2);result[take,:2]=BB[:2]+big*v(top-d[take]/big)
    d=d-big*beta*2;take=(d>=0)&(d<run);result[take,:2]=mix(c,e,(d[take]/run)[:,None])
    d=d-run;take=d>=0;result[take,:2]=REAR[:2]+small*v(bottom-d[take]/small)
    return result

class Bicycle:
    def __init__(self,mesh,rig,era=1):
        self.rig=rig
        with mesh.group(bone=rig.get('frame')) as m:mainframe(m)
        with mesh.group(bone=rig.get('steer')) as m:forks(m)
        with mesh.group(bone=rig.get('lamp')) as m:lantern(m)
        for x,key in [(AX,'fw'),(-AX,'rw')]:
            with mesh.group(bone=rig.get(key)) as m:
                hub(m,x,x>0,era)
        with mesh.group(bone=rig.get('cog')) as m:
            sprocket(m,-AX,R,chain_z,small,19)
        with mesh.group(bone=rig.get('prop')) as m:
            toe=vec(-.383,.031,-.276)
            m.ball(HINGE,.026,INKBLUE,METAL,seg=10)
            m.bars(HINGE,toe,.012,WIRE,METAL,9,.008)
            m.bars(mix(HINGE,toe,.15),mix(HINGE,toe,.837),.013,INKBLUE,ENAMEL,9)
            m.ball(toe,[.034,.013,.022],TYRE,DARK,seg=10)
        with mesh.group(bone=rig.get('crank')) as m:
            sprocket(m,*BB[:2],chain_z,big,48)
            for s in [-1,1]:
                m.bars(BB+[0,0,.118*s],BB+[CRANK*s,0,.118*s],.013,SILVER,METAL,10,r2=.009)
                m.bars(BB+[CRANK*s,0,.107*s],BB+[CRANK*s,0,.217*s],.008,INKBLUE,METAL,10)
        for s in [-1,1]:
            with mesh.group(bone=rig.get(('pedal',s))) as m:
                m.box([0,.0,0],[.113,.020,.106],'493831',DARK)
                m.box([0,-.001,.053*s],[.083,.014,.007],'ed9e39',GOLD)
                for i in range(4):m.box([-.043+i*.028,.012,0],[.007,.005,.107],SILVER,METAL)
        proto=Mesh()
        for s in [-1,1]:proto.box([0,0,.004*s],[length/links,.007,.0026],'4e4844',METAL)
        proto.bars([-.006,0,-.006],[-.006,0,.006],.0039,LUG,METAL,6)
        self.chainIds=[rig.get(('link',i)) for i in range(links)]
        mesh.add_batch(*proto.pack(),[I]*links,bones=self.chainIds)

    def pose(self,root,roll,crank,steering=0,tilt=0,stand=0):
        rig=self.rig
        rig.set('frame',root)
        turn=pivot(FRONT,ry(steering))
        rig.set('steer',root@turn)
        rig.set('lamp',root@turn@pivot(LAMP,rz(tilt)))
        rig.set('fw',root@turn@pivot(FRONT,rz(-roll)))
        rig.set('rw',root@pivot(REAR,rz(-roll)))
        rig.set('cog',root@pivot(REAR,rz(-crank*GEAR)))
        rig.set('prop',root@pivot(HINGE,rz(-1.29*(1.-stand))@rx(-.53*(1.-stand))))
        rig.set('crank',root@pivot(BB,rz(-crank)))
        pos={}
        for s in [-1,1]:
            pos[s]=BB+vec(s*CRANK*cos(crank),-s*CRANK*sin(crank),PEDAL_OFFSET*s)
            foot=.075*cos(crank-.42)*s-.039
            rig.set(('pedal',s),root@shift(pos[s])@rz(foot))
        p=chain_points(np.mod(chain_dist+crank*big,length))
        q=np.roll(p,-1,axis=0)
        d=norm(q-p)
        m=np.broadcast_to(I,(links,4,4)).copy()
        m[:,:3,0]=d;m[:,0,1]=-d[:,1];m[:,1,1]=d[:,0];m[:,:3,3]=(p+q)*.5
        data=root@m
        for k,i in enumerate(self.chainIds):rig.transforms[i]=data[k]
        return pos,turn
