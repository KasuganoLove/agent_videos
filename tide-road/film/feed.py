"""A vertical mobile postcard passing through a coastal town."""
from panel import *
from vestments import star,collar
from screenage import palm

def courier(m,rig):
    with m.group(bone=rig.get('head')) as b:
        b.loft([[.125,2.114,0,.265,.221],[.122,2.148,0,.285,.247],[.127,2.311,0,.234,.201],
          [.12,2.383,0,.085,.079],[.131,2.392,0,.06,.069]],'ff374d',ENAMEL,'y',30,4)
        b.ring([.116,2.125,.0],.244,.016,'3c1641',ENAMEL,'y',34)
        b.ball([.298,2.157,0],[.186,.019,.211],'f55924',ENAMEL,rz(-.041),seg=23)
        b.tube([[.019,2.278,0],[.069,2.384,0],[.16,2.382,0],[.28,2.31,.0]],.024,'fff8da',CLOTH,8,4)
        for s in [-1.,1.]:
            b.bars([.047,2.134,s*.222],[.15,1.836,s*.139],.013,'3d1d43',CLOTH,8)
            star(b,[.139,2.225,.252*s],.064,'ffe14f',5,.71)
    with m.group(bone=rig.get('body')) as b:
        b.loft([[-.762,1.371,0,.121,.216],[-.493,1.318,0,.272,.338],[-.215,1.336,0,.302,.322],
            [.021,1.359,.0,.246,.246],[.172,1.357,0,.087,.173]],'ec285a',CLOTH,'x',24,4)
        collar(b,1.601,.206,.141,'4cd6c6','1f3249')
        for s in [-1.,1.]:
            b.tube([[-.05,1.518,s*.184],[.073,1.373,s*.207],[.095,1.244,s*.162]],.045,'efcb67',CLOTH,9,5)
    with m.group(bone=rig.get('frame')) as b:
        b.box([-.77,.971,.0],[.417,.291,.436],'eee14f',ENAMEL)
        b.box([-.768,1.104,.0],[.449,.052,.471],'19b3b8',CLOTH)
        b.box([-.965,.97,.0],[.029,.116,.191],'ee4051',CLOTH)
        star(b,[-.761,.966,.226],.101,'1c607a',5)
    with m.group(bone=rig.get('steer')) as b:
        b.ball([.559,1.14,.0],[.104,.059,.076],'ff4461',ENAMEL,seg=13)

def street(world):
    m=world.solids;far=world.far;route=world.route;r=world.rng
    roadbed(m,route,-76,126,'f2bb8a','9e7769',.4)
    for j in range(-54,114):
        p=vec(j*1.076,.006,.002)
        m.box(p,[.61,.009,.053],'fff6bb',GLOW,aux=.37)
        for s in [1.,-1.]:
            m.box(p+[0,.02,1.78*s],[1.01,.058,.106],'f3584b' if j%2 else 'fef4d7',MATTE)
        if j%6==1:
            for s in [-1,1]:
                a=p+vec(0,-.153,2.096*s)
                if s==1 and (j<17 or j>26):continue
                m.bars(a,a+UP*4.,.051,'3b4555',METAL,11,.034)
                m.bars(a+UP*3.97,a+UP*3.97+Z*s*.911,.04,'2b414e',METAL,10)
                m.ball(a+UP*3.96+Z*s*.94,[.086,.118,.187],'fffeda',GLOW,seg=13,aux=.21)
                m.box(a+UP*2.52,[.053,1.147,.441],'ed412c' if j%3 else '27b8ae',ENAMEL)
        if j%5==3:
            H=r.uniform(3.57,12.)
            c=r.choice(['ffe19c','ffa575','f9afae','9ce0d3','ace0e1','fff7cc'])
            s=r.choice([-1,1])
            with far.group(shift([j*1.076,-3.93,s*9.7])) as home:
                home.box([0,H*.5,0],[4.,H,4.1],c,ROCK)
                for i in range(int((H-.5)/1.4)):
                    for x in [-1.16,.0,1.16]:
                        home.box([x,1.2+i*1.4,-s*2.061],[.68,.71,.064],'30577a',GLASS)
                        home.box([x,.813+i*1.4,-s*2.146],[.798,.079,.271],'f5ffe2',ROOF)
                home.box([.0,H,.0],[4.15,.18,4.33],'2b6173',ROOF)
        if j%7==1:
            with far.group(shift([j*1.076,-3.72,-4.89])@scale([.617,1.122,.731])) as t:palm(t,r)
    world.flock(0.,42.,21)
    world.airborne(25,760,['fda258','91ffdf','fffede'],.032)
