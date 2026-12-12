"""A transit city built around a clock, and the lighthouse on the final headland."""
from props import *
from origins import rock_coast
from kinetics import emissary

def facade(m,r,variant):
    # The tower is a kit of broad Art Deco volumes with staggered cornices,
    # irregular lit windows and a continuous brass spine facing the canal.
    walls=['343649','3b3e58','454657','443755','424357','304758']
    col=rgb(r.choice(walls))*.72
    m.box([0.,.45,0.],[.246,.95,.223],col,ROCK)
    m.box([0,.493,.0],[.178,.982,.239],rgb(col)*1.08,ROCK)
    m.box([.006,.968,-.016],[.152,.109,.157],rgb(col)*.81,ROOF)
    m.box([-.019,1.035,-.021],[.096,.027,.088],'29414d',ROOF)
    if variant%3==0:
        m.bars([-.011,1.012,0],[-.011,1.226,0],.013,'a47756',GOLD,7,r2=.001)
        m.ball([-.011,1.226,0],.005,'fa594a',GLOW,seg=7,aux=1.1)
    for t in [.055,.243,.47,.689,.891,.941]:
        m.box([0,t,0],[.252,.007,.227],'776059',ROOF)
    warm=['eaaf65','e38b51','fbdf9a','ed7256']
    cool=['5dbcae','82eac2','6eb1ea','44a7ca']
    for side in [-1,1]:
        for dx in [-.111,-.091,-.078,.078,.091,.111]:
            m.box([dx,.425,.119*side],[.003,.91,.007],'a77f56',ROOF)
        for layer in range(18):
            ht=layer*.047+.062
            if (layer+variant)%6==0:
                m.box([0,ht,.125*side],[.148,.003,.004],r.choice(warm if side>0 else cool),GLOW,aux=.45)
            for i in range(-2,3):
                x=i*.027
                lit=r.random()>.56
                tint=r.choice(warm if variant%2 else cool) if lit else '202a40'
                m.box([x,ht+.018,.121*side],[.014,.018,.0023],tint,LIGHT if lit else ROOF,aux=r.uniform(.36,1.14))
        for i in [-1,1]:m.box([i*.124,.614,side*.07],[.003,.64,.005],r.choice(cool if variant%2 else warm),GLOW)

def gears(m,r,teeth,c,kind=GOLD,ring=True):
    m.ring([0,0,0],r,r*.047,c,kind,seg=teeth*3,sides=6)
    if ring:m.ring([0,0,0],r*.79,r*.015,'c79351',kind,seg=teeth*3,sides=6)
    for i in range(teeth):
        a=i/teeth*TAU;d=vec(cos(a),sin(a),0)
        m.box(d*r*1.047,[r*.101,r*.079,r*.09],c,kind,rz(a))
        if i%(teeth//6)==0:
            m.bars(d*r*.11,d*r*.971,r*.035,'95633b',kind,6)
            m.bars(d*r*.87-Z*.061,d*r*.87+Z*.061,r*.0124,'ffed97',GLOW,7)
    m.bars([0,0,-.12],[0,0,.12],r*.133,c,kind,12)

def sky_car(m,accent):
    m.loft([[-2.97,.13,0,.008,.008],[-2.13,.07,0,.31,.51],[-.39,.0,0,.39,.58],
           [1.69,.043,0,.32,.43],[2.34,.064,0,.131,.148],[2.48,.08,0,.01,.01]],'494959',ENAMEL,seg=10,flat=True)
    m.loft([[-1.12,.31,0,.012,.031],[-.48,.39,0,.18,.41],[.59,.409,0,.152,.37],[1.34,.275,0,.081,.206]],
           '40728f',GLASS,seg=10,flat=True)
    for s in [-1,1]:
        m.bars([-1.92,-.11,.54*s],[1.1,-.13,.53*s],.037,accent,GLOW,6,aux=.64)
        m.bars([1.45,.02,.411*s],[1.9,.014,.38*s],.045,'ffcc89',GLOW,6,aux=1.2)
        m.bars([-1.73,-.19,.389*s],[-10.56,-.17,.41*s],.079,accent,LIGHT,6,.007,aux=.33)

def city(world):
    m=world.solids;far=world.far;rail=world.route;r=world.rng
    deck='384958'
    roadbed(m,rail,-60.,180.,deck,'253443',.71,strip=False)
    for z,w,col,h in [(.03,.019,'82b4b6',.003),(1.55,.024,'86d5c8',.012),(1.66,.028,'c79173',.013),(1.96,.13,'283541',.012)]:
        for s in [-1,1]:ribbon(m,rail,-42.,155.,z*s,(z+w)*s,h,h,col,GLOW if w<.025 else METAL)
    for j,u in enumerate(np.arange(-33.,135.,2.34)):
        with platform(m,rail,u) as tile:
            tile.box([0,-.01,0],[.02,.023,4.079],'718286',METAL)
            for side in [-1,1]:
                tile.box([0,.029,1.884*side],[.88,.055,.12],'202b3c',ROOF)
                tile.box([-.11,.061,1.88*side],[.39,.014,.045],'ff9849',GLOW,aux=.36)
                if side<0:
                    tile.box([0,.35,side*2],[.082,.69,.081],'1d2e41',METAL)
                    tile.box([.0,.709,side*2.],[2.4,.067,.076],'263f54',METAL)
                    tile.box([.0,.748,side*2.],[2.41,.016,.016],'6fe7f0',GLOW,aux=.39)
                    tile.box([.0,.342,side*2.],[2.36,.022,.034],'4c7482',METAL)
    for j in range(9):
        proto=Mesh();facade(proto,r,j)
        placements=[]
        for k in range(13):
            height=r.uniform(13,66)
            x=r.uniform(-128.,196.);z=r.choice([-1.,1.])*r.uniform(45,109)
            if k%4==0:z=r.uniform(-46,-29)
            if k%7==0:x,z=r.uniform(142,218),r.uniform(-32,37)
            placements.append(shift([x,-3.43,z])@ry(r.uniform(-.26,.26))@scale([height*.84,height,height*.81]))
        replicate(far,proto,placements)
    from clockwork import escapement,express,ferry_lane
    express(world)
    ferry_lane(world,sky_car)
    for j,(s,y,z,radius) in enumerate([(14,7,-10,8),(46,6.9,-11,7.88),(87,9.64,-10.93,9.2)]):
        escapement(world,j,rail.point(s,z,y),radius,gears)
    for s in np.arange(-13,133,8.46):
        if -9.<s<13. or 24.<s<42. or 54.<s<105.:continue
        with platform(m,rail,s) as portal:
            for side in [-1,1]:
                portal.box([0,-4.8,side*3.14],[.36,20.4,.32],'294257',ROOF)
                portal.box([-.17,3.,side*2.966],[.042,4.81,.041],'fcc080',GLOW,aux=.31)
                portal.box([.21,3.,side*2.966],[.054,4.81,.047],'5ab5d8',GLOW,aux=.44)
                portal.beam([0,4.2,side*3.12],[0,5.37,side*1.86],.26,.35,'293343',ROOF)
            portal.box([0,5.37,0],[.35,.29,7.18],'293343',ROOF)
            portal.box([0,5.22,0],[.14,.022,5.9],'8ff8f3',GLOW,aux=.61)
    for s in [-14.,15.,50.,105.,122.]:
        with platform(m,rail,s) as gate:copper_arch(gate,3.33,.13,'657088','6acbe5',lit=True)
    world.airborne(24,11290,['7a8da5','6280a9','d8ab7f','9cbccb'],.55)
    world.airborne(25,540,['ff735b','57d4ef'],.02)

def window(m,x,y,z,size,light=False):
    with m.group(shift([x,y,z])@scale(size)) as f:
        f.box([0,.0,0],[.54,.903,.081],'543b33',TIMBER)
        f.box([0,.0,.051],[.46,.745,.031],'ffae57' if light else '465a67',GLOW if light else GLASS,aux=.22)
        for dx in [-.24,0,.24]:f.box([dx,.0,.084],[.026,.81,.026],'f2dbac',TIMBER)
        for yy in [-.387,-.058,.387]:f.box([0,yy,.088],[.49,.027,.023],'e1b98c',TIMBER)
        f.box([0,-.452,.063],[.66,.081,.21],'bd8661',ROCK)

def signal_tower(m,height):
    h=height
    for y,rr,hh,tint in [(0,.243,.074,'826c5a'),(.074,.224,.038,'ccaa87'),(.112,.209,.116,'b23c28'),
                          (.228,.194,.234,'ffedc9'),(.462,.166,.135,'c9472e'),(.597,.15,.121,'f7e8c5'),(.718,.136,.032,'8a5846')]:
        m.bars([0,h*y,0],[0,h*(y+hh),0],h*rr,tint,ROCK,32,h*(rr-.121*hh))
    for y in [.075,.113,.229,.461,.718,.738]:
        rr=h*(.238-.144*y)
        m.ring([0,h*y,0],rr,.049,'a37b54',ROCK,'y',68,8)
    for index,(y,r) in enumerate([(.18,.206),(.323,.184),(.541,.157),(.664,.141)]):
        for j in range(4):
            with m.group(ry((j+.5*index)*pi/2)) as g:
                window(g,0,h*y,h*r,.95,index%2==1)
    m.bars([0,.743*h,0],[0,.765*h,0],h*.195,'704d38',ROCK,36)
    m.bars([0,.766*h,0],[0,.786*h,0],h*.181,'eed0a5',ROCK,36)
    for i in range(28):
        a=i*TAU/28
        b=vec(cos(a),0,sin(a))*.172*h
        m.bars(b+UP*h*.779,b+UP*h*.847,.025,'533531',METAL,8)
    for y in [.807,.845]:
        m.ring([0,h*y,0],.172*h,.031,'423943',METAL,'y',56,7)
    for k in range(12):
        a=k*TAU/12
        p=vec(cos(a),0,sin(a))*.106*h
        m.bars(p+UP*h*.784,p+UP*h*.943,.059,'54403c',METAL,8)
    for y in [.789,.802,.893,.94]:
        m.ring([0,h*y,0],.106*h,.039,'7e5d49',METAL,'y',36,8)
    m.bars([0,.94*h,0],[0,1.033*h,0],h*.139,'a93f2b',ROOF,24,.071,True)
    m.ring([0,.94*h,0],h*.14,.056,'3e4041',ROOF,'y',36,8)
    m.bars([0,1.025*h,0],[0,1.147*h,0],.071,'885736',GOLD,8,.022)
    m.ball([0,1.1*h,0],.122,'d7ab63',GOLD,seg=12)
    m.box([.28,h*1.123,0],[.56,.017,.029],'442e27',ROOF)
    m.poly([[.59,h*1.123,0],[.41,h*1.137,0],[.41,h*1.109,0]],'ac4327')

def beacon_point(route):
    return route.point(route.length+9.25,-5.29,-.54)

def home_mast(m,p):
    with m.group(shift(p)) as o:
        o.bars([0,-.2,0],[0,5.55,0],.067,'8c563b',TIMBER,8,.044)
        flag(o,5.36,1.89,.71,'ce4428','ffc772',True)
        o.bars([0,4.33,-.05],[0,4.33,.91],.032,'4f4036',TIMBER,6)
        o.bars([0,4.1,.83],[0,4.34,.83],.013,'4f4036',ROPE,6)
        o.bars([0,3.71,.83],[0,4.11,.83],.14,'ffc362',GLOW,10,aux=.57)
        for y in [3.71,4.10]:o.bars([0,y,.83],[0,y+.045,.83],.161,'80543c',ROOF,10)

def beacon(world):
    from coastal import isles
    from anchorage import garden
    r=world.rng;route=world.route;m=world.solids;far=world.far
    roadbed(m,route,-45.,route.length+16.,'b17c59','785342',1.1)
    planks(m,route,-42,route.length-18.,['9f704c','a6774f','b77d4e','935e41'],r,.31,rope=True)
    raised_arc(m,route,-42.,route.length+10,'665043',9.,-6.8)
    masonry(m,route,route.length-18,route.length+16,r,['c28c65','b48061','ac7e5c','c09065'])
    # Last quay and foundation. The road arrives almost level with the keeper's door.
    at=beacon_point(route)
    world.beacon=at+UP*(.87*16.)
    garden(world)
    for j in range(25):
        x,z=r.uniform(-7.,12.),r.uniform(-6.,8.8)
        bluff(far,at[0]+x,-7.18,at[2]+z,r.uniform(3.,6.8),r.uniform(10.1,12.61),r.uniform(3.,6.4),
              r.choice(['7a5546','51454b','886858']),r,12,8,0.,True,'67734c')
    m.bars([at[0],-7.,at[2]],at,.0+7.15,'554b49',ROCK,27,6.8,True)
    m.bars(at,at+UP*.24,6.95,'99705c',ROCK,29,6.91,True)
    m.bars(at+[6.,-13.,5.],at+[6.,.31,5.],6.54,'624949',ROCK,18,5.26,True)
    m.bars(at+[6.,.31,5.],at+[6.,.46,5.],5.71,'ab8656',ROCK,18,5.65,True)
    with platform(m,route,route.length+14.3) as hut:
        hut.box([0,1.18,-.062],[3.67,2.36,3.5],'e3bc8e',ROCK)
        for sign in [-1,1]:
            hut.box([.985*sign,2.68,0],[2.39,.16,4.1],'923c2c',ROOF,rz(-sign*.416))
        hut.box([-.87,1.06,1.77],[.8,2.12,.066],'356061',TIMBER)
        window(hut,.64,1.4,1.765,.94,True)
        hut.box([.76,3.05,-.79],[.56,1.68,.54],'98715a',ROCK)
    with m.group(shift(at)@ry(.28)) as building:signal_tower(building,16.)
    def lamp(t,local):
        return shift(world.beacon)@ry(2.4*(t-136.35))
    with world.animated('beaconLens',lamp) as lens:
        lens.ball([0,0,0],[.98,.99,.98],'ffe387',32,seg=32)
        for j in range(13):
            lens.ring([0,-.94+j*.154,0],1.14-.18*abs(j-6)/6,.057,'ffb657',32,'y',40,8)
        lens.bars([0,-1.25,0],[0,-.91,0],.85,'695a41',GOLD,18)
    emissary(world,world.beacon)
    for s in [-29.,1.,14.,27.,40.,53.,66.,81.,94.]:
        home_mast(m,route.point(s,-2.1))
    for s in [-4.,17.,58.,69.]:
        with platform(m,route,s) as arch:copper_arch(arch,3.67,.176,'91664f','efb65f')
    for j in range(6):
        p=route.point(route.length-11+j*4.,-2.21)
        m.bars(p-UP*.25,p+UP*.66,.073,'776049',TIMBER,10,.061)
        m.ring(p+UP*.46,.072,.014,'d0ba95',ROPE,'y',14,5)
        if j:
            m.tube([last+UP*.46,(p+last)*.5+UP*.23,p+UP*.46],.024,'8f7654',ROPE,7,5)
        last=p
    for j in range(15):
        x=r.uniform(-16,158);z=r.choice([-1,1])*r.uniform(15,61)
        with far.group(shift([x,-4.34,z])@ry(r.uniform(-.61,1.28))@scale(r.uniform(.87,1.56))) as boat:
            boatshell(boat,cream=r.choice(['ddb286','ffaa61','d19250']))
    rock_coast(far,r,218,-78,['594b53','8e6e64','9e6b4e'],None,23)
    isles(far,-4.25,[(54.,-41.,6.7,12.4,6.),(34.,-39.,5.2,18.,4.43),(79.,-55.,6.7,10.,6.),
           (118.,-36.,7.6,11.2,5.),(137.,-36.,5.,14.,5.),(87.,23.,5.1,12.2,6.2),
           (153.,-12.,6.,14.,4.7)],[(44.,-43.,9.4,11.2),(127.1,-38.,9.73,8.9)],547)
    for j in range(17):
        bluff(far,r.uniform(-27,160),-8.,r.uniform(-90,-31),r.uniform(1.9,8.2),r.uniform(6.,20.),r.uniform(2.,5.61),
              '604b51',r,12,6,.39)
    world.flock(64.,113.,22,True)
    for i in range(31):
        target=world.beacon
        angle=i*2.39996
        dist=r.uniform(3.5,17.)
        elevation=r.uniform(-6.,3.)
        velocity=r.uniform(.54,1.24)
        def circle(t,local,dist=dist,x=angle,v=velocity,y=elevation):
            phase=x+.27*local*v
            pos=target+vec(dist*cos(phase),y+.96*sin(phase*1.6)+.36*sin(x+2.7*t),dist*sin(phase))
            return shift(pos)@ry(-phase-pi/2)@rx(.28*sin(x+t*.92))@scale([.79,.83+.44*sin(5*t+x),.78])
        with world.animated(('swallows',i),circle) as bird:
            seabird(bird);seabird(bird,part='feathers')
    world.airborne(25,1155,['ffeb9e','ffc462','ffd2a2'],.019)
