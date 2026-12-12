"""Basalt cave, tide flats and the sun court."""
import random
from props import *

def tell_wall(m,rail):
    r=random.Random(1232)
    ochre,iron,cream='8e3c26','65291f','e6b26c'
    # Natural facets overlap the edges of the painted portion like rock scales.
    with m.group(shift([7.1,0,-3.03])) as w:
        w.box([0.,2.,-.5],[36.,8.,.94],'bd865e',ROCK)
        seal(w,[1.5,2.14,.007],.266,'e4a958',iron)
        carving(w,.0,.79,.023,1.17,iron)
        if rail.era==9:
            # A final addition to the prehistoric panel: the destination and
            # the very small lamp now hanging from the drawn handlebar.
            x=1.14;u=.225
            w.poly([[x-u,.73,.023],[x+u,.73,.023],[x+.085,1.75,.023],[x-.085,1.75,.023]],iron)
            w.box([x,1.775,.024],[.39,.061,.02],iron)
            w.box([x,1.88,.024],[.212,.17,.02],'ffbd62',GLOW,aux=.65)
            for side in [-1,1]:
                w.bars([x+.131*side,1.82,.024],[x+.122*side,1.966,.024],.013,iron)
            w.poly([[x-.21,1.958,.031],[x,2.09,.031],[x+.22,1.958,.031]],iron)
            w.tube([[x+.17,1.913,.038],[x+.31,1.968,.038],[x+.38,1.99,.038]],.013,cream,MATTE,5)
            w.bars([.445,1.61,.025],[.445,1.69,.025],.043,'ffcc71',GLOW,8,aux=.46)
        for x,s in [(-8.,.51),(-6.35,.61),(-3.17,.98),(-1.81,.72),(2.82,.68),(4.41,.86),(5.13,.52),
                    (7.66,.68),(11,.58),(12.2,.52)]:
            antelope(w,x,1.26+.26*sin(x*2),.017,s,-1 if x>0 else 1,ochre)
        for x in (-7.,-4.7,-4.18,-1.2,1.84,3.6,6.51,9.,13.7):
            hiker(w,x,.73+.23*cos(x*3.26),.01,r.uniform(.65,1.),1 if x<0 else -1,iron)
        for x in [-2.45,-1.7,2.2,5.9,7.9,11.5]:
            with w.group(shift([x,2.60+.23*sin(x*3),.009])@rz(.16*sin(x))) as palm:
                palm.ball([0,0,0],[.074,.097,.012],ochre,seg=12)
                for j in range(-2,3):
                    palm.tube([[j*.022,.028,0],[j*.051,.114-.01*j*j,0],[j*.063,.219-j*j*.025,0]],
                              [.021,.014,.010],ochre,MATTE,6,3)
        for j in range(96):
            px=r.uniform(-8,14)
            if abs(px)<.94:continue
            py=r.choice([.48,2.93])+.144*sin(px*.83)+r.uniform(-.042,.042)
            w.ball([px,py,.011],[.021,.022,.007],r.choice([ochre,cream,iron]),seg=7)
        for j in range(114):
            x=r.uniform(-12,18)
            h=r.uniform(.17,.95)
            y=r.choice([-.41,3.85])
            rough_sphere(w,[x,y,-.43],[r.uniform(.1,1.26),h,r.uniform(.4,.87)],r.choice(['785040','80513a','94613d','b37a51']),r,8,.17,ROCK)
        for j in range(55):
            x=r.uniform(-6,14)
            if abs(x)<.95:continue
            y=r.uniform(.0,3.3)
            w.tube([[x,y,.02],[x+.099,y+.08,.02],[x+.12,y+.116,.02],[x+.19,y+.18,.02]],
                   [.0018,.003,.002,.0001],'9e6347',ROCK,5)
    for layer in range(2):
        for i in range(16):
            x=-6+i*3.28
            if layer==0:
                p=[x,4.92+r.uniform(-.21,.3),-1.78]
                d=[3.4,r.uniform(.97,1.43),r.uniform(3.,4.7)]
            else:
                if x<23:continue
                p=[x,r.uniform(.4,2.1),-3.9]
                d=[2.66,3.37,r.uniform(.9,1.68)]
            rough_sphere(m,p,d,random_color(r,['865036','a06342','a66945','8c5a45']),r,9,.24,ROCK)
    for x in [-3.,4.6,15.8,26.,35.2,42.6]:
        bluff(m,x,-2.5,4.3,r.uniform(1.33,2.31),8.45,r.uniform(.86,1.55),'996343',r)
    for i in range(45):
        s=r.uniform(0,46)
        if s<14:continue
        z=r.choice([-1,1])*r.uniform(2.9,3.44)
        rough_sphere(m,rail.point(s,z,.25),[r.uniform(.16,.84),r.uniform(.31,.93),.69],'896448',r,7,.29,ROCK)

def rock_coast(m,r,span,zbase,colors,cap=None,count=23):
    for i in range(count):
        x=r.uniform(-span,span+73.);z=zbase-r.uniform(1.,85.)
        h=r.uniform(10,29.)*(1. if i%5 else 1.61)
        w=r.uniform(2.6,12.3)
        bluff(m,x,-7.,z,w,h,w*r.uniform(.39,1.3),r.choice(colors),r,11,7,r.uniform(-.47,.4),True,cap)
        for j in range(2):
            bluff(m,x+r.uniform(-1.8,1.8)*w,-6.6,z+.31*w,w*.48,h*r.uniform(.38,.77),w*.34,
                  r.choice(colors),r,10,5,.17,True,cap)

def tide_stack(m,p,r,h,col):
    x,y,z=p;w=h*r.uniform(.18,.42)
    bluff(m,x,y,z,w,h,w*.85,col,r,15,10,lean=-.24,cap='736647')
    for i in range(6):
        a=i*TAU/6+r.uniform(-.34,.34)
        bluff(m,x+w*cos(a),y,z+w*sin(a),w*.45,h*r.uniform(.21,.73),w*.49,r.choice(['914c32','6f5040','b6754b']),
              r,9,6,.03)

def dawn(m,far,rail,r):
    from coastal import isles
    roadbed(m,rail,-35,128,'ce9a62','825333',.91)
    rock_scatter(m,rail,-12,66,270,r,['996544','cf9967','bc8451'],-.33,.56,.204)
    flora(m,rail,-15,78,11900,['dda651','e4af5b','786d39','aa8131'],426,.17,.39,-.18)
    for k in range(4):
        z=-r.uniform(.2,1.4)
        ribbon(m,rail,-11.,88,z,z+.028,.007,.007,'b48358',ROAD)
    for s in np.arange(-37,120,3.1):
        x,y,z=rail.point(s);w=r.uniform(1.87,2.27)
        bluff(m,x,-9,z,w,8.35+y,w*1.05,r.choice(['92523d','a36849','7e5237']),r,11,7,0)
    rock_coast(far,r,167,-60,['804939','99694b','754338','ad744e'],'7f704e',16)
    for x,z,h in [(-18,-20,20),(9,-56,22),(56,-21,16),(67,-36,24),(94,-41,28),(-16,29,17),(102,14,20)]:
        tide_stack(far,[x,-11,z],r,h,'ad7656')
    isles(far,-5.9,[(5,-47,6.3,16,8.),(17,-52,6.1,9.2,6.2),(37.1,-48,7.,12.,5.),
         (49,-31,4.8,8.,4.),(60.,-22.,6.3,16.,5.),(83.,-42.,6.4,19.,7.4),(-13.,-26.,5.1,14.,3.)],
         [(27.,-53.,9.77,8.88),(74.,-42.,10.1,12.48)],936)
    for i in range(2):
        s=[-16,-8.,25.81][i]
        with platform(m,rail,s) as b:
            copper_arch(b,3.58 if i!=3 else 5.,.243,'91603e','eab969',lit=i==3)
    for s in [-26,-11,6,14,22,34,41,59,66,76]:
        for side in [-1,1]:
            if side>0 and -7<s<58:continue
            p=rail.point(s,side*2.)
            m.bars(p-UP*.25,p+UP*1.19,.109,'6c4730',TIMBER,10,.091)
            for h in [.94,1.01,1.13]:m.ring(p+UP*h,.101,.013,'d0ae73',ROPE,'y',seg=14,sides=5)
            if int(s)%3 and s!=14:
                m.bars(p+UP*1.06,p+UP*3.76,.033,'805337',TIMBER,9,.021)
                with m.group(shift(p)) as pole:flag(pole,3.68,1.6,.47,'b44223','efb858',True)
    for i,(x,z,yaw) in enumerate([(-8,-18,-.61),(22,-38,.63),(33,-22,.57),(55,-32,.26),(83,-76,-.95)]):
        with far.group(shift([x,-5.94,z])@ry(yaw)@scale(1.56 if i in (0,1,4) else .91)) as boat:
            boatshell(boat,cream='ecb476' if i%2 else 'ffdb9e')

def desert_pavilion(m,w,h,d,colors):
    m.box([0,h*.5,0],[w,h,d],colors[0],ROCK)
    for y,fac in [(0,.09),(.36,.04),(.85,.04),(.92,.045),(1.,.09)]:
        m.box([0,h*y,0],[w+.3,h*fac,d+.4],colors[1 if y in (0,1) else 2],ROCK)
    for i in range(8):
        m.box([(i-3.5)*w/8,h*1.10,0],[w*.056,h*.11,d*.92],colors[1],ROCK)

def palm(m,seed):
    r=random.Random(seed)
    m.tube([[0,0,0],[-.049,.32,.007],[.05,.74,.035],[.029,1.,0]],[.036,.028,.023,.023],'69523b',TIMBER,9,4,True)
    for i in range(16):
        a=i*2.398;u=vec(cos(a),0,sin(a));v=np.cross(UP,u)
        length=r.uniform(.29,.51)
        col=r.choice(['296458','4a7955','37705a','62854b','7b994d'])
        sag=r.uniform(.085,.44);sway=r.uniform(.27,.41)
        tip=vec(.029,1.,0)
        q=np.linspace(0,1,15)[:,None]
        spine=tip+q*length*u+(q*sway-sag*q*q*1.36)*UP
        for j in range(1,len(spine)):
            scale=.097*sin(pi*j/16)**.67
            for side in [-1,1]:
                point=spine[j]+scale*(side*v-.48*UP+.6*u)
                m.poly([spine[j],spine[j-1],point],col,LEAF,True,.045)
        m.tube(spine,.0028,'a19b5b',TIMBER,5)

def solar_column(seed):
    m=Mesh();r=random.Random(seed)
    ochre=r.choice(['c17b4c','d7a467','be825b'])
    m.bars([0,-.4,0],[0,10,0],1.38,ochre,ROCK,24,r2=1.03,flat=True)
    for h,rad,height,col in [(0,1.66,.48,'906341'),(.51,1.58,.21,'d7aa66'),(.78,1.49,.18,'9e5436'),
                             (1.12,1.42,.14,'427573'),(6.90,1.216,.44,'25545b'),(7.39,1.191,.232,'c7532f'),
                             (7.78,1.14,.09,'d3a047'),(8.05,1.15,.43,'32605e'),(9.36,1.21,.31,'94432c')]:
        m.bars([0,h,0],[0,h+height,0],rad,col,ROCK,24,flat=True)
        m.ring([0,h,0],rad,.047,'e5b369',GOLD,'y',seg=32,sides=6)
    m.bars([0,9.51,0],[0,11.06,0],1.03,'38706e',ROCK,20,1.84,True)
    for i in range(16):
        a=i*TAU/16;u=vec(cos(a),0,sin(a))
        v=np.cross(UP,u)
        p=u*1.85+UP*11.03
        m.poly([p-v*.27,p+v*.27,u*1.098+UP*9.65],('d3ac72' if i%2 else '7ba48a'),MATTE)
        m.bars(u*1.51+UP*.88,u*1.22+UP*6.89,.024,'915837',ROCK,5)
    m.box([0,11.43,0],[3.65,.86,3.65],ochre,ROCK)
    return m

def court(m,far,rail,r):
    from procession import bearer,ornaments,lintels
    lintels(m,rail)
    sand='deb579';rouge='bf5736';blue='225869';ochre='c98b57'
    roadbed(m,rail,-60.,145.,'997047','946043',1.51,half=7.6,strip=False)
    masonry(m,rail,-20,100,r,['d4a372','d3a576','d7ac79','dbb383'],half=6.39,span=1.41)
    for side in [1,-1]:
        for z,c in [(2.75,rouge),(2.87,blue),(2.98,ochre),(3.13,blue)]:
            ribbon(m,rail,-20,122,z*side,(z+.087)*side,.011,.011,c,MATTE)
    proto=solar_column(265)
    transforms=[]
    for s in np.arange(-18,107,6.26):
        for j in [-1,1]:
            if j==1 and (s<14 or 25<s<44 or s>58):continue
            pos=rail.point(s,5.91*j)
            transforms.append(shift(pos))
    replicate(m,proto,transforms)
    for sign in [-1,1]:
        for s in np.arange(-18,101,6.26):
            p=rail.point(s,5.91*sign)
            m.box(p+[2.85,12.32,0],[6.4,.92,3.08],ochre,ROCK)
            m.box(p+[2.85,12.97,0],[6.48,.40,3.41],blue,ROCK)
    for s in [1.2,22.,49.,74.]:
        block=rail.point(s)
        with m.group(shift(block)) as b:
            for j in [-1,1]:
                extent=13.7 if j>0 and s in [1.2,74.] else 10.2
                b.box([0,5.44,extent*j],[3.7,15.,12.1],ochre,ROCK)
                b.box([0,13.13,extent*j],[4.1,.68,12.26],blue,ROCK)
            b.box([0,11.4,0],[3.4,2.2,9.05],'b9794d',ROCK)
            for scaleX in [-1,1]:seal(b,[1.79*scaleX,11.42,0],1.26,'edb441','713b23','x',28,GOLD)
        if s in [22.,49.]:
            with m.group(shift(block+[2.68,0,0])) as b:copper_arch(b,7.38,.203,blue,'f4c063')
    # Monumental procession frieze. The little courier appears among the porters.
    for start in [13,43,64]:
        p=rail.point(start,-3.92)
        with m.group(shift(p)) as f:
            f.box([0,3.14,-.44],[14.5,6.58,.87],sand,ROCK)
            for y,h,tone in [(.42,.12,blue),(.67,.055,rouge),(1.07,.091,blue),(4.41,.08,blue),(5.28,.21,blue),(5.67,.11,rouge),(6.17,.52,ochre)]:
                f.box([0,y,.019],[14.46,h,.045],tone,ROCK)
            for i in range(15):
                x=(i-7)*.941
                seal(f,[x,4.83,.045],.296,rouge,blue,'z',9)
                f.poly([[x-.30,.76,.046],[x+.30,.76,.046],[x,.993,.046]],rouge)
            for i in [-3,-2,2,3]:
                x=i*1.78
                bearer(f,x,1 if x<0 else -1,i,blue if i%2 else rouge)
            carving(f,0,1.29,.064,1.96,blue)
            ornaments(f)
    for side in [-1,1]:
        for i in range(12):
            s=r.uniform(-60,172)
            x=s+r.uniform(-4,4);z=side*r.uniform(23.,60.)
            with far.group(shift([x,-4,z])@ry(.056)) as o:
                desert_pavilion(o,r.uniform(5.,16.),r.uniform(5.,15.),r.uniform(6.,17.),[sand,ochre,blue])
    for i in range(3):
        palmTree=Mesh();palm(palmTree,128+i)
        transforms=[]
        for j in range(21):
            s=r.uniform(-42,151);sign=r.choice([-1.,1.])
            z=r.uniform(12,32)*sign
            transforms.append(shift([s,-2.35,z])@ry(r.random()*6.2)@scale(r.uniform(6.,17.)))
        replicate(far,palmTree,transforms)
    for i in range(6):
        x=28+i*24;y=-6.;z=-83+r.uniform(-15,13);h=r.uniform(11,44.)
        far.bars([x,y,z],[x,y+h,z],h*.757,ochre,ROCK,4,.12,True)
    rock_coast(far,r,215,-96,['b97c55','b06645','ad6434'],None,31)
    for k in range(75):
        s=r.uniform(-22.,97.)
        sign=r.choice([-1,1])
        if sign>0 and (s<14. or s>56.):sign=-1
        with m.group(rail.place(s,.014,sign*r.uniform(3.3,4.2))) as a:
            if k%3:
                a.loft([[0,0,0,.123,.123],[0,.24,0,.231,.231],[0,.47,0,.18,.18],
                        [0,.51,0,.085,.085],[0,.601,0,.08,.08]],r.choice(['b86644','b06541','9b512c']),MATTE,'y',12,2)
                a.ring([0,.6,0],.088,.014,sand,MATTE,'y',18)
            else:
                a.box([0,.38,0],[.48,.76,.43],sand,ROCK)
                seal(a,[0,.44,.217],.18,blue,ochre)

def make(world):
    m=world.solids;far=world.far;rail=world.route;r=world.rng
    if rail.era in (0,9):
        roadbed(m,rail,-28,98,'a77a56','74503c',1.32,half=3.5)
        tell_wall(m,rail)
        rock_scatter(m,rail,-13,55,368,r,['b47348','b5835c','926143'],offset=-.61,amplitude=.12)
        rock_coast(far,r,110,-47,['ad6545','8f5840','844835'],'96764a',19)
        with platform(m,rail,43.25) as portal:copper_arch(portal,3.23,.26,'966441','d99c50',lit=True)
        for z in [-2.,2.]:
            for s in [47,53,62,73]:
                with platform(m,rail,s,z) as pole:
                    pole.bars([0,-.75,0],[0,3.98,0],.077,'664236',TIMBER,11,.036)
                    flag(pole,3.93,1.63,.53,'b44223','efb858',True)
        flora(m,rail,40.,83.,7350,['b47041','eda448','6e7036','9d883b'],399,.24,.62,-.17)
        for x,z,h in [(65,-32,19),(72,19,17),(93,-9,14),(111,-41,26)]:
            tide_stack(far,[x,-9,z],r,h,'ad7656')
        world.airborne(25,2375,['ffc062','eb9156','795844'],.019)
    elif rail.era==1:
        dawn(m,far,rail,r)
        world.flock(0,43,9)
        world.airborne(25,710,['ffd79f','fff1b9','dd8a43'],.018)
    else:
        court(m,far,rail,r)
        from mural import drawing
        drawing(world)
        world.airborne(25,1405,['ffdaa6','ffaa51','c87036'],.017)
