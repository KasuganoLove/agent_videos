"""A frieze walking out of an ochre cliff. Herd and herders turn towards the rider."""
from props import *

def ox(m,c,light):
    # Carved negative spaces separate back legs from front ones.
    m.loft([[-1.1,.81,0,.019,.012],[-.92,.86,0,.31,.051],[-.34,.89,0,.383,.073],
            [.2,.9,0,.344,.081],[.51,.977,0,.37,.066],[.67,1.,0,.213,.051],
            [.79,1.09,0,.127,.018]],c,MATTE,'x',12,2,True)
    for q in [-1.,1.]:
        for k in [-1.,1.]:
            x=q*.66-.09+.069*k
            m.tube([[x,.86,k*.028],[x-.053,.49,k*.028],[x+k*.12,.094,k*.035],
                   [x+.055+k*.12,.027,k*.035]],[.084,.05,.019,.038],c,MATTE,6)
    m.tube([[-.982,1.,0],[-1.21,.88,0],[-1.3,.56,.04],[-1.21,.37,.047]],
           [.03,.017,.012,.046],c,MATTE,6,4)
    for i in range(6):
        x=-.82+.192*i
        m.tube([[x,1.14,.078],[x+.064,.935,.083],[x+.037,.713,.086]],[.017,.046,.012],light,MATTE,6)

def horn(m,c,light):
    m.loft([[.59,1.018,0,.075,.027],[.813,1.16,0,.177,.082],
            [1.037,1.073,0,.118,.085],[1.21,1.033,0,.054,.02]],c,MATTE,'x',13,2)
    for i in [1.,-1.]:
        m.tube([[.803,1.251,0],[.802+.169*i,1.416,.03],[.811+.343*i,1.577,.027],
            [.808+.335*i,1.776,.012],[.784+.25*i,1.81,.012]],[.05,.039,.022,.012,.001],c,MATTE,6,4)
    m.ball([.942,1.176,.086],.028,light,MATTE,seg=8)

def sahara(world):
    r=world.rng;m=world.solids
    iron='7f341f';red='ad4324';chalk='edc17c'
    m.box([13,1.1,-3.46],[98,19,1.16],'d08f61',ROCK)
    for k in [-1,1]:
        for i in range(68):
            x=i*1.12-19
            rough_sphere(m,[x,1.71+k*r.uniform(3.05,4.2),-3.18],
                [r.uniform(.5,2.4),r.uniform(.57,1.67),r.uniform(.29,1.98)],
                r.choice(['804834','ad6034','86503d','a46948']),r,9,.22,ROCK)
    seal(m,[1.86,2.34,-2.804],.48,red,iron)
    for x in [-11,-7.7,-5.3,3.59,8.53,14.73,27.59,33.2,39.4]:
        h=1.03 if x<2 else 1.48+.39*cos(x)
        antelope(m,x,.43+.137*sin(x*2),-2.777,h,1 if x<.0 else -1,iron)
        antelope(m,x+1.41,1.86,-2.788,.69,1,red)
    for i,x in enumerate([-3.2,5.23,6.74,10.8,17.52,20.34,25.6,31.,35.44,38.]):
        hiker(m,x,.23,-2.78,r.uniform(1.53,1.94),1 if i%2 else -1,iron)
    for i,x in enumerate([-9.4,12.2,18.5,22.7,29.51,37.1,41.2]):
        f=1 if i%2 else -1
        basis=shift([x,.21,-2.594])@scale([f*1.23,1.26,1.])
        with m.group(basis) as oxen:ox(oxen,red,chalk)
        hit=float(np.interp(max(1.,x),ARC,TIMES))
        def watch(t,_,basis=basis,hit=hit):
            turn=ease(hit-.61,hit+.11,t)*(1.-ease(hit+.76,hit+1.67,t))
            return basis@pivot([.605,1.014,0],rz(.233*turn)@ry(-.62*turn))
        with world.animated(('horns',i),watch) as head:horn(head,iron,chalk)
    for x in [-5.64,-1.79,2.74,7.46,10.31,15.92,22.,29.49,36.09]:
        with m.group(shift([x,2.116+.49*cos(x),-2.714])@rz(.08*x)@scale(1.32)) as palm:
            palm.ball([0,0,0],[.074,.097,.012],red,seg=12)
            for j in range(-2,3):
                palm.tube([[j*.022,.028,0],[j*.051,.114-.01*j*j,0],[j*.063,.219-j*j*.025,0]],
                              [.021,.014,.010],red,MATTE,6,3)
    for i in range(144):
        x=r.uniform(-9.,47.)
        m.ball([x,.123+.056*sin(x*.49),-2.708],[.0235,.029,.008],iron,MATTE,seg=7)
    roadbed(m,world.route,-48,74,'bc8050','754539',.97,half=5.,strip=False)
    for j in range(244):
        x=r.uniform(-10,58);z=r.choice([-1.,1.])*r.uniform(.88,2.69)
        h=r.uniform(.015,.127)
        rough_sphere(m,[x,-h*.37,z],[h*1.6,h,h],r.choice(['9e5f3a','a7552c','9d652b']),r,6,.31,ROCK)
    world.airborne(25,1789,['ffbf6f','fdbb6b','bd5722'],.015)
