"""A night port cut into a row of low islands and a keeper's garden at dawn."""
from props import *

def painted_tree(m,seed):
    r=random.Random(seed)
    rng=np.random.default_rng(seed)
    for k in range(5):
        h=1. if k==0 else r.uniform(.416,.91)
        x=(k%2*2-1)*r.uniform(.047,.099) if k else 0.
        z=r.uniform(-.06,.06)
        a=r.uniform(-.093,.069)
        t=np.linspace(0.,1.,41)
        spine=np.stack([x+.05*t*np.sin(4.2*t+a*42)+a*t**3,h*t,z+.024*t*np.sin(9.*t+seed)],1)
        amp=(1.-t)**.44*(.68+.32*np.sin(3.6*t))*(.106 if k==0 else .072)
        angle=np.arange(14)*TAU/14.
        c=rgb(r.choice(['223946','162f43','17293e','284454','254450']))
        p=spine[:,None,:]+amp[:,None,None]*(np.cos(angle)[None,:,None]*X+np.sin(angle)[None,:,None]*Z)
        p[:, :, 0]+=rng.uniform(-.13,.13,(41,14))*amp[:,None]
        m.grid(p,c* rng.uniform(.72,1.16,(len(t),14,1)),LEAF,wrap=True,aux=.026)
        for j in range(40):
            q=r.uniform(.01,.889)
            a=TAU*r.random()
            pos=spine[round(40*q)]+vec(cos(a),0,sin(a))*amp[round(40*q)]
            end=pos+vec(.027*cos(a)+.021*sin(q*15+.4),r.uniform(.037,.109),.02*sin(a))
            tip=mix(pos,end,.36)-vec(.019*sin(a),0,-.019*cos(a))
            shade=r.choice(['447582','284554','2f5060','1e3643','0f2632','324963'])
            m.poly([pos,tip,end,2.*mix(pos,end,.36)-tip],shade,LEAF,aux=.038)

def night_home(m,x,z,w,h,dyaw,col,seed):
    r=random.Random(seed)
    with m.group(shift([x,-2.56,z])@ry(dyaw)) as home:
        home.bars([0,-1.,0],[0,.11,0],.85*w,'1a2e41',ROCK,12,.79*w,True)
        home.box([0,.07,0],[w+.41,.18,2.71],'4f5763',ROCK)
        home.box([0,h*.5,0],[w,h,2.4],col,ROCK)
        for side in [-1,1]:
            a=1.21*side
            home.poly([[-w*.50,h,a],[0,h+w*.36,a],[w*.50,h,a]],rgb(col)*1.1,ROCK)
            home.box([side*.262*w,h+w*.156,0],[w*.664,.115,2.91],'1e3055',ROOF,rz(-side*.638))
            for f in (.24,.696):
                home.box([side*.253*w,h+w*.156,-1.32+f],[w*.64,.129,.04],'44506d',ROOF,rz(-side*.638))
            for dx in [-.493,.493]:home.box([w*dx,h*.5,a],[.11,h,.07],'201d39',TIMBER)
            for j in range(1 if h<2.67 else 2):
                y=h-.588-j*1.19
                if y<.48:continue
                tint=r.choice(['f4ae4d','fa8438','eac470','202c41','182343'])
                lit=tint[0] in 'fe'
                home.box([side*w*.244,y,1.218],[.38,.67,.045],'412f40',ROOF)
                home.box([side*w*.244,y,1.244],[.289,.542,.03],tint,GLOW if lit else GLASS,aux=.88 if lit else .06)
                home.box([side*w*.244,y+.08,1.269],[.292,.032,.025],'5b4741',TIMBER)
                home.box([side*w*.244,y-.28,1.259],[.424,.045,.139],'737585',ROCK)
                home.box([side*(.5*w+.007),y,.48],[.032,.526,.292],tint,GLOW if lit else ROOF,aux=.77)
        home.box([0,h+.32*w,0],[.182,.143,3.08],'2e435d',ROOF)
        home.box([-.23*w,h+.41,-.49],[.237,1.2,.29],'2c2d43',ROCK)
        home.box([-.23*w,h+1.05,-.49],[.3,.12,.33],'515363',ROOF)
        home.box([0,.52,1.223],[.387,.9,.044],'121f32',TIMBER)
        home.ball([.217,.831,1.286],.052,'ff964c',GLOW,seg=8,aux=1.14)
        for j in range(4):
            home.box([0,.101+j*.063,1.86-j*.13],[.73,.11,.14],'36445e',ROCK)
        if seed%3:
            for u in [-.91,.91]:
                home.bars([u,-.32,1.55],[u,.636,1.55],.046,'21313b',TIMBER,6)
                home.ball([u,.64,1.55],.057,'f9aa51',GLOW,seg=7,aux=.84)
            home.box([0,.107,1.6],[2.13,.083,.42],'38394e',TIMBER)

def starside(world):
    m=world.far
    r=random.Random(50945)
    for j in range(16):
        x=j*9.66-28
        z=r.uniform(-12.,-8.1)
        with m.group(shift([x,-2.64,z])@ry(r.uniform(-.43,.65))@scale(r.uniform(.41,.82))) as f:
            boatshell(f,colorA='273551',cream='567093',sail=True)
            f.ball([.0,1.14,.73],.154,'ffac4a',GLOW,seg=10,aux=1.18)
        for k in range(5):
            wavelet(m,[x+r.uniform(-2.3,2.),-2.61,z+r.uniform(-1.33,1.06)],r.uniform(.44,1.3),r.choice(['58cce5','cca050','305c81']),31)
    for j,(x,z,h) in enumerate([(30,-26,9.6),(67,-29,10.25),(103,-24,9.),(-6,-41,8.76)]):
        with m.group(shift([x,-2.7,z])@ry(-.34)) as bell:
            bell.box([0,.34*h,0],[2.79,.7*h,2.79],'304b65',ROCK)
            for a in [.59,.67,.81]:
                bell.box([0,a*h,0],[3.1,.109,3.1],'71859c',ROCK)
            for a in [-1,1]:
                for b in [-1,1]:bell.box([1.21*a,h*.74,1.21*b],[.25,.17*h,.25],'18243d',TIMBER)
            bell.bars([0,h*.80,0],[0,h*1.24,0],2.36,'243352',ROOF,4,.016,True)
            bell.bars([0,h*1.235,0],[0,h*1.32,0],.031,'b68e58',GOLD,6,.012)
            bell.ball([0,h*1.30,0],.115,'ffd05b',GLOW,seg=9,aux=1.08)
            bell.bars([0,h*.693,0],[0,h*.79,0],.61,'ffb645',GLOW,12,.38,aux=.68)
            bell.ring([0.,h*.517,1.407],.718,.056,'ffbc56',GLOW,seg=31,sides=5,aux=.67)
            bell.bars([0,h*.517,1.412],[.019,h*.57,1.413],.051,'ffb051',GLOW,6,aux=.74)

def garden(world):
    from coastal import maritime_pine
    m=world.solids;r=random.Random(16637)
    route=world.route;s=route.length
    at=world.beacon-UP*(.87*16.)
    # Stonework at the end of the quay. Extend the keeper's walls below grade.
    with platform(m,route,s+14.3) as hut:
        hut.box([0,-.172,0],[3.71,.61,3.61],'674c39',ROCK)
        for i in range(6):
            y=1.73+i*.079
            hut.box([0.,y,0],[3.697,.019,3.522],'a67652',TIMBER)
        for side in [-1,1]:
            hut.box([1.81*side,1.11,1.676],[.08,2.27,.08],'75483b',TIMBER)
            hut.box([.347*side-.87,1.06,1.796],[.05,2.12,.08],'654434',TIMBER)
        hut.box([-.88,2.176,1.846],[1.03,.138,.286],'543734',TIMBER)
        hut.ball([-.641,1.13,1.816],.043,'dd9251',GOLD,seg=9)
        for i in range(3):
            hut.box([-.88,.076-i*.085,1.928+i*.17],[1.01,.161,.233],'826145',ROCK)
    with m.group(shift(at)@ry(.20)) as tower:
        tower.box([0,1.71,3.51],[1.49,2.8,.36],'794937',TIMBER)
        tower.box([0,1.6,3.721],[1.161,2.55,.138],'275557',TIMBER)
        tower.bars([0,2.767,3.53],[0,2.767,3.73],.748,'723826',TIMBER,24)
        tower.bars([0,2.767,3.741],[0,2.767,3.749],.50,'fca457',GLOW,24,aux=.23)
        tower.box([0.,2.753,3.76],[1.57,.112,.098],'72422f',TIMBER)
        for count in range(6):
            tower.box([-.52+.208*count,1.5,3.817],[.023,2.31,.011],'1c373b',TIMBER)
        tower.ball([.393,1.31,3.82],.065,'fdba61',GOLD,seg=10)
        for i in range(4):
            tower.box([0,.497-i*.075,3.95+i*.221],[1.84,.16,.24],'ad794b',ROCK)
        for j in range(11):
            a=2.065+j*.129
            p=vec(cos(a)*6.38,.24,sin(a)*6.38)
            tower.bars(p,p+UP*.72,.048,'555034',METAL,8)
            if j:
                tower.bars(last+UP*.684,p+UP*.684,.036,'574134',METAL,6)
            last=p
    for j in range(43):
        d=s-12+j*.627
        for side in [-1.,1.]:
            if side<0 and d<83:continue
            p=route.side(d,side*r.uniform(2.29,2.89),-1.07)
            if side<0 and d>s+2:continue
            rough_sphere(m,p,[1.48,r.uniform(.79,1.29),r.uniform(.84,1.51)],
                         r.choice(['855840','79533e','764b36','7d6551']),r,8,.239,ROCK,rz(.147))
    for i in range(98):
        x=r.uniform(s+.92,s+15.7)
        if s+12.<x<s+15.6:continue
        p=route.point(x,r.uniform(1.98,2.87),-.21)
        size=r.uniform(.10,.51)
        leaf_cloud(m,p,[size,.75*size,.91*size],r,['325647','6b824c','829947','899449','544f2e'],34,size*.62)
    for i in range(3):
        with m.group(shift(at+vec(6.+i*1.16,.23,6.36-i*.53))@ry(r.uniform(-.67,.45))@scale(3.4-i*.362)) as a:
            maritime_pine(a,613+i)
    flora(m,route,s-10,s+13,2500,['b19759','978938','c4994f','729450'],444,.34,.466,-.173)
