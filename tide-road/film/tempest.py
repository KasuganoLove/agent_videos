"""The broken causeway and the night-sky passage."""
from props import *
from origins import rock_coast
from kinetics import emissary, tire_wash

def rollers(m,r):
    """Continuous Gerstner patch. Densest sampling is under the airborne shot."""
    x=np.r_[np.linspace(-156,-10,97,endpoint=False),np.linspace(-10,26,104,endpoint=False),
            np.linspace(26,80,416,endpoint=False),np.linspace(80,112,98,endpoint=False),np.linspace(112,241,95)]
    z=np.r_[np.linspace(-162,-38,97,endpoint=False),np.linspace(-38,-17,65,endpoint=False),
            np.linspace(-17,9,232,endpoint=False),np.linspace(9,28,55,endpoint=False),np.linspace(28,132,77)]
    x,z=np.meshgrid(x,z)
    p=np.stack([x,x*0.-6.7,z],-1)
    n=np.empty_like(p);n[...]=UP
    m.grid(p,'1b515d',28,flat=True,n=n)
    rng=np.random.default_rng(5837)
    count=21500
    origins=rng.uniform([-16,-6.7,-24],[128,-6.7,9],(count,3))
    tri=rng.uniform(.35,1.24,(count,1,1))*np.array([[-.011,.047,.03],[-.029,-.013,-.008],[.069,.003,.009]])
    m.add(np.repeat(origins,3,axis=0),np.arange(count*3),'b5dfe6',29,n=tri,aux=np.repeat(rng.random(count),3))

def wreck(m,base,angle,seed):
    r=random.Random(seed)
    with m.group(shift(base)@ry(.38)@rz(angle)) as boat:
        # Splintered frames, sailor's knots, listing masts and broken rigging.
        boat.loft([[-8.,2.02,0,.052,.11],[-6.8,1.21,0,1.11,1.53],
                   [-4.,.414,0,1.32,2.19],[2.,.61,0,1.76,2.31],[6.,1.083,0,1.31,1.54],
                   [8.,2.77,0,.1,.043]],'253645',TIMBER,'x',13,2,True)
        for i,dx in enumerate([-4.9,.04,4.1]):
            h=[9.32,14.3,6.5][i]
            mast=vec(dx,h,0.)
            boat.bars([dx,.1,0],mast,.21,'1b2931',TIMBER,9,.126)
            for y in [h*.63,h*.85]:
                boat.bars([dx-2.,y,0],[dx+2.,y,0],.074,'334451',TIMBER,7)
                for k in range(3):
                    p=vec(dx-.15,y+k*.064,0)
                    boat.ring(p+[.15,0,0],.19,.026,'918977',ROPE,'y',11,5)
            for k in [1,-1]:
                boat.tube([mast-UP*.26,[dx+k*1.83,h*.57,0],[dx+k*3.41,1.2,.4]],.031,'30343e',ROPE,6,3)
            if i==1:
                with boat.group(shift([dx,0,0])) as pole:flag(pole,h-.11,3.11,.91,'b2281c','e79450',True)
                cloth='6e7a79'
                for j in range(6):
                    u=-1.95+j*.61
                    boat.poly([(u+dx,h*.85,.0),(dx+u+.55,h*.85,.0),(dx+u+r.uniform(-1.8,-.78),h*r.uniform(.64,.84),.3)],cloth,CANOPY,aux=.72)

def storm(world):
    m=world.solids;far=world.far;route=world.route;r=world.rng
    boards=['836956','746058','73635a','554c44','54515a','625758']
    s0=route.gap0;s1=route.gap1
    for a,b in [(-35,s0),(s1,135)]:
        planks(m,route,a,b,boards,r,length=.34,rope=False)
        for s in np.arange(a+1.1,b,3.73):
            for side in [-1,1]:
                z=(route.half-.14)*side
                p=route.point(s,z)
                m.bars([p[0],-10,p[2]],p+UP*.48,.19,'474442',TIMBER,9,.116)
                m.bars(p+UP*.19,p+UP*.21,.126,'9b866a',ROPE,10)
                m.bars(p+UP*.31,p+UP*.35,.123,'96836e',ROPE,10)
                m.bars(p-UP*.54,p+UP*.3,.107,'3d3735',TIMBER,10)
                if s+3.73<b:
                    q=route.point(s+3.73,z)
                    m.beam(p-UP*2.92,q-UP*.3,.154,.106,'594f47',TIMBER)
                    m.beam(p-UP*.33,q-UP*2.97,.119,.107,'403736',TIMBER)
                    m.tube([p+UP*.25,(p+q)*.5-UP*.03,q+UP*.25],.021,'655249',ROPE,6,5)
    for j in range(2):
        s=[s0,s1][j]
        sign=[1,-1][j]
        for i in range(32):
            x=r.uniform(.12,.88)
            z=r.uniform(-1.86,1.86)
            a=route.side(s-sign*.19,z,-.093)
            b=route.side(s+sign*x,z+r.uniform(-.06,.06),-.11-x*r.uniform(.12,.85))
            m.tube([a,b],[r.uniform(.042,.079),.004],r.choice(boards),TIMBER,5)
        for side in [-1,1]:
            p=route.side(s,1.67*side)
            m.bars([p[0],-9,p[2]],p+UP*.26,.2,'46413a',TIMBER,9,.164)
            m.tube([p+UP*.21,p+vec(sign*.7,-.89,.04),p+vec(sign*.6,-2.36,.11),p+vec(sign*.15,-3.56,.24)],
                   .029,'80705b',ROPE,8,5)
    for j,s in enumerate([-8,6,17,30,42.,60.2,72.,95.,105.,117.]):
        with platform(m,route,s) as arch:
            for side in [-1,1]:
                h=4.4+r.uniform(-1.,2.)
                if side>0 and s in (6,30,42.,60.2):continue
                arch.bars([0,-10,2.19*side],[0,h,side*2.19],.232,'443e3d',TIMBER,9,r2=.133)
                for hh in [.53,h-.27,h-.19,h-.13]:
                    arch.bars([0,hh,side*2.19],[0,hh+.053,side*2.19],.167,'85735d',ROPE,10)
                if side<0:
                    with arch.group(shift([0,0,side*2.19])) as pole:flag(pole,h-.24,1.79,.53,'942d22','c7784e',True)
            if s in [6,30,72.,95.]:
                if s in (6,30):arch.box([0,3.36,-1.727],[.35,.262,1.73],'4b4241',TIMBER,rx(.247))
                else:arch.box([0,3.36,0],[.35,.262,5.16],'4b4241',TIMBER)
            if s in [17,95.]:
                arch.ring([0,2.94,0],3.642,.21,'524a42',ROCK,'x',62,10,(-1.61,2.782))
    with far.group(scale([1.,.409,1.])@shift([0.,-9.,0.])) as coast:
        rock_coast(coast,r,190,-68,['364251','253345','3a4554'],None,18)
    for x,z,h in [(12,-12,23),(32,-17,24),(67,-49,21),(72,-21,23),(102,-6,24),(131,6,36),(-23,12,28),(126,27,41)]:
        bluff(far,x,-10,z,r.uniform(3.,6.2),h,3.4,'334353',r,21,16,.53)
    wreck(far,[68.,-7.86,-26.66],.54,563)
    wreck(far,[104.,-7.21,21.31],-.36,583)
    random_rocks=random.Random(499)
    for i in range(57):
        x=random_rocks.uniform(-10,98)
        z=random_rocks.choice([-1.,1.])*random_rocks.uniform(16,53)
        if 39<x<62 and z<0:continue
        h=random_rocks.uniform(2.3,10.)
        w=random_rocks.uniform(1.44,4.43)
        for k in range(4):
            bluff(far,x+k*w*.47,-9.2,z+k*.55,w*.61,h*(1.-.16*k),w*.85,random_rocks.choice(['293444','212e36','3b4d56']),
                  random_rocks,11,8,.67)
    rollers(world.effects,r)
    tire_wash(world)
    world.airborne(24,21400,['648694','7e939f','9eaeb3','abc8cd'],.76)
    world.airborne(23,720,['becabe','a9c9d9','61473c'],.025)
    # Splinters are released behind the rear hub and arc under gravity.
    for k in range(55):
        base=route.point(s0-r.uniform(.08,.28),r.uniform(-1.6,1.64),-.042)
        velocity=vec(r.uniform(.36,3.21),r.uniform(-.56,1.28),r.uniform(-1.54,1.67))
        axis=norm([r.random(),r.random(),r.random()])
        spin=r.uniform(-6.,7.)
        start=motion_time(79.27)+r.uniform(0,.325)
        def fall(t,local,p=base,v=velocity,axis=axis,spin=spin,start=start):
            d=max(0.,motion_time(t)-start)
            return shift(p+v*d-UP*min(24.,4.905*d*d))@rot(axis,d*spin)
        with world.animated(('break',k),fall) as splinter:
            splinter.box([0,0,0],[r.uniform(.06,.35),.023,r.uniform(.036,.087)],r.choice(boards),TIMBER)
    for n,(sec,x,z) in enumerate([(73.91,43,-9),(77.82,17,-31),(81.6,30.,5.2),(84.64,39,-24)]):
        def discharge(t,local,sec=sec,x=x,z=z):
            m=shift([x,-5,z])
            if not (-.055 if n!=2 else -.15)<t-sec<(.19 if n!=2 else .39):return shift([x,-180,z])
            return m@scale([.83+.17*sin((t-sec)*77),1.,1.])
        with world.animated(('thunder',n),discharge) as bolt:
            v=vec(0,0,0)
            for j in range(48):
                q=v+vec(r.uniform(-.66,.76),r.uniform(.42,1.46),r.uniform(-.7,.43))
                bolt.bars(v,q,.047 if n==2 else .03,'a9edff',GLOW,6,aux=3.2)
                if j%6==3:
                    branch=q.copy()
                    for _ in range(5):
                        nxt=branch+vec(r.uniform(-.94,.2),-.54,.049)
                        bolt.bars(branch,nxt,.012,'afefff',GLOW,5,aux=1.18)
                        branch=nxt
                v=q

def swirl_field(m,at,span,r,shade):
    # Painted on 3D orbits. Short, individually tilted gouache strokes trace
    # the same circular form as the bicycle rim.
    n=2744
    rng=np.random.default_rng(r.randint(1,100000))
    v=rng.uniform(.05,1.,n)
    arm=rng.choice([0,1,2],n)
    a=5.01*np.log(v+.071)+arm*TAU/3.+rng.normal(0,.116,n)
    z=rng.normal(0,.025,n)
    centers=np.stack([v*np.cos(a),v*np.sin(a),z],-1)*span+at
    d=np.stack([np.cos(a+1.32),np.sin(a+1.32),z*.19],-1)
    normal=np.stack([-d[:,1],d[:,0],z*.14],1)
    length=(rng.uniform(.007,.051,n)*span)[:,None]
    radius=rng.uniform(.001,.0062,(n,1))*span
    p=np.stack([centers-d*length,centers+normal*radius,centers+d*length,centers-normal*radius],1)
    choices=np.array([color(c) for c in shade])
    cols=choices[rng.integers(0,len(shade),n)]
    ids=np.arange(n)[:,None]*4+np.array([0,1,2,2,3,0])
    m.add(p,ids,np.repeat(cols,4,axis=0),31,flat=True,aux=np.repeat(rng.uniform(.04,.44,n),4))

def skyrail(world):
    from anchorage import painted_tree,night_home,starside
    m,far,route,r=world.solids,world.far,world.route,world.rng
    boards=['233c62','304967','1d3553','213457','2c455e']
    roadbed(m,route,-50.,140,'253451','132649',.247,strip=False)
    for s in np.arange(-25,117,.448):
        z=1.45+.17*sin(s*.9)
        p,q=route.side(s,z),route.side(s,-z)
        with platform(m,route,s) as tile:
            tile.box([0,-.025,0],[.429,.063,2*z],r.choice(boards),ENAMEL)
            if int(s*2.23)%4==0:tile.box([-.207,.009,0],[.005,.003,2.45],'bb8946',GOLD)
        if r.random()<.12:wavelet(far,p-UP*2.3,1.4,'ffc45b',31)
    for z in [-1.36,-1.31,-.056,.056,1.31,1.36]:
        ribbon(m,route,-35,130,z-.012,z+.012,.012,.012,'f3ba65' if abs(z)>1.34 else '598b94',GLOW if abs(z)>1.34 else METAL)
    for j,s in enumerate([2.,15.,27.,39.,51.,63.,75.,87.,99.,111.]):
        if j%3==1 or s in (63.,75.):continue
        with platform(m,route,s) as b:
            b.ring([0,4.,0],5.16,.081,'3f5373',ROOF,'x',96,9)
            b.ring([0,4.,0],5.31,.016,'ffd970',GLOW,'x',96,6)
            b.ring([0,4.,0],5.02,.041,'bd8848',GOLD,'x',96,6)
            for k in range(24):
                a=k*TAU/24
                q=5.17*vec(0,cos(a),sin(a))+[0,4.,0.]
                b.ball(q,.069,'fee692',GLOW,seg=7,aux=.56)
    sky_centres=[(-20,16,-43,12),(8,13,-30,7.2),(26,15,-50,14.4),
                 (39,13.6,-28.,7.8),(63,19,-55,11.1),(79,12,-34,8.4),
                 (103,16,-44,14.8),(52,7.5,-46.,4.),(-12,6.7,-21.,3.1),
                 (18,6.7,-31.,2.35),(88,28.,-66.,4.3),(133,25.,-73.,9.4)]
    for i,(x,y,z,size) in enumerate(sky_centres):
        p=vec(x,y,z)
        theme=(['71bcda','95d5da','3c92bb','2878ac','1c518b','46678a'] if i%3 else
               ['ffedac','fdb550','da8836','719fb9','4474ab','9fc6ce'])
        phase=r.uniform(0,TAU)
        def orbit(t,local,p=p,k=i,phase=phase):
            return shift(p)@rz(phase+local*(.155 if k%3 else -.238))@ry(.026*sin(t))
        with world.animated(('sky',i),orbit) as plate:
            swirl_field(plate,vec(0,0,0),size,r,theme)
            plate.ball([0,0,0],size*.038,'ffdd75',GLOW,seg=13,aux=2.)
            for j in range(4):plate.ring([0,0,0],size*(.067+.018*j),size*.0032,'ffd263',GLOW,seg=42,sides=5,arc=(j*.9,j*.9+r.uniform(3.,6.)))
    for j in range(2):
        for i in range(23):
            x=r.uniform(-52,174);z=r.uniform(-74,-28)
            ht=r.uniform(3,14.)
            bluff(far,x,-6.,z,r.uniform(2.,8.4),ht,r.uniform(2.,5.),'142c42',r,12,7,.58)
    for j in range(11):
        s=j*8-4
        with platform(m,route,s,-3.9-r.random()*6.) as tree:
            with tree.group(shift([0,-3.,0])@scale(r.uniform(4.3,9.45))) as a:painted_tree(a,674+j)
    # Reflections from distant village lights.
    for i in range(51):
        x=r.uniform(-19,134);z=r.uniform(-32.,-14.)
        h=r.uniform(1.32,5.12);w=r.uniform(1.4,3.34)
        col=r.choice(['354563','2b3e58','234563','27415c'])
        yaw=r.random()*.4
        for _ in range(4):r.choice(['fca944','1b384f','e0b265'])
        night_home(far,x,z,w,h,yaw,col,7489+i)
    starside(world)
    world.airborne(25,2250,['fbd572','95dcee','ffe9a9','8ac7f5'],.031)
    world.flock(25,72,8,True)
    # A single fleck of the turning sky relights the storm lamp.
    emissary(world)
