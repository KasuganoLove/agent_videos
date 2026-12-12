"""Soft dither, the purple mall and a portrait-oriented live feed."""
from panel import *
from vestments import collar,plume,star,taper
from bicycle import LAMP

def messenger(m,rig):
    # Headphones, wingtip envelopes and a translucent first-generation media shell.
    with m.group(bone=rig.get('head')) as a:
        a.ring([.139,2.104,0],.224,.027,'724d98',CLOTH,'x',31,9,(-1.829,1.83))
        for s in [-1,1]:
            a.ball([.092,2.058,.194*s],[.136,.148,.062],'553d88',ENAMEL,seg=23)
            a.ball([.091,2.046,.241*s],[.112,.113,.051],'ef8ed2',ENAMEL,seg=19)
            a.ball([.091,2.046,.291*s],[.081,.081,.022],'febedc',CLOTH,seg=20)
            star(a,[.091,2.046,.317*s],.072,'fff8ed',5)
            a.tube([[.11,1.962,.253*s],[.218,1.883,.26*s],[.392,1.923,.231*s]],[.017,.011,.016],'524274',CLOTH,7,4)
            a.ball([.41,1.939,.222*s],[.059,.034,.026],'674091',ENAMEL,seg=11)
    with m.group(bone=rig.get('frame')) as a:
        a.box([-.79,.718,.246],[.319,.226,.016],'fcf8ee',PRINT)
        a.poly([[-.934,.814,.269],[-.642,.814,.268],[-.786,.684,.268]],'b384df',PRINT)
        a.ring([-.786,.68,.274],.021,.012,'c5539b',CLOTH,seg=13,sides=6)
    with m.group(bone=rig.get(('wing',1))) as a:
        for j in range(7):
            plume(a,[-.021,1.402,.289],[-.71-.037*j,1.194+.049*j,.321],.081,
                  ['9c83da','dac8f3','bf8ed8'][j%3],-.027)
        for i in range(3):
            a.ball([-.371+i*.119,1.418,.358],.031,'fff9de',GLOW,seg=13,aux=.32)

def chat(world):
    m=world.solids;r=world.rng
    roadbed(m,world.route,-28.,93.,'fea5c4','b177bb',.11,half=8.)
    for j in range(39):
        x=j*1.44-5.896
        for i in range(3):
            p=[x+i*.227,-.13,-.876-r.uniform(.0,4.3)]
            m.ball(p,[.776,r.uniform(.31,1.44),.356],r.choice(['e1edff','bcd6fe','cbb5ee','abdcf6']),PRINT,seg=14)
        if j%2:
            p=vec(x,2.4+.7*cos(j*1.51),-1.877)
            star(m,p,.176,'fff5b6',5,.47)
        m.box([x,.022,-.271],[.712,.039,.093],'e7ddff',PRINT)
    world.airborne(25,992,['ff8fc1','fdf2b1','fb76ec'],.054)

def vapor(m,rig):
    with m.group(bone=rig.get('head')) as a:
        # A figure-of-eight laser visor, behind a swept band of triangular facets.
        for s in [-1.,1.]:
            with a.group(shift([.256,2.082,.19*s])@ry(s*.442)@scale([1.,1.,s])) as eye:
                shape=[[-.139,.068],[.132,.069],[.157,.042],[.094,-.087],[-.052,-.078],[-.139,.054]]
                region(eye,shape,'22173a',.021,'fe3fc0',.013)
                for j in range(4):line(eye,[(-.06+j*.026,-.063),(-.001+j*.026,.061)],.006,'3de8ed',.047,0)
                line(eye,[(-.11,.039),(.11,.034)],.004,'fce474',.049,0)
        for j in range(7):
            x=-.51+.073*j
            a.poly([[-.013,2.112,.082],[.216,2.108,.087],[x,2.213+.055*j,.033]],['a042ca','ec49ac','28d7d4'][j%3],PRINT)
        a.tube([[.343,2.115,.072],[.42,2.124,0.],[.343,2.115,-.072]],.017,'ff5bb3',GLOW,8,4,aux=.57)
    with m.group(bone=rig.get('body')) as a:
        collar(a,1.626,.207,.135,'5aece7','e626a7')
        with a.group(shift([-.343,1.415,.344])) as wing:
            for j in range(6):
                wing.poly([[.263,-.106,.0],[-.673,.23-j*.047,.017*j],[-.579,.29-j*.067,.0]],['f997fb','05d2cd','5a22a1'][j%3],PRINT)
            for j in range(-4,5):
                length=.183*np.sqrt(1.-(j/5.)**2)
                wing.box([0.,.037*j,.119],[length*2.,.032,.013],'ff7d95' if j<1 else 'ffcf6a',GLOW,aux=.47)
    for side in [-1.,1.]:
        with m.group(bone=rig.get(('pedal',side))) as a:a.box([0,0,0],[.156,.031,.074],'35ffef',GLOW,aux=.76)

def palm(a,r):
    trunk=[]
    for j in range(8):trunk.append([.085*j*j-.34*j,j*.948,.0])
    a.tube(trunk,np.linspace(.19,.097,len(trunk)),'2e1747',PRINT,7,2,True)
    top=np.array(trunk[-1])
    for j in range(14):
        t=j*TAU/14
        u=vec(cos(t),0,sin(t));v=np.cross(u,UP)
        dist=r.uniform(2.16,3.67)
        q=np.linspace(0,1,14)[:,None]
        branch=top+u*(q*dist)+UP*(q*3.2-q*q*r.uniform(3.22,5.66))
        for k in range(13):
            w=.381*sin(k*pi/13)
            for sign in [-1,1]:
                a.poly([branch[k],branch[k+1],branch[k]+sign*w*v+.32*u-.27*UP],
                ['23133e','51215d','2a2058','671a67'][k%4],PRINT)
        a.tube(branch,.027,'562066',PRINT,5)

def bust(m):
    # Original plaster head with chipped planes, turned toward the passing bike.
    m.loft([[.0,.0,.0,.469,.294],[.0,.06,.0,.623,.401],[.0,.318,.0,.736,.443],
            [.0,.514,.0,.483,.353],[.0,.67,.01,.234,.256],[.0,.966,.009,.23,.214]],
        'e7cedb',FEATHER,'y',20,3,True)
    m.loft([[.087,.768,.177,.157,.103],[.011,.886,.176,.24,.137],[.019,1.027,.101,.328,.274],
            [.018,1.33,.041,.336,.323],[.024,1.504,.039,.297,.341],[.014,1.731,-.019,.209,.224]],
               'f1d1d5',FEATHER,'y',18,3,True)
    m.loft([[0.,1.031,.394,.058,.043],[0.,1.114,.387,.074,.093],[0.,1.368,.342,.024,.016]],
        'f6d4d3',FEATHER,'y',8,2,True)
    for s in [-1.,1.]:
        m.ball([s*.143,1.246,.337],[.078,.039,.081],'b690af',MATTE,rz(s*.086),seg=12)
        m.ball([s*.143,1.243,.377],[.076,.034,.047],'f8c9d5',FEATHER,rz(s*.086),seg=17)
        m.ball([s*.143,1.244,.413],[.022,.026,.012],'bd96b3',MATTE,seg=13)
        m.tube([[s*.051,1.227,.365],[s*.096,1.27,.414],[s*.145,1.278,.415],
            [s*.218,1.263,.372],[s*.238,1.248,.322]],[.003,.008,.011,.007,.002],'b17f9f',MATTE,7,4)
        m.tube([[s*.055,1.219,.369],[s*.145,1.204,.395],[s*.216,1.23,.359]],
               [.003,.014,.006],'f2dedf',FEATHER,8,4)
        m.ball([s*.152,1.15,.252],[.131,.088,.082],'eac8ca',FEATHER,rz(.16*s),seg=11,flat=True)
        m.bars([s*.053,1.308,.368],[s*.251,1.348,.291],.042,'e7b9c8',FEATHER,8,.011)
        m.ball([s*.331,1.182,.034],[.079,.11,.071],'f0b7c9',FEATHER,seg=10)
        m.bars([0.,1.,.314],[s*.248,1.111,.313],.067,'eeccd6',FEATHER,8,.041)
    m.ball([0,.966,.319],[.163,.09,.069],'efcbce',FEATHER,seg=16)
    m.tube([[-.108,.974,.345],[-.04,.986,.39],[0,.979,.4],[.039,.986,.388],[.108,.974,.345]],
           [.003,.022,.019,.022,.003],'d49aba',FEATHER,8,3)
    m.tube([[-.093,.971,.358],[.0,.947,.398],[.093,.971,.358]],
           [.004,.019,.004],'f4c4cc',FEATHER,8,4)
    m.ball([.0,.865,.243],[.142,.086,.092],'e6becc',FEATHER,seg=15)
    r=random.Random(873)
    m.ball([.0,1.59,.014],[.41,.284,.383],'be97c5',FEATHER,seg=14,flat=True)
    for i in range(61):
        u=i*2.3999;t=r.random()
        x=.346*cos(u);z=.301*sin(u)
        y=1.365+.351*t-.116*(1.-t)*cos(u)
        rough_sphere(m,[x,y,z],[.115,.097,.142],r.choice(['d6baca','d9bac5','e9cdda']),r,8,.17,FEATHER)
    for j in range(14):
        u=(j/13.-.5)*3.41
        t=np.linspace(0.,7.5,25)
        r=.073-.0061*t
        strand=np.stack([r*np.sin(t),r*np.cos(t),.019*np.sin(t*.21)],-1)
        with m.group(shift([.398*sin(u),1.488+.078*cos(j*3.),.42*cos(u)])@ry(u)) as curl:
            curl.tube(strand,.016-.0013*t,'f0dbe5' if j%2 else 'd9b1d2',FEATHER,7)
    for i in range(4):
        m.tube([[-.226,.621,.063],[-.356,.38,.377],[-.294,.113,.37],[.412-i*.027,.09,.284]],
               [.034,.067,.061,.023],'b980b5',FEATHER,8,4)
def sunset(world):
    m=world.solids;route=world.route;r=world.rng
    ribbon(m,route,-88.,158.,-162.,81.,-.007,-.007,'472056',PRINT,1.26)
    for i in range(-24,75):
        x=i*1.467
        m.box([x,.001,-10.],[.019,.011,69.],'ee64ff',GLOW,aux=.981)
        m.box([0,.002,-x],[211.,.011,.019],'8753ef',GLOW,aux=.85)
    for j in range(12):
        x=j*6.954-5
        with m.group(shift([x,-.35,-5.-4.*r.random()])@ry(r.uniform(-1.,1.))@scale(r.uniform(.447,.842))) as a:palm(a,r)
    for j in range(52):
        x=j*2.42-35;y=r.uniform(.46,8.4)
        m.box([x,y*.5,-29.],[1.84,y,1.61],'462559',PRINT)
        for k in range(4):m.box([x-.52+.294*k,y*.69,-28.181],[.045,y*.51,.018],'f050b7',GLOW,aux=.35)
    for j,s in enumerate([7.16,21.,42.,53.3]):
        m.bars([s,0,-2.986],[s,.71,-2.986],.787,'ec9ec4',ROCK,13,.562)
        for y in [.13,.19,.59,.673]:
            m.ring([s,y,-2.986],.711,.067,'8b4aaa',METAL,'y',24,6)
        def turn(t,_,s=s):
            delta=route.distance(t)-s
            return shift([s,.71,-2.986])@ry(np.clip(delta*.26,-1.11,.95))@scale(1.534)
        with world.animated(('bust',j),turn) as a:bust(a)
    for j in range(8):
        x=12.2*j+.36
        with m.group(shift([x,1.46,-16.8])@rx(.131)@ry(.132)) as a:
            a.ring([0,0,0],1.59,.147,'2b4783',ENAMEL,seg=20,sides=5)
            a.ring([0,0,.11],1.59,.029,'28fff0',GLOW,seg=20,sides=6,aux=.84)
    world.airborne(25,1706,['51fff4','ffa0eb','ffbc66'],.029)
