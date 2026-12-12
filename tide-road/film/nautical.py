"""Weatherproof silvers, impasto sky, clockwork brass and a lighthouse keeper."""
from vestments import *
from bicycle import FRONT,REAR
from route import *
from panel import PRINT

CYAN='69eae7';MID='4a95be';DEEP='14243b';SEA='103b61';GOLDEN='fac35c';CREST='e54423';OLIVE='496880'
def stormcoat(m,rig):
    with m.group(bone=rig.get('head')) as b:
        b.loft([[.073,2.119,0,.232,.211],[.08,2.173,0,.249,.228],[.085,2.242,0,.197,.194],
            [.066,2.31,0,.113,.127],[.064,2.337,.0,.056,.072]],'183349',ENAMEL,'y',28,4)
        for y,col in [(2.156,'bc802e'),(2.188,'8f532c')]:
            b.ring([.086,y,0],.232,.011,col,ENAMEL,'y',41,6)
        b.tube([[.103,2.312,-.09],[.0,2.253,0.],[-.241,2.306,.0],[-.483,2.299,0.]],
              [.04,.065,.028,.002],GOLDEN,ENAMEL,9,4)
        for s in [-1,1]:
            b.tube([[-.095,2.063,.134*s],[.081,2.077,.203*s],[.214,2.074,.202*s]],
                [.036,.033,.032],'382d26',CLOTH,9,5)
            with b.group(shift([.27,2.067,.18*s])@ry(.409*s)@scale([1.,1.,s])) as a:
                a.ring([0,0,.003],.084,.022,'132337',METAL,seg=33)
                a.ring([0,0,.019],.081,.012,'a66b21',GOLD,seg=37)
                a.ring([0,0,.024],.071,.003,BONE,METAL,seg=37)
                a.tube([[-.045,.039,.046],[-.021,.053,.048],[.022,.052,.039]],.005,'d8ffff',GLOW,7,3,aux=.33)
                for j in range(6):a.ball([.085*cos(TAU*j/6),.085*sin(TAU*j/6),.034],.006,'909fae',METAL,seg=9)
    with m.group(bone=rig.get('body')) as a:
        a.loft([[-.79,1.332,0,.023,.019],[-.484,1.29,0,.261,.267],[-.26,1.336,0,.303,.272],
            [-.089,1.322,0,.276,.259],[.104,1.406,.0,.22,.192]],'1a4356',CLOTH,seg=26,curve=4)
        collar(a,1.624,.206,.165,'efa21e','804314')
        for j in range(3):
            a.bars([.052,1.542-.061*j,.193],[.052,1.542-.061*j,.228],.014,'dac894',METAL,8)
    for s in [-1,1]:
        with m.group(bone=rig.get(('wing',s))) as a:
            with a.group(scale([1.,1.,s])) as b:
                for j in range(9):
                    t=j/8.
                    vane(b,[-.069,1.456,.296],[-1.087+.461*t,1.543-.293*t,.302],
                         .056,['2e516a','194053','273e5b'][j%3],'688b9c')
                b.tube([[-.462,1.513,.346],[-.428,1.419,.362],[-.342,1.286,.336]],[.036,.034,.021],
                       'fcaf36',CLOTH,9,4)
                for j in range(3):
                    taper(b,[[-.352+j*.084,1.491,.365],[-.313+j*.081,1.408,.368],[-.246+j*.072,1.339,.351]],.014,'d4e6da')
        with m.group(bone=rig.get(('flight',s))) as a:
            for j in range(18):
                t=j/17
                z=(.285+1.24*t)*s
                y=1.502+.175*sin(pi*.844*t)
                a.tube([[.029,y,z],[-.202,y+.007,z],[-.47,y-.021,z+.064*s*t]],
                      [.004,.009,.001],'557783',MATTE,6,4)
            for j in range(4):
                t=j/3.
                plume(a,[-.098,1.58,1.253*s],[-.71+.88*t,1.568+.177*t,(1.971+.22*t)*s],
                    .092,['243c57','466b82'][j%2],.013)
    with m.group(bone=rig.get('frame')) as b:
        b.loft([[-.942,.666,.0,.028,.044],[-.906,.681,0,.114,.24],[-.583,.671,0,.101,.244],[-.471,.682,.0,.024,.031]],
            '32495f',CLOTH,seg=16,curve=3)
        for z in [-.246,.246]:
            b.box([-.77,.701,z],[.31,.119,.012],'a56f1b',CLOTH)

def high_sky(m,rig):
    # Volumetric paint curls. They follow the cheek, plumage and wheel bones.
    accents=['2469ac','59b2c3','c9cf73','377dbc','104581','5de6d9']
    def whirl(b,x,y,z,r,ph):
        for i in range(9):
            t=np.linspace(.046,1.,57)
            a=ph+8.6*t+i*TAU/9
            p=np.stack([x+r*t*np.cos(a),y+r*t*np.sin(a),z+.009*np.sin(t*5+i)],1)
            k=i%3
            b.tube(p,(.021+.039*np.sin(pi*t))*r,accents[(i+1)%6],GLOW if k==1 else MATTE,6,aux=.47)
            b.tube(p[6:]+Z*.006,.011*r,'f3d978' if k==2 else '9be6f6',GLOW,5,aux=.17)
        b.ball([x,y,z+.018],r*.18,'ffd457',GLOW,seg=16,aux=1.34)
        b.ring([x,y,z+.014],r*.258,r*.039,'fcad39',GLOW,seg=22,sides=6,arc=(0.,5.47),aux=.91)
    with m.group(bone=rig.get('head')) as a:
        for j in range(8):
            f=j/7.
            taper(a,[[.183,2.186,.061],[-.064,2.209+.086*f,.104],
                   [-.303,2.334+.117*f,.129],[-.48-.24*f,2.226-.169*f,.099]],
                 .046,accents[(j+1)%6],GLOW if j%2 else FEATHER)
        for s in [-1,1]:
            with a.group(scale([1.,1.,s])) as a1:
                whirl(a1,.047,2.09,.221,.137,.2)
                a1.ring([.276,2.068,.206],.061,.006,'f4d174',GLOW,seg=22,sides=7,aux=1.06)
                for t in np.linspace(.0,2.44,7):
                    a1.ball([.104+.161*cos(t),2.025+.192*sin(t),.21],.0041,'fff7ca',GLOW,seg=9,aux=.76)
                a1.tube([[.322,2.019,.152],[.572,1.984,.153],[.911,1.948,.099],[1.235,1.899,.024]],
                      [.005,.008,.007,.003],'ffe06b',GLOW,7,5,aux=.73)
    for s in [-1.,1.]:
        with m.group(bone=rig.get(('wing',s))) as wing:
            with wing.group(scale([1,1,s])) as b:
                for k in range(18):
                    t=k/17
                    col=accents[(k+3)%6]
                    taper(b,[[-.066,1.43,.311],[-.365,1.311+t*.21,.362],
                       [-.676-.23*t,1.246+t*.206,.34],[-1.22-.14*t,1.489+.205*t-.064*cos(t*6.),.267]],
                       .032,col,MATTE if k%5 else GLOW)
                whirl(b,-.31,1.382,.394,.201,.0)
                for j in range(7):
                    x=-.551-.09*j
                    star(b,[x,1.41+.106*sin(j*.89),.368],.017+j*.001,'ffe295',4,1.31)
    with m.group(bone=rig.get('frame')) as a:
        for s in [-1,1]:
            with a.group(scale([1.,1.,s])) as b:
                b.box([-.78,.735,.229],[.241,.147,.046],'143162',PRINT)
                for i in range(3):
                    b.box([-.837+i*.063,.731,.257],[.031,.069,.013],'ffc043',GLOW,aux=.62)
                b.poly([[-.937,.793,.266],[-.81,.883,.266],[-.63,.793,.266]],'26659e',METAL)
        for j in [-1,1]:
            a.bars([-.454,.526,.07*j],[.37,.761,.07*j],.0032,'ddab4d',GLOW,6,aux=.49)

def cog(a,r,n,tone=GOLDEN):
    a.ring([0,0,0],r,r*.112,tone,GOLD,seg=2*n,sides=8)
    a.ring([0,0,0],r*.77,r*.036,'ef944b',METAL,seg=2*n,sides=7)
    for i in range(n):
        f=i*TAU/n;v=vec(cos(f),sin(f),0.)
        a.box(1.084*r*v,[.226*r,.149*r,.129*r],tone,GOLD,rz(f))
        if i%3==0:
            a.bars(r*.126*v,r*.826*v,.043*r,tone,METAL,7)
    a.bars(Z*-.022,Z*.022,r*.187,tone,GOLD,11)
    a.ball(Z*.024,.077*r,CYAN,GLOW,seg=9,aux=.914)
def clockcoat(m,rig):
    with m.group(bone=rig.get('body')) as b:
        collar(b,1.642,.185,.076,'183341','ff9b38')
        for j in range(6):
            p=vec(.055,1.701+.041*j,0)
            b.bars(p,p+UP*.037,.142 if j%2 else .166,'243347' if j%2 else 'cb703e',METAL,23)
            b.ring(p+[0,.014,0],.166,.005,CYAN,GLOW,'y',28,6,aux=.77)
        b.ball([-.321,1.32,.173],[.4,.224,.148],DEEP,ENAMEL,seg=26)
        b.bars([-.803,1.38,0],[-.887,1.831,0],.021,'db7541',GOLD,11)
        for i in [-1,1]:
            b.ring([-.895+.076*i,1.81,.0],.081,.018,'d48442',GOLD,seg=29)
        for i in range(12):
            p=vec(-.155-.028*i,1.212-.034*sin(pi*i/12),.288)
            b.ball(p,.01,'ffc263',GOLD,seg=8)
    with m.group(bone=rig.get('head')) as b:
        for s in [-1.,1.]:
            with b.group(scale([1.,1.,s])) as eye:
                eye.ball([.157,2.103,.164],[.154,.113,.062],DEEP,METAL,seg=21)
                with eye.group(shift([.247,2.074,.222])@ry(.32)) as a:
                    cog(a,.12,21)
                    a.bars([0,0,-.006],[0,0,.027],.081,DEEP,METAL,27)
                    a.ring([0,0,.028],.068,.007,CYAN,GLOW,seg=32,sides=6,aux=1.5)
                    a.ball([.013,0.,.036],[.038,.043,.017],CYAN,GLOW,seg=18,aux=1.52)
                eye.tube([[.31,2.048,.162],[.576,2.029,.169],[1.211,1.922,.05]],
                          [.008,.007,.005],'99f9f2',GLOW,8,6,aux=1.3)
                for j in range(5):
                    x=.46+.099*j
                    eye.bars([x,1.938-j*.006,.151-j*.011],[x+.036,1.728+.025*j,.107],.006,'f69958',METAL,6,.004)
                    eye.ball([x,1.929,.159-.01*j],.009,'c78143',GOLD,seg=9)
                for j in range(4):
                    vane(eye,[.123,2.068,.191],[-.422+.077*j,2.09+.106*j,.126],.059,OLIVE,'fd9545')
        b.bars([-.01,2.171,0],[-.114,2.482,0],.014,'c37b34',METAL,10,.009)
        b.ball([-.114,2.482,0],.034,'f64e22',GLOW,seg=12,aux=1.46)
    with m.group(bone=rig.get(('wing',1))) as wing:
        for j in range(7):
            vane(wing,[-.293,1.476,.291],[-1.11+.041*j,1.271+.069*j,.231],.052,DEEP,'d19456')
            wing.bars([-.501,1.457,.301],[-1.041+.044*j,1.307+.051*j,.255],.005,
                    CYAN if j%2 else GOLDEN,GLOW,6,aux=.86)
    for j in range(3):
        with m.group(bone=rig.get(('wheelwork',j))) as b:
            with b.group(shift([-.281-.21*j,1.385+.026*j,.363+.006*j])) as g:
                cog(g,[.129,.076,.109][j],[24,15,21][j],['f1b05c','c36836','dc9457'][j])
    with m.group(bone=rig.get('frame')) as a:
        a.box([-.743,.88,0.],[.304,.13,.23],DEEP,ENAMEL)
        for x in [-.823,-.737,-.651]:a.box([x,.878,.13],[.034,.058,.01],CYAN,GLOW,aux=.9)
def mariner(m,rig):
    with m.group(bone=rig.get('head')) as a:
        with a.group(shift([.11,2.198,0])@rz(.104)) as cap:
            cap.bars([0,-.047,0],[0,.029,0],.19,DEEP,CLOTH,26,.204)
            cap.loft([[.0,.013,.0,.202,.199],[-.027,.076,.0,.258,.216],
                     [-.059,.152,.0,.233,.21],[-.053,.193,.0,.157,.156],[-.053,.201,.0,.063,.061]],BONE,CLOTH,'y',28,4)
            cap.ring([0,.027,0],.21,.012,'e9a247',GOLD,'y',26)
            cap.ball([.177,-.039,.0],[.143,.021,.207],DEEP,CLOTH,rz(-.153),seg=23)
            cap.ball([.059,.073,.216],[.068,.068,.017],SEA,ENAMEL,seg=19)
            cap.ring([.059,.102,.24],.012,.004,GOLDEN,GOLD,seg=13,sides=5)
            cap.bars([.059,.094,.24],[.059,.043,.24],.005,GOLDEN,GOLD,7)
            cap.tube([[.022,.064,.24],[.06,.034,.24],[.094,.065,.24]],.007,GOLDEN,GOLD,6,4)
    with m.group(bone=rig.get('body')) as b:
        b.loft([[-.674,1.317,0,.093,.186],[-.541,1.271,0,.235,.232],
            [-.254,1.303,0,.293,.296],[-.012,1.332,.0,.268,.281],
            [.128,1.39,.0,.212,.198],[.205,1.413,0,.109,.139]],'154271',CLOTH,'x',23,4)
        for j in range(2):
            b.tube([[-.504,1.251+j*.031,.228],[-.31,1.185+j*.033,.281],[-.005,1.23+j*.03,.276],
                  [.159,1.301+j*.03,.165]],[.005,.011,.011,.004],BONE,CLOTH,7,4)
        for i in range(3):b.ball([.113,1.376+.047*i,.232],.017,GOLDEN,GOLD,seg=10)
    with m.group(bone=rig.get('frame')) as a:
        for k in range(8):
            a.ring([-.773,.687,.264],.124,.031,CREST if k%2 else BONE,CLOTH,seg=12,sides=10,
                   arc=(k*TAU/8,(k+1)*TAU/8))
        a.ring([-.773,.687,.264],.169,.006,'cfad6a',ROPE,seg=32,sides=6)
        a.bars([-.75,.715,.242],[-.75,.715,.274],.066,SEA,ENAMEL,seg=20)
        star(a,[-.75,.715,.277],.061,GOLDEN,4)
    for s in [-1.,1.]:
        with m.group(bone=rig.get(('reach',s))) as a:
            a.loft([[-.12,1.434,.238*s,.082,.057],[.024,1.387,.259*s,.098,.083],[.151,1.302,.29*s,.072,.058],
                   [.224,1.247,.319*s,.062,.049]],SEA,CLOTH,'x',18,4)
            for j in range(2):
                a.ring([.18+.033*j,1.268-.02*j,.313*s],.069,.008,BONE,CLOTH,'x',17,5)
def gear(m,rig,e):
    {5:stormcoat,6:high_sky,7:clockcoat,8:mariner}[e](m,rig)
