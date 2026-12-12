"""Two late daylight movements: ink on a mountain pass, then an indigo sea print."""
from props import *

def ink_mountain(m,p,w,h,zdepth,shade,r,raw=False):
    # Scalloped granite pillars taper in steps with continuous angular faults.
    x,y,z=p
    rng=np.random.default_rng(r.randrange(1,100000000))
    n=44 if not raw else 24;rows=26 if not raw else 15
    u=np.linspace(0.,1.,rows)[:,None]
    phase=r.random()*TAU
    a=np.arange(n)[None,:]*TAU/n+phase
    relief=rng.uniform(-.083,.096,(1,n))
    ends=(.041*np.sin(3*a)+relief*.27)
    taper=np.maximum(0,1.04-u)**r.uniform(.21,.45)*(.96-.22*u)
    ridge=(1.+.05*np.cos(11*a)+.055*np.cos(5*a+.63)+relief)*taper
    ridge+=.032*np.sin(u*14.+phase)+.012*np.cos(u*44.+a*2)+.044*np.sin(a*3.+u*6.)
    summit=r.uniform(.11,.33)
    drift=r.uniform(-.56,.48)
    shape=1.-.20*ease(.14,.86,summit)
    pts=np.stack([x+w*(ridge*np.cos(a)+drift*u**1.6),
                  y+h*u*(1.+ends)+rng.normal(0,.00125,(rows,n))*h,
                  z+zdepth*(ridge*np.sin(a)+summit*u**2)],axis=-1)
    angle=.935+.09*np.sin(a*8+phase)+.13*np.sin(a*4+u*1.8)
    tones=rgb(shade)*angle[...,None]*(.84+.25*u[...,None])
    # vaux stores distance below the crown, so broken brush marks can
    # accumulate along each summit without sliding with the lens.
    delta=(1.-u)*h+0.*a
    m.grid(pts,tones,ROCK,wrap=True,flat=False,aux=100.+delta)
    polygon_fan(m,pts[-1],rgb(shade)*.72,ROCK,100.)
    if raw:return pts
    # Narrow interrupted dry strokes and outcrops running down the stone face.
    for j in range(0,n,2):
        for _ in range(3):
            begin=r.randrange(4,rows-3)
            end=min(rows,begin+r.randrange(2,8))
            q=pts[begin:end,j]+vec(cos(a[0,j]),0,sin(a[0,j]))*.028
            m.tube(q,np.linspace(.009,.022,len(q)),rgb(shade)*r.uniform(.6,.92),ROCK,4,aux=79.)
    return pts

def falls(m,base,height,width,r):
    for k in range(13):
        dx=width*(k-6)*.13;offset=r.uniform(-.04,.02)
        t=np.linspace(0,1,34)
        xx=dx+np.sin(t*21.+k*.6)*.024
        yy=t*height
        zz=(1.-t*t)*width*2+np.sin(t*9.+k*1.3)*.068+offset
        radius=width*r.uniform(.020,.126)
        left=base+np.stack([xx,yy,zz],axis=1)
        right=left+np.stack([radius*(1.+np.cos(t*22.))*.9+radius*.36,0*t,.021*np.sin(t*11.)],axis=1)
        m.grid(np.stack([left,right],axis=1),r.choice(['edebcf','a0bdb8','e0dcc4','cddbd0']),30,aux=4.)
    for i in range(12):
        a=r.random()*TAU
        p=base+vec(cos(a)*r.uniform(.12,.39)*width,.3,sin(a)*width*.6+width*2.)
        rough_sphere(m,p,[width*.43,.38,.68],'d2ddd0',r,7,.23,FOAM)

def railings(m,route,s0,s1,side,r,posts=True):
    w=side*(route.half-.049);d=np.arange(s0,s1,2.12)
    p=route.side(d,w,.00)
    if posts:
        for a,b in zip(p[:-1],p[1:]):
            m.beam(a+[0,.68,0],b+[0,.68,0],.095,.086,'ad5a36',TIMBER)
            m.beam(a+[0,.29,0],b+[0,.29,0],.048,.039,'744532',TIMBER)
        m.bars(p-UP*.16,p+UP*.817,.066,'894831',TIMBER,8)
        m.bars(p+UP*.774,p+UP*.839,.086,'cfa35e',GOLD,8)
        m.bars(p+UP*.838,p+UP*.91,.070,'415858',ROOF,8,.029)
        for a,b in zip(p[:-1],p[1:]):
            for j in [.2,.4,.6,.8]:
                q=mix(a,b,j)
                m.bars(q,q+UP*.68,.023,'704032',TIMBER,6)
    else:
        for a,b in zip(p[:-1],p[1:]):
            m.beam(a+UP*.092,b+UP*.092,.13,.13,'75634a',TIMBER)
        m.bars(p-UP*.11,p+UP*.2,.08,'715343',TIMBER,8)

def lanterns(m,p,hue='af3721',paper=False):
    with m.group(shift(p)) as b:
        b.bars([0,.0,0],[0,-.24,0],.007,'47312c',ROPE,5)
        b.loft([[0,-.219,0,.072,.072],[0,-.258,0,.147,.147],[0,-.405,0,.181,.181],[0,-.558,0,.146,.146],
                [0,-.598,0,.065,.065]],hue,CLOTH,'y',12,3)
        for y in [-.211,-.606]:b.bars([0,y-.02,0],[0,y+.017,0],.093,'4c352c',TIMBER,12)
        for i in range(6):
            b.ring([0,-.284-i*.049,0],.146+.035*sin((i+.14)*.585),.004,'f8bd65',GOLD,'y',16,5)
        b.bars([0,-.62,0],[0,-.835,0],.011,'dc901d',MATTE,6,.031)

def pagoda(m,x,y,z,w,n,r):
    with m.group(shift([x,y,z])@ry(.29)@scale(w)) as b:
        b.box([0,.041,0],[2.18,.17,2.18],'b5a185',ROCK)
        b.box([0,.154,0],[1.89,.167,1.89],'a1764f',TIMBER)
        top=.21
        for i in range(n):
            wid=.76*.894**i
            ht=(.84 if i==0 else .65)*(.95**i)
            roofHue=['335453','30504e','2c4846','39565a'][i%4]
            if n>1 or i>0:
                b.box([0,top+ht*.42,0],[wid*1.35,ht*.88,wid*1.35],'8b4830',TIMBER)
                for side in [-1,1]:
                    for pos in [-.39,0,.39]:
                        b.box([pos*wid,top+ht*.59,side*.679*wid],[.215*wid,ht*.41,.018],'e3cb94',ROOF)
                        b.box([side*.679*wid,top+ht*.59,pos*wid],[.018,ht*.41,.22*wid],'4c4d3d',ROOF)
            for dx in [-1,1]:
                for dz in [-1,1]:
                    b.bars([wid*dx,top,wid*dz],[wid*dx,top+ht,wid*dz],.047,'b44728',TIMBER,9,.039)
                    b.bars([wid*dx,top+.044,wid*dz],[wid*dx,top+.098,wid*dz],.068,'bf9254',GOLD,9)
            b.box([0,top+ht*.90,0],[2.19*wid,.099,2.19*wid],'904026',TIMBER)
            for d in range(4):
                with b.group(ry(d*pi*.5)) as face:
                    u=np.linspace(-1,1,27)[None,:];v=np.linspace(0,1,9)[:,None]
                    radial=wid*(.26+1.25*v)
                    pts=np.stack([u*radial,top+ht+.55*wid*(1-v)**2+.241*wid*v*abs(u)**3,
                                  radial+u*0],-1)
                    face.grid(pts,roofHue,ROOF)
                    face.tube(pts[-1],.017,'7f947f',ROOF,6)
                    face.tube(pts[:,0],.028,'5a7768',ROOF,6)
                    for j in range(0,27,2):face.tube(pts[:,j],.0083,'526e62',ROOF,5)
                    for j in [-1,0,1]:
                        face.box([j*.38*wid,top+.81*ht,wid],[.086,.128,.18],'a64c2b',TIMBER)
                    face.ball([1.51*wid,top+ht+.251*wid,1.51*wid],.046,'d5ac55',GOLD,seg=8)
            if i==0:
                lanterns(b,[wid-.13,top+ht*.9,wid+.15])
                lanterns(b,[-wid+.13,top+ht*.9,wid+.15])
            top+=ht+.224*wid
        b.bars([0,top-.056,0],[0,top+1.,0],.059,'b59653',GOLD,8,.009)
        for j in range(5):b.ring([0,top+.286+j*.083,0],.142-.012*j,.013,'bd9f64',GOLD,'y',16,5)

def mountains(world):
    from migration import companions
    # Empty mulberry paper continues through the pass, even below the arches.
    world.sea=None
    companions(world)
    m=world.solids;far=world.far;route=world.route;r=world.rng
    timber=['835837','995c3c','a46843','945b3d','ae6a41','9e693e']
    planks(m,route,-40,138,timber,r,length=.292)
    raised_arc(m,route,-38,136,'76725e',9.,-16.)
    railings(m,route,-35,124,-1,r)
    railings(m,route,-35,124,1,r,False)
    for s in np.arange(-19,115,4.24):
        p=route.point(s,-1.69)
        m.bars(p,p+UP*2.18,.062,'773c2b',TIMBER,8,.038)
        m.bars(p+UP*2.04-.55*X,p+UP*2.04+.049*X,.034,'594638',TIMBER,8)
        lanterns(m,p+UP*2.04-.41*X,'bb3621')
        for side in [-1,1]:
            q=route.point(s,side*1.76)
            m.beam(q-UP*.12,q-UP*1.23-side*Z*.49,.19,.19,'604031',TIMBER)
    # Off-axis stone needles leave white air between the major mountain shapes.
    groups=[(-35,-27,38,9),(0,-68,54,15),(15,-35,30,8),(30,-72,63,19),
            (42,-46,41,11),(61,-39,50,11),(77,-60,43,18),(89,-18,26,8),(104,-35,37,10),
            (111,2,22,9),(128,28,55,15),(62,79,47,14),(-18,23,31,10),(98,56,42,12)]
    trees=[Mesh() for _ in range(4)]
    for j,tree in enumerate(trees):pine(tree,411+j*72,['31524a','335047','29443e','3b6151','576d52'],'443f38')
    queue=[[] for _ in trees]
    for j,(x,z,h,w) in enumerate(groups):
        for i in range(3):
            ph=h*(1.-i*.19)
            xx=x+(i%2*2-1)*w*i*.53;zz=z+i*w*.41
            base=[xx,-16,zz]
            shade=r.choice(['61776b','496c62','507067','668276','42625e'])
            surface=ink_mountain(far,base,w/(1+i*.29),ph,w*.65,shade,r)
            for k in range(16):
                p=surface[-1-r.randrange(0,5),r.randrange(0,surface.shape[1])]
                queue[r.randrange(4)].append(shift(p-[0,.36,0])@ry(r.uniform(0,6.28))@scale(r.uniform(.95,2.39)))
    for j in range(10):
        x=r.uniform(-55,165);z=r.uniform(-135,-78);h=r.uniform(44.,101.)
        ink_mountain(far,[x,-16,z],r.uniform(13,29),h,r.uniform(11,21),'657e71',r,True)
    for j,(x,z) in enumerate([(11.,-12.6),(38.,-11.),(63.,-15.5),(81.,-8.7),(122.,-19.),(-24.,-7.4)]):
        h=[16.1,18.,21.,17.4,16.4,16.8][j]
        p=ink_mountain(m,[x,-15,z],5.87,h,5.11,'445c52',r)
        cx,cy,cz=p[-1].mean(axis=0)
        w=1.43 if j!=2 else 2.11
        # The temple is pinned to the actual irregular summit and supported
        # by a masonry podium tying the eaves into the ridge below.
        top=np.max(p[-1,:,1])-.092
        # The masonry stops below the eaves. Under it, build a flared crag
        # that joins the irregular mountain and takes ink like its neighbours.
        rings=np.linspace(0.,1.,19)[:,None]
        theta=(np.arange(49)*TAU/49)[None,:]
        fracture=np.sin(9.*theta+.4*np.sin(11.*rings))+.62*np.sin(19.*theta+1.6*rings)
        radius=w*(1.12+.067*fracture+.097*np.sin(4.*theta+9.*rings)+1.57*rings**1.36)
        pts=np.stack([cx+radius*np.cos(theta)-.69*rings**2,
                      top-w*(.234+6.37*rings)+.036*fracture,
                      cz+radius*np.sin(theta)*.92+.62*rings**2],-1)
        m.grid(pts,'445c52',ROCK,wrap=True,aux=100.+w*rings*6.37+0.*theta)
        m.box([cx,top-w*.163,cz],[1.82*w,.428*w,1.78*w],'676959',ROCK,aux=100.3)
        for k in range(9):
            xf=pts[2+(5*k)%9,(j*8+k*17)%49]
            queue[(k+j)%4].append(shift(xf-[0,.097,0])@ry(.8*k)@scale(.74+.19*(k%4)))
        pagoda(m,cx,top,cz,w,[3,1,4,1,2,1][j],r)
        for i in range(5):
            q=p[-2,r.randrange(0,44)]
            tree=shift(q-[0,.158,0])@ry(r.random()*6.)@scale(r.uniform(.91,2.74))
            if q[2]<cz+.38 or abs(q[0]-cx)>w*1.08:queue[i%4].append(tree)
    for i,proto in enumerate(trees):replicate(far,proto,queue[i])
    for x,z,h,w in [(24,-53,36,1.74),(64,-29,28,1.15),(87,-12.7,17,1.16),(18,-27.,17.,1.64)]:
        q=random.Random(int(x)*81)
        bluff(far,x,-15.29,z-w*2.07,3.8*w,h+1.68,2.7*w,'426056',q,21,14,.03,True,'3d594a')
        # A short lip sits precisely at the top of each cascade.
        far.box([x,h-14.39,z-.97*w],[2.1*w,1.40,1.95*w],'637364',ROCK)
        for j in [-1,1]:
            rough_sphere(far,[x+j*w*1.23,h-14.11,z-.31*w],[.72*w,1.12,.78*w],'304e4b',q,12,.19)
        falls(far,vec(x,-13.65,z),h,w,r)
    for x in [8.,45.,88.]:
        with platform(m,route,x) as a:
            for side in [-1,1]:
                a.bars([0,-.5,side*1.56],[0,3.73,side*1.56],.094,'923720',TIMBER,9,.081)
            a.box([0,3.21,0],[.18,.16,3.64],'923720',TIMBER)
            a.box([0,3.67,0],[.31,.22,4.7],'3a5051',ROOF)
            a.box([.02,3.55,0],[.27,.073,4.53],'d6a460',GOLD)
    world.flock(8,74,6,True)
    world.airborne(23,1395,['d0c598','fcc083','eac997','dfac79'],.035)

def gateway(m,w):
    with m.group(scale(w)) as a:
        for side in [-1,1]:
            a.bars([0,-.16,2.05*side],[0,4.51,1.86*side],.155,'c33f25',TIMBER,14,.132)
            a.bars([0,-.17,2.05*side],[0,.51,2.025*side],.172,'2e363d',ROOF,14,.166)
            for j in [.51,3.44,4.12]:a.ring([0,j,(2.05-j*.041)*side],.157,.018,'e1b96e',GOLD,'y',18,6)
        a.box([.0,3.46,0],[.224,.186,5.05],'be3924',TIMBER)
        a.box([.0,4.026,0],[.246,.16,5.55],'cf4a2b',TIMBER)
        a.box([.0,3.768,0],[.182,.59,.58],'442714',TIMBER)
        p=np.linspace(-3.06,3.06,28)
        q=4.21+.28*(p/3.06)**4
        for i,dy in enumerate([.0,.067]):
            for sign in [-1,1]:
                lo=np.stack([p*0+sign*.203,q+dy,p],1)
                a.grid(np.stack([lo,lo+UP*.12],1),'33303e' if i else 'bd391d',TIMBER)
        a.tube(np.stack([p*0,q+.186,p],1),.132,'26323d',ROOF,10)
        seal(a,[.115,3.74,0],.231,'d8a457','c59a5b','x',9,GOLD)

def print_sea(world):
    r=world.rng;rail=world.route;m=world.solids;far=world.far
    roadbed(m,rail,-35,138,'c99f70','6c5160',1.34,strip=False)
    for i in range(58):
        s=-31+3.1*i;x,y,z=rail.point(s)
        bluff(m,x,-8,z,r.uniform(2.32,3.73),y+7.14,3.2,r.choice(['504253','725056','6c4c47']),r,10,6,.057,True,'546342')
    for side in [-1,1]:
        ribbon(m,rail,-32,136,side*2.02,side*2.31,.009,.009,'77613d',TIMBER)
        ribbon(m,rail,-32,136,side*1.963,side*1.988,.012,.012,'f2c782',MATTE)
    for s in [-9,5.4,16,31,46,58.44,67.8,82,95,103]:
        with platform(m,rail,s) as gate:gateway(gate,1.26 if s==46 else 1.)
    flora(m,rail,-14,95,9400,['83935d','929355','55684c','a6864a'],149,.15,.48,-.12)
    for s in [-17,-3,10.7,23.,34.,51.,60.,78.,94.,106.]:
        p=rail.point(s,-2.73,-.42)
        with m.group(shift(p)@ry(r.random()*5)@scale(r.uniform(3.1,5.4))) as tree:
            if r.random()>.47:blossom(tree,r.randint(0,784))
            else:pine(tree,r.randint(1,748),'')
    for s in [-10.,-5.,77.,81.]:
        p=rail.point(s,2.64,-.42)
        with m.group(shift(p)@ry(2.6)@scale(4.63)) as tree:blossom(tree,int(s*80))
    for s in [16.,24.,44.,66.]:
        with m.group(rail.place(s,0.,-2.12)) as pole:
            pole.bars([0,0,0],[0,4.15,0],.052,'754531',TIMBER,10,.042)
            pole.bars([-.04,3.99,0],[.88,3.99,0],.043,'784537',TIMBER,10)
            flag(pole,3.91,1.5,1.03,'315579','f2e1b1')
            lanterns(pole,[.82,3.96,0])
    for s in [-10.,23.,71.,97.]:
        p=rail.point(s,-15.,-4.77)
        bluff(far,p[0],-7.,p[2],7.,9.8,6.4,'544951',r,12,7,0.,True,'6c875a')
        pagoda(far,p[0],2.52,p[2]+.46,r.uniform(1.44,1.99),r.choice([3,5]),r)
    # A conical snow mountain cut into three colour blocks like printing plates.
    for x,z,h,w in [(64,-104,38,47),(170,-158,17,73),(-52,-94,19,66)]:
        u=np.linspace(0,TAU,146,endpoint=False)
        radius=1+.015*np.sin(12*u)+.012*np.cos(7*u)
        stages=[]
        for t in [0,.16,.4,.58,.72,.87,.95,1.]:
            per=(1.-t)**1.32+.04*t if x==64 else (1.-t)**.69+.12*t
            peaks=.014*np.sin(17*u)+.01*np.cos(25*u)
            yy=-5.+h*(t+peaks*(1.-t)+(.032*np.sin(u*13)+.023*np.cos(u*23)+.038*sin(x)*np.sin(u*6) if t==.72 else 0.))
            if x!=64:yy+=h*(.089*np.sin(11*u)+.061*np.cos(7*u))*t
            stages.append(np.stack([x+per*w*radius*np.cos(u),yy,z+per*w*radius*np.sin(u)],-1))
        for j,(a,b) in enumerate(zip(stages,stages[1:])):
            far.grid(np.array([a,b]),['193666','274677','395c89','516a94','f1dcc4','ffdfbd','f2e7cf'][j] if x==64 else '375c89',36,True)
        polygon_fan(far,stages[-1],'ffe6c9' if x==64 else '375c89',36)
    for i in range(22):
        x=r.uniform(-90,167);z=r.uniform(-99,-18)
        if i%3==0:bluff(far,x,-5.79,z,r.uniform(2,6),r.uniform(4.,13.),r.uniform(2.,6.),'405768',r,10,7)
        with far.group(shift([x,-4.25,z])@ry(r.uniform(-.59,.56))@scale(r.uniform(.55,1.46))) as boat:
            boatshell(boat,cream=r.choice(['c09865','f8c990','d4c7a4']))
    world.airborne(23,2740,['ffd1b7','ffecd5','e08f85','f5b5ad'],.057)
    world.flock(-4,72,11,True)

def make(world):
    if world.route.era==3:mountains(world)
    else:print_sea(world)
