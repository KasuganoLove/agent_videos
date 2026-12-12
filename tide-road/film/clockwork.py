"""A tidal observatory, its trains and the suspended bicycle path."""
from props import *

BLACK='151d35'
CELLAR='172942'
BRASS='d08955'
BROWN='784235'
AMBER='ffaf4a'
FROST='65dedc'
BONE='ffe2a3'
SILVER='49718a'

def billet(m,z,size,n,c,light=False):
    spokes=np.arange(n)*TAU/n
    u=np.stack([np.cos(spokes),np.sin(spokes),spokes*0],1)
    m.ring([0,0,z],size,size*.069,c,METAL,seg=n*3,sides=7)
    m.ring([0,0,z+.024],size*.87,size*.015,BRASS,GOLD,seg=n*3,sides=6)
    for i in range(n):
        m.box(u[i]*(size*1.03)+Z*z,[.16*size,2.9*size/n,.13*size],c,METAL,rz(spokes[i]))
    m.bars(Z*(z-.09),Z*(z+.09),.21*size,BROWN,METAL,20)
    m.bars(u[::n//6]*size*.16+Z*z,u[::n//6]*size*.91+Z*z,size*.045,c,GOLD,7)
    if light:m.ring(Z*(z+.054),size*.18,.026,AMBER,GLOW,seg=24,sides=5,aux=1.1)

def disc(m,r,z,col,mat=METAL):
    m.bars([0,0,z-.071],[0,0,z],r,col,mat,96)

def dial(m,r,with_glass):
    # Night-blue enamel, graduated compass edge and the four golden meridians.
    if with_glass:
        disc(m,r-.41,-.42,'1a2c41',ENAMEL)
        disc(m,r-.79,-.32,'121934',MATTE)
    for delta,z,line,col,aux in [(0.,-.13,.4,'833e26',.0),(.42,.15,.072,BRASS,0.),
                         (.34,.19,.029,'fc6328',1.51),(.11,.23,.091,AMBER,1.52),(-.24,.27,.071,BRASS,0.),
                         (-.42,.31,.028,'ffbd5d',.96),(-1.28,.28,.026,BONE,.46),(-1.48,.23,.09,'744133',0.),
                         (-1.68,.28,.024,FROST,.98),(-1.88,.21,.039,'bf8d6a',.0)]:
        m.ring([0,0,z],r+delta,line,col,GLOW if aux else GOLD,seg=165,sides=7,aux=aux)
    for j in range(120):
        a=j*TAU/120
        u=vec(cos(a),sin(a),0.)
        long=j%10==0;medium=j%2==0
        length=.692 if long else .355 if medium else .149
        w=.177 if long else .073 if medium else .039
        l=vec(0,0,.35)+u*(r-.5)
        m.box(l-u*length*.5,[length,w,.079],BONE if long else AMBER,GLOW,rz(a),1.16 if medium else .71)
        if long:
            tip=u*(r-1.71)+Z*.36
            m.ball(tip,.116,FROST,GLOW,seg=10,aux=1.31)
            m.ring(tip,.172,.033,BRASS,GOLD,seg=16,sides=5)
            m.box(l+u*.71,[1.21,.35,.95],'99532f',METAL,rz(a))
            m.box(l+u*.85+Z*.49,[.61,.083,.051],'ffaa55',GLOW,rz(a),1.26)
        if j%30==0:
            mid=Z*.733+u*(r-1.99)
            v=vec(-sin(a),cos(a),0.)
            m.poly([mid+u*.74,mid+v*.26,mid-u*.75,mid-v*.26],AMBER,GLOW,aux=.92)
            m.poly([mid+u*.54+Z*.01,mid+v*.118+Z*.01,mid-u*.58+Z*.01,mid-v*.118+Z*.01],BLACK)
    if with_glass:
        # An echo of the first stone drawing in the illuminated clock face.
        s=r*.38
        with m.group(shift([0.,-s*.71,.60])@scale([s,s,1.])) as bird:
            carving(bird,0.,0.,.0,1.,'ffe09a',GLOW)
        m.ring([0,0,.52],.35*r,.07,AMBER,GLOW,seg=96,sides=7,aux=1.15)
        m.ring([0,0,.48],.373*r,.037,BRASS,GOLD,seg=96,sides=5)
        disc(m,.359*r,.42,BLACK,MATTE)
        for theta in np.linspace(0,TAU,33):
            mid=vec(cos(theta),sin(theta),0.)*(.386*r)
            m.bars(mid+Z*.47,mid+Z*.55,.05,BRASS,GOLD,8)
        # Bronze outriggers hold up both sides of the tide gauge.
        for sign in [-1,1]:
            x=sign*(r+.65)
            m.box([x,-.61*r,-.75],[1.,2.65*r,1.36],CELLAR,ROOF)
            for term in [-.38,.38]:
                m.box([x+term,-.645*r,-.054],[.08,2.68*r,.07],BRASS,GOLD)
            m.box([x,-.63*r,-.04],[.071,2.64*r,.087],FROST,GLOW,aux=.91)
            m.beam([0.,.96*r,-1.],[x,.13*r,-1.],.47,.64,BROWN,METAL)
            m.bars([x,.70*r,-.68],[x,1.28*r,-.68],.37,BRASS,GOLD,12,r2=.04)
            m.ball([x,r*1.26,-.68],.11,AMBER,GLOW,seg=12,aux=2.18)
            line=catmull([[x,r*1.13,-.64],[x*.89,r*.98,-.68],[x*.63,.86*r,-1.],[0,.99*r,-1.]],8)
            m.tube(line,.025,'7c6f6d',METAL,6)
            for k in range(0,len(line),2):m.ball(line[k]-UP*.07,.053,'ffab58',GLOW,seg=8,aux=1.68)

def escapement(world,index,at,radius,gears):
    obs=index==2
    base=shift(at)@ry(-.17 if obs else .09)
    with world.solids.group(base) as face:
        dial(face,radius,obs)
    def tick(t,local):
        return base@rz(-.165*local+.482)
    with world.animated(('dial',index),tick) as gear:
        gears(gear,radius*.73,60,'bc6941')
        for a in np.arange(12)*TAU/12:
            v=vec(cos(a),sin(a),0)
            gear.box(v*radius*.543+Z*.106,[radius*.16,.061,.084],'6fbeb2',GLOW,rz(a),.62)
        gear.ring([0,0,.25],radius*.63,.041,AMBER,GLOW,seg=121,sides=6,aux=.86)
    for j in range(2):
        def sweep(t,local,j=j):
            return base@rz((.56 if j else 1.76)-local*(.57 if j else .061))
        with world.animated(('tidehand',index,j),sweep) as sweepArm:
            inner=(.38 if obs else 0.)*radius
            length=(.915 if j else .68)*radius
            z=.89+j*.159
            w=.106 if j else .161
            sweepArm.bars([inner,0,z],[length,0,z],w,BRASS,GOLD,8,.012)
            sweepArm.bars([inner,0,z+w],[length,0,z+.012],w*.37,BONE if j else FROST,GLOW,8,.01,aux=1.74)
            sweepArm.ball([length,0,z],w*1.26,'fff2b1',GLOW,seg=10,aux=2.14)
            if obs:sweepArm.ring([length-.61,0,z],.24,.059,BRASS,METAL,seg=18,sides=6)
            else:sweepArm.ring([0,0,z],.51,.067,BONE,GLOW,seg=42,sides=6,aux=.66)
    for j in range(6 if obs else 2):
        theta=j*TAU/6+.3
        x=radius*(.49 if j%2 else .52)*cos(theta)
        y=radius*.53*sin(theta)
        size=radius*(.15 if j%2 else .106)
        def rotate(t,local,j=j,x=x,y=y):
            return base@shift([x,y,0.])@rz(local*(-1 if j%2 else 1)*.53)
        with world.animated(('esc',index,j),rotate) as body:
            billet(body,.155,size,36 if j%2 else 24,'cb7b49' if j%2 else SILVER,True)

def railcar(m,cab):
    m.loft([[-4.11,.74,0,.093,.19],[-4.04,.74,0,.76,.73],[-3.6,.80,0,.81,.77],
            [3.26,.78,0,.79,.77],[3.86,.71,0,.73,.71],[4.10,.62,0,.571,.69],[4.11,.61,0,.016,.021]],'283b58',ENAMEL,'x',12,2,True)
    m.box([0.,.674,0.],[7.94,1.13,1.504],CELLAR,ENAMEL)
    for side in [-1,1]:
        for i in range(11):
            x=-3.59+i*.68
            m.box([x,.911,.762*side],[.554,.58,.045],['ffaf64','fcd884','fdaf68'][i%3],GLOW,aux=1.32)
            m.box([x,.961,.79*side],[.024,.61,.024],'815942',METAL)
            if i%3:
                m.ball([x+.12,.789,.801*side],[.116,.122,.057],CELLAR,ENAMEL,seg=8)
                m.box([x+.119,.677,.81*side],[.344,.145,.019],CELLAR,METAL)
        m.box([0.,.431,.764*side],[7.94,.253,.025],'b34028',METAL)
        m.box([.02,.211,.754*side],[7.96,.047,.064],AMBER,GLOW,aux=1.47)
        m.box([0.,1.219,.76*side],[7.76,.034,.046],FROST,GLOW,aux=.86)
    if cab:
        for z in [-.456,.456]:
            m.bars([4.06,.421,z],[4.19,.421,z],.101,BONE,GLOW,seg=12,aux=2.18)

def express(world):
    rail=world.route;m=world.solids
    # The upper line crosses behind the tower, the lower line runs by the water.
    for row,(z,y) in enumerate([(-25.,2.71),(-21.3,18.8),(-34.,24.7),(-5.15,-2.08)]):
        with m.group(shift([44,y,z])) as span:
            span.box([0,0,0],[285,.53,1.94],'242e46',ROOF)
            for h,c in [(-.19,'e66446'),(.22,'34d9ea')]:
                span.box([0,h,.991],[283,.069,.034],c,GLOW,aux=.82)
            for j in range(-105,138,15):
                span.box([j,-(y+8.)*.5,0],[.63,y+8.,1.52],'263149',ROOF)
                for i in [-1,1]:
                    span.beam([j+i*3.4,-.18,.0],[j,-2.91,.0],.49,.27,'47425a',ROOF)
                    span.box([j+i*.29,-.79,.65],[.074,1.08,.081],AMBER,GLOW,aux=.81)
            for j in range(-109,140,3):
                span.bars([j,.3,.92],[j,.36,.92],.076,AMBER,GLOW,6,aux=.81)
        v=[-13.1,16.3,-21.,21.8][row]
        xc=[99.,-99.,278.,-163.][row]
        def run(t,local,v=v,xc=xc,z=z,y=y):
            return shift([xc+local*v,y+.30,z])@ry(pi if v<0 else 0.)
        with world.animated(('train',row),run) as consist:
            for k in range(4):
                with consist.group(shift([-8.34*k,0,0.])) as car:railcar(car,k==0)
    # Hanging Warren trusses and blue canopy lights under the cycle viaduct.
    for side in [-1,1]:
        z=side*(rail.half-.12)
        u=np.arange(-48,142,1.26)
        a=rail.side(u,z,-.63)
        b=rail.side(u,z,-1.41)
        m.bars(b[:-1],b[1:],.061,'224059',METAL,7)
        m.bars(a[:-1],b[1:],.044,'384c61',METAL,6)
        m.bars(b[:-1],a[1:],.037,'9e765a',METAL,6)
        ribbon(m,rail,-47.,141,z+side*.124,z+side*.126,-.14,-.235,FROST,GLOW,aux=1.47)
        ribbon(m,rail,-47.,141,z+side*.124,z+side*.126,-.55,-.61,'ffa252',GLOW,aux=1.21)
        for j in range(0,len(b),8):
            p=b[j]
            m.bars(p,p-UP*15.,.241,CELLAR,METAL,8)
            m.bars(p-UP*.84,p-UP*.73,.255,'ff9e4d',GLOW,8,aux=.76)
            m.box(p,[.78,.29,.51],BROWN,ROOF)
            for k in [-1,1]:m.beam(p-UP*2.27,p+X*1.74*k,.183,.11,'233a53',METAL)

def ferry_lane(world,sky_car):
    # Bridge crossings are timed, so that the close train completes its pass
    # before the cyclist leaves the lower right of the city frame.
    r=random.Random(7042)
    for i in range(54):
        direction=1 if i%2 else -1
        speed=direction*r.uniform(14.,23.)
        z=r.choice([-22.,-6.,-11.1,-3.9,-30.])
        height=r.choice([4.63,8.02,11.8,15.36,29.2])+.49*cos(i)
        if z> -14.5 and 4.35<height<17.0:z=-17.-r.random()*.93
        appear=r.uniform(-2.,17.)
        center=appear*6.1+r.uniform(-34.,28.)
        def run(t,local,p=vec(center-appear*speed,height,z),speed=speed):
            return shift(p+vec(speed*local,.17*sin(t*2.),0))@ry(pi if speed<0 else 0.)
        with world.animated(('skiff',i),run) as car:sky_car(car,'ffb350' if speed>0 else '68dcff')
