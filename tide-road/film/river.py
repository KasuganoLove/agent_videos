"""Bian River. The audience turns a head at a time as the rider reaches the Rainbow Bridge."""
from panel import *
from scrolls import lanterns
from vestments import vane,collar,plume

EARTH='98613c';WOOD='885333';TIMBER2='543927';BARK='503329'
CREAM='f3dab1';ROOF2='526264';BLUE='386778';BRICK='ae523a';JADE='63795c'
DARK='253440';NEUTRAL='afa073';ROBE='518786'
def costume(m,rig):
    with m.group(bone=rig.get('head')) as a:
        # A black folded cap with two soft trailing wings.
        a.loft([[.092,2.119,0,.211,.204],[.111,2.164,0,.221,.207],
            [.133,2.274,0,.193,.147],[.072,2.309,0,.113,.092],[.037,2.363,0,.146,.105],
            [.017,2.43,0,.087,.056]],DARK,CLOTH,'y',26,3)
        a.ring([.11,2.164,0],.212,.012,'3c5159',CLOTH,'y',32,6)
        for i in [-1.,1.]:
            a.tube([[-.024,2.315,.072*i],[-.224,2.276,.188*i],[-.492,2.135,.27*i],
                [-.652,2.186+.078*i,.28*i]],[.023,.014,.041,.004],DARK,CLOTH,9,5)
    with m.group(bone=rig.get('body')) as a:
        collar(a,1.594,.19,.13,CREAM,'526d62')
        a.loft([[-.731,1.243,0,.119,.19],[-.44,1.31,0,.278,.312],
            [-.178,1.332,0,.307,.298],[.054,1.39,0,.231,.26],[.142,1.41,0,.139,.139]],ROBE,CLOTH,'x',20,3)
        for j in range(3):
            a.tube([[-.744,1.258+.027*j,.185],[-.471,1.23+.017*j,.293],[-.251,1.19+.018*j,.292],
                    [.038,1.243+.026*j,.25]],[.005,.011,.007,.004],BLUE,CLOTH,6,4)
    for s in [-1,1]:
        with m.group(bone=rig.get(('reach',s))) as a:
            a.loft([[-.11,1.435,.219*s,.16,.077],[-.02,1.321,.273*s,.188,.092],
                [.123,1.233,.31*s,.185,.114],[.218,1.182,.321*s,.136,.109],
                [.284,1.19,.316*s,.079,.074]],ROBE,CLOTH,seg=21,curve=4)
            a.ring([.259,1.184,.318*s],.089,.015,CREAM,CLOTH,'x',22,7)
        with m.group(bone=rig.get(('wing',s))) as a:
            for j in range(6):plume(a,[-.126,1.4,.231*s],[-1.234+.062*j,1.552+j*.051,.219*s],.061,ROOF2 if j%2 else DARK,.072)
    with m.group(bone=rig.get('frame')) as a:
        for i in range(9):
            a.ring([-.753,.82+i*.036,0],.141+.008*i,.019,'986336' if i%2 else 'c89c5b',TIMBER,'y',26,6)
        for j in range(6):
            x=-.907+.057*j
            a.bars([x,1.,0],[x-.19,1.28+.043*sin(j),.1*cos(j)],.034,CREAM,TIMBER,8,.029)
            for side in [-1.,1.]:
                a.poly([[x-.19,1.25,.083*cos(j)],[x-.26,1.43+.059*side,.123*side],
                        [x-.134,1.34,.125*side]],JADE,LEAF)
    with m.group(bone=rig.get('lamp')) as a:lanterns(a,[.705,1.38,0],'b85930')

def person_body(m,color,r):
    m.loft([[0,.03,0,.223,.151],[0,.17,0,.203,.147],[.013,.54,0,.111,.141],
             [0,.943,0,.157,.109],[0,1.02,0,.038,.05]],color,CLOTH,'y',13,3)
    for s in [-1,1]:
        m.tube([[s*.107,.879,0],[s*.142,.707,.086],[s*.041,.63,.165]],
               [.101,.092,.066],color,CLOTH,11,4)
        m.ball([s*.034,.64,.181],[.043,.052,.052],CREAM,FEATHER,seg=9)
        m.ball([s*.079,.024,.04],[.062,.041,.118],DARK,CLOTH,seg=9)
        m.bars([s*.068,.97,.069],[.014*s,.79,.161],.019,CREAM,CLOTH,6)
    m.bars([0,.522,0],[0,.573,0],.151,TIMBER2,CLOTH,16)
    m.bars([0,.975,0],[0,1.061,0],.059,'d6a770',MATTE,9)

def person_head(m,hat):
    skin='e1ae79'
    m.ball([0,.0,0],[.132,.162,.127],skin,MATTE,seg=16)
    for s in [-1,1]:
        m.ball([.049*s,.01,.111],[.011,.008,.009],DARK,CLOTH,seg=8)
        m.ball([.125*s,.008,.0],[.026,.037,.021],skin,MATTE,seg=7)
        m.bars([.069*s,.04,.109],[.039*s,.047,.113],.0045,BARK,CLOTH,6)
    m.ball([0,-.019,.127],[.015,.023,.024],skin,MATTE,seg=9)
    m.ball([0,-.063,.116],[.029,.011,.008],BRICK,CLOTH,seg=8)
    m.ball([0,.063,-.012],[.144,.128,.128],DARK,CLOTH,seg=13)
    if hat==0:
        m.bars([0,.115,0],[0,.27,0],.256,'b4864e',TIMBER,16,.021)
        m.ring([0,.124,0],.242,.014,BARK,TIMBER,'y',24)
    elif hat==1:
        m.box([0,.179,0],[.234,.137,.21],DARK,CLOTH)
        m.bars([-.242,.159,-.06],[.246,.159,-.06],.026,DARK,CLOTH,9)
    elif hat==2:
        m.ball([-.026,.183,-.074],.075,DARK,CLOTH,seg=13)
        m.bars([-.117,.168,.0],[.118,.201,-.061],.011,CREAM,METAL,6)
    else:m.loft([[0,-.119,.063,.083,.062],[.009,-.215,.134,.039,.04],[.019,-.288,.18,.006,.008]],DARK,CLOTH,'y',12,2)

def onlooker(world,s,z,size,j,shade,hat,r):
    track=world.route
    pos=track.point(s,z,.0);az=r.uniform(-.91,.72)
    body=shift(pos)@ry(az)@scale(size)
    with world.solids.group(body) as a:person_body(a,shade,r)
    def turn(t,_,pos=pos,az=az,size=size,s=s):
        gap=track.distance(t)-s
        amount=ease(-7.5,-2.,gap)*(1.-ease(3.4,8.,gap))
        lookAngle=mix(az,np.clip(atan2(gap,1.67),-1.36,1.36),amount)
        return shift(pos+UP*size*1.135)@ry(lookAngle)@rz(.076*amount)@rx(-.109*amount)@scale(size)
    with world.animated(('person',j),turn) as a:person_head(a,hat)

def house(m,r):
    timber='803e2a';roof=r.choice(['57666b','31464c','454f5c','617373'])
    m.box([0,.99,0],[3.35,2.04,2.52],r.choice([CREAM,'b67852','e7d0a0']),ROCK)
    for x in [-1.62,-.83,.83,1.62]:
        m.box([x,1.19,1.32],[.105,2.39,.13],timber,TIMBER)
    m.box([0,1.39,1.281],[3.34,1.092,.063],DARK,ROOF)
    for j in range(-14,15):
        m.box([j*.104,1.41,1.34],[.017,1.056,.023],CREAM,TIMBER)
    for i in [0,.62,1.54,1.87,1.97]:
        m.box([0,i,1.384],[3.43,.059,.101],timber,TIMBER)
    m.box([0,.79,1.38],[.953,1.626,.019],'3b4649',TIMBER)
    for side in [1,-1]:
        m.box([.431*side,.81,1.44],[.046,1.721,.082],timber,TIMBER)
        u=np.linspace(-1.,1.,28)[None,:]
        v=np.linspace(0,1,9)[:,None]
        x=u*(1.52+.512*v)
        y=2.787-.94*v+.279*v**2+.36*u**6*v
        z=side*(.018+1.72*v)+u*0.
        shell=np.stack([x,y,z],-1)
        m.grid(shell,roof,ROOF)
        for i in range(0,len(u[0]),2):m.tube(shell[:,i],.027,'405154',ROOF,5)
        m.tube(shell[-1],.054,timber,TIMBER,6)
        m.tube(shell[:,0],.052,roof,ROOF,6)
        m.tube(shell[:,-1],.052,roof,ROOF,6)
    m.bars([-1.85,2.807,0],[1.85,2.807,0],.079,'303d3f',ROOF,8)
    for x in [-1.621,1.621]:lanterns(m,[x,2.255,1.572],'b83224')

def barge(m,r):
    m.loft([[-3.4,.702,0,.032,.025],[-2.91,.419,0,.32,.694],[-2.61,.309,0,.316,.889],
          [1.89,.23,0,.369,.83],[2.98,.44,0,.324,.673],[3.52,.72,0,.061,.078]],'764532',TIMBER,'x',12,2,True)
    for k in range(9):
        m.box([-1.1+.286*k,.64,0],[.26,.13,1.549],'bd8758',TIMBER)
    t=np.linspace(0,pi,21)
    x=np.linspace(-1.78,1.328,15)
    a,b=np.meshgrid(x,t)
    v=np.stack([a,.64+.851*np.sin(b),.793*np.cos(b)],-1)
    m.grid(v,'a2744a',TIMBER)
    for i in range(0,len(x),2):m.tube(v[:,i],.037,'633f30',TIMBER,5)
    for s in [-1,1]:
        m.tube([[-3.23,.7,.23*s],[-2.14,.637,.86*s],[1.94,.565,.8*s],[3.32,.687,.273*s]],.044,'d8ae67',TIMBER,6,5)
    with m.group(shift([2.15,.65,0])) as q:person_body(q,ROBE,r)
    with m.group(shift([2.15,1.784,0])) as q:person_head(q,0)
    m.bars([1.185,-.49,.32],[3.249,2.58,.31],.023,'aa6837',TIMBER,6)

def wine_flag(m):
    # Brush paths for 酒 on the cloth outside the tea house.
    m.bars([0,-.083,0],[0,3.439,0],.044,'743823',TIMBER,8)
    m.bars([-.97,3.31,0],[.19,3.31,0],.037,'743823',TIMBER,7)
    slab(m,-.49,2.554,.012,.79,1.469,'ae321a')
    slab(m,-.49,2.612,.045,.701,1.226,'ffdf98')
    with m.group(shift([-.84,2.22,.091])@scale(.69)) as a:
        for q in [[(.077,.969),(.208,.86)],[(.046,.697),(.182,.578)],[(.061,.113),(.213,.416)],
               [(.263,.909),(.936,.909)],[(.332,.087),(.332,.706),(.876,.706),(.876,.088)],
               [(.486,.901),(.486,.559),(.408,.408)],[(.677,.904),(.677,.459),(.861,.459)],
               [(.336,.306),(.867,.306)],[(.325,.128),(.871,.128)]]:
            line(a,q,.026,BARK,0.,0)

def make(world):
    m=world.solids;far=world.far;rail=world.route;r=world.rng
    roadbed(m,rail,-37,95,'c19966','805136',.259,strip=False)
    planks(m,rail,-35,93,['bc8c58','b48451','ad7846','c4935e'],r,.346)
    stations=np.arange(-18.,69.2,.841)
    for sign in [-1,1]:
        edge=rail.side(stations,2.16*sign)
        m.bars(edge-UP*.62,edge+UP*(.657 if sign<0 else .256),.053,'7d3f30',TIMBER,8)
        y=.631 if sign<0 else .216
        m.bars(edge[:-1]+UP*y,edge[1:]+UP*y,.044,'963f2c',TIMBER,7)
        for i in range(0,len(stations)-5,2):
            point=edge[i];a=edge[i+1];b=edge[i+2]
            m.beam(point-UP*.71,b-UP*.209,.107,.088,'663d2b',TIMBER)
            m.beam(point-UP*.209,b-UP*.71,.107,.105,'a54f34',TIMBER)
            if i%4==0 and (stations[i]<11 or stations[i]>32):
                m.bars([point[0],-4.,point[2]],point,.148,'733d2b',TIMBER,10)
        t=np.linspace(-1,1,71)
        q=np.stack([22.6+12.09*t,-3.43+5.24*(1.-t*t),sign*2.14+t*0.],1)
        for j in [0,1,2]:
            a=q-UP*.19*j
            m.bars(a[:-1],a[1:],.121,[EARTH,TIMBER2,WOOD][j],TIMBER,7)
        m.bars(q[::5],rail.side(22.6+12.09*t[::5],sign*2.14),.079,'8f573b',TIMBER,7)
    shades=['a7b795','b78c55',BRICK,BLUE,CREAM,JADE,'7a4960','877758','697b77','c19157']
    j=0
    for distance in np.arange(-6.2,58.,1.28):
        s=distance+r.uniform(-.28,.28)
        onlooker(world,s,-r.uniform(1.37,1.9),r.uniform(.75,1.133),j,r.choice(shades),r.randrange(4),r)
        j+=1
        if j%4==1:
            onlooker(world,s+.39,-1.147,.586,-j,BRICK,2,r)
        if j%8==5:
            pos=rail.point(s,-2.16)
            with m.group(shift(pos)) as a:wine_flag(a)
    for i in range(8):
        a=Mesh();house(a,r)
        positions=[]
        for j in range(9):
            row=j//3;col=(i*3+j%3)
            x=col*5.18-34.;z=-14.-row*9.07+r.uniform(-1.96,1.63)
            h=r.uniform(.86,1.67)
            positions.append(shift([x,-.94,z])@ry(r.uniform(-.32,.24))@scale(h))
            if (j+i)%3==1:
                positions.append(shift([x,-.94+2.2*h,z])@scale(h*.849))
        replicate(far,a,positions)
    far.box([22.,-3.62,-32.2],[154,5.38,45.91],'a5835a',ROCK)
    for j in range(9):
        p=vec(-10+j*8.,-2.59,-5.624)
        def travel(t,a,p=p,j=j):return shift(p+[.194*a,.075*sin(3.62*t+j),.0])@ry(.23*sin(j*1.6))
        with world.animated(('barge',j),travel) as a:barge(a,r)
    # Barges closest to the camera pass below the bridge and do not block heads.
    for j in range(4):
        with m.group(shift([12.+6.31*j,-2.5,4.52])@ry(.65)) as q:barge(q,r)
    world.flock(-5,46,11)
