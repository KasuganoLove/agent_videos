"""The stone, line, landscape and freehand pelicans share only the moving joint pivots.
Ink is laid on curved lozenges and ribbons whose cross-section is the brush pressure.
"""
import random
from geometry import *
from bicycle import R,BB,FRONT,REAR,LAMP
from vestments import woven_hat

PAPER='fbfaf6'
BLACK='141414'
GRAY='4b4b4b'
PALE='d9d9d9'

def tang_silk(m,rig):
    # Long double-edged bai-miao bands, each with a different twist. The
    # vertex stage carries a wave down the full length while fixing the knot.
    with m.group(bone=rig.get('body')) as a:
        for k,points in enumerate([
           [[.093,1.607,.141],[-.21,1.585,.166],[-.59,1.913,.195],[-.938,2.045,.231],
            [-1.456,1.84,.173],[-1.91,1.747,.104],[-2.371,2.061,.063],[-2.85,2.19,.071]],
           [[.011,1.577,.183],[-.27,1.566,.23],[-.77,1.816,.231],[-1.23,1.721,.205],
            [-1.604,1.27,.18],[-2.06,1.138,.259],[-2.405,1.474,.27]],
           [[.083,1.581,.176],[-.27,1.57,.154],[-.62,1.581,.197],[-1.037,1.841,.211],
            [-1.536,1.447,.237],[-1.94,1.351,.22],[-2.483,1.64,.174]]]):
            v=catmull(points,17);u=np.linspace(0.,1.,len(v))[:,None]
            d=norm(np.cross(np.gradient(v,axis=0),Z))
            twist=.7*np.sin(12.*u+k)+u*(3.16 if k else 4.96)
            d=d*np.cos(twist)+Z*np.sin(twist)
            w=(.036 if k else .076)*(.34+.66*np.sin(pi*u)**.34)
            for j in (-1.,1.):
                a.tube(v+j*d*w,.0047,BLACK,47,6)
            lower=v-d*w;upper=v+d*w
            a.grid(np.stack([lower,upper],1),PAPER,47)
            a.tube(v-d*w*.643+Z*.004,.0028,GRAY,47,5)
        for i in range(6):
            points=[[-.123,1.46,.31],[-.431,1.28-i*.017,.33],[-.84,1.074+.051*i,.344],
                   [-1.26,1.231+.036*i,.38],[-1.71,1.092+.084*i,.359]]
            stroke(a,points,[.001,.006,.007,.003,.0007],BLACK,47)

def han_cap(m,rig):
    with m.group(bone=rig.get('head')) as a:
        a.loft([[.103,2.117,0,.156,.128],[.092,2.256,0,.167,.119],
            [.05,2.359,0,.107,.08],[.018,2.382,0,.114,.089]],PAPER,41,'y',12)
        for y in [2.197,2.266]:stroke(a,[[-.078,y,.184],[.23,y+.026,.184]],.008,BLACK)
        a.box([.079,2.407,0],[.48,.048,.31],PAPER,41,rz(-.074))
        for i in range(4):
            stroke(a,[[.053,2.398,.0],[-.258,2.406,.102],[-.589,.076*i+2.252,.071]],[.01,.033,.001],PAPER)
    with m.group(bone=rig.get('body')) as a:
        for i in range(6):
            stroke(a,[[.062-i*.06,1.372,.384],[-.054-i*.069,1.272,.397],[-.122-.069*i,1.141,.39]],[.006,.017,.009],BLACK)
        for j in range(3):
            stroke(a,[[-.071,1.542+.036*j,.16],[.066,1.47+.036*j,.172],[.143,1.501+.036*j,.171]],.011,BLACK)

def stroke(m,points,r,color=BLACK,kind=41,curve=4):
    m.tube(points,r,color,kind,7,curve)
def brush(m,centers,radii,c=BLACK,hair=0,seed=0,edge=None,kind=41):
    p=catmull(np.column_stack([centers,radii]),7)
    axis=p[:,:3];w=np.maximum(.0001,p[:,3,None])
    n=norm(np.cross(np.gradient(axis,axis=0),Z))
    long=np.linspace(0.,1.,len(axis))[:,None]
    left=axis+n*w;right=axis-n*w
    m.grid(np.stack([left,axis+Z*.007,right],1),c,kind)
    if edge is not None:
        for l in (left,right):m.tube(l,.0038,edge,41,5)
    r=random.Random(seed+1781)
    for j in range(hair):
        fe=r.uniform(-1.06,1.07);start=r.randint(0,len(axis)//2)
        stop=r.randint(max(start+3,len(axis)*2//3),len(axis))
        line=axis+Z*.011+(fe+.04*np.sin(long*4.+fe*7.))*w*n
        col=BLACK if abs(fe)>.93 and r.random()>.3 else r.choice(['939393','f2f2f2','a4a4a4'])
        radius=r.uniform(.00042,.0037)
        m.tube(line[start:stop],radius*(np.sin(np.linspace(.07,3.1,stop-start))**.74),col,41,4)

def ink_wheel(m,x,e):
    # A hand-drawn ring has a start and a pressure falloff. Even the broken
    # arcs roll with the axle. The far tyre is deliberately more dilute.
    c=vec(x,R,0)
    if e==15:
        for j,(span,w,col) in enumerate([(1.13,.019,'181818'),(.76,.009,'626262'),(.54,.004,'a6a6a6')]):
            t=np.linspace(0.,TAU*span,121)
            a=t+x*3.4+.35*j
            size=R-.016-.013*j+.004*np.sin(4*a)+.003*sin(j)*np.cos(9*a)
            line=c+np.stack([size*np.cos(a),size*np.sin(a),t*0.],1)
            hw=w*(.09+.69*np.sin(t/span*.46)+.25*(np.cos(3.6*a)+1.))
            m.tube(line,hw,col,41,6)
        for a in np.arange(5)*TAU/5:
            stroke(m,[c,c+vec(cos(a+.069),sin(a+.069),0)*.24,c+vec(cos(a),sin(a),0)*.34],[.003,.007,.002],GRAY)
    elif e==10:
        m.ring(c,.335,.021,'f6f6f6',41,seg=61,sides=7)
        m.ring(c,.312,.008,'fbfbfb',41,seg=54,sides=7)
        for a in np.arange(14)*TAU/14:
            m.bars(c,c+vec(cos(a),sin(a),0)*.327,.008,'ededed',41,5,.004)
    elif e==3:
        # Two brush turns. The contact edge follows the same rolling circle
        # even where the second, dry stroke runs out of ink.
        for phase,span,col,thick in [(0.,1.03,BLACK,.011),(.77,.91,'424242',.008),(.9,.60,GRAY,.003)]:
            t=np.linspace(0.,span*TAU,167)
            a=t+phase*TAU
            wide=.52+.37*np.sin(2.64*t+x)+.09*np.cos(7.*a)
            rad=R-.010-.039*phase+np.sin(3.*a)*.0017
            points=c+np.stack([np.cos(a)*rad,np.sin(a)*rad,t*0.],1)
            m.tube(points,thick*(.29+wide*np.sin(np.linspace(.016,3.114,len(t)))**.45),col,41,6)
        for a in np.arange(12)*TAU/12:
            v=vec(cos(a),sin(a),0.)
            stroke(m,[c,c+v*.17+vec(-.005,.003,0),c+v*.332],[.002,.0052,.0007],GRAY)
    else:
        colors=['252525','494949','282828']
        for j,r in enumerate([.35,.339,.313]):
            m.ring(c,r,[.008,.0033,.004][j],colors[j],41,seg=85,sides=7)
        for a in np.arange(16)*TAU/16:
            m.bars(c,c+vec(cos(a),sin(a),0)*.327,.0037,GRAY,41,5,.0021)
    m.bars(c-.084*Z,c+.084*Z,.038,BLACK if e!=10 else PAPER,41,14)
    m.ring(c+.084*Z,.039,.004,PALE if e==10 else GRAY,41,seg=18,sides=5)

def vehicle(m,rig,e):
    c=PAPER if e==10 else BLACK
    thin=e==11
    a=BB;seat=vec(-.302,.957,0);fork=vec(.429,.84,0)
    def pipe(b,p,r=.016):
        if e==15:
            rr=np.linspace(r*1.24,r*.62,len(p))
            stroke(b,p,rr,c,curve=1)
        else:
            stroke(b,p,r*1.13,c,curve=1)
            if e!=10:stroke(b,np.array(p)+Z*r*.74,r*(.78 if thin else .47),PAPER if thin else '959595',curve=1)
    for x,name in [(-.649,'rw'),(.649,'fw')]:
        with m.group(bone=rig.get(name)) as b:ink_wheel(b,x,e)
    with m.group(bone=rig.get('frame')) as b:
        for j,k in [(REAR,a),(a,fork),(seat,a),(fork,[-.259,.814,.0]),(REAR,[-.256,.78,0])]:
            pipe(b,[j,k],.019)
        b.ball([-.301,.993,0],[.168,.036,.111],c,41,seg=14)
        if e==3:
            for j in [-1.,1.]:
                pipe(b,[REAR,[ -.86,.787,.086*j],[-.39,.78,.05*j]],.011)
            for y,z,dx in [(.86,-.082,-.052),(.86,.082,.0),(.968,0,.05)]:
                b.bars([-.956-dx,y,z],[-.425+dx,y,z],.074,'e1e1e1',41,19)
                for s in [-1,1]:
                    b.bars([-.69+s*(.258+dx),y,z],[-.69+s*(.309+dx),y,z],.032,GRAY,41,14)
                    b.ring([-.69+s*(.242+dx),y,z],.075,.0031,'373737',41,'x',19,5)
                for j in range(4):
                    q=.67*j-.71
                    stroke(b,[[-.903-dx,y+.074*sin(q),z+.074*cos(q)],
                              [-.712,y+.075*sin(q),z+.075*cos(q)],[-.467+dx,y+.075*sin(q),z+.075*cos(q)]],
                           [.0006,.0021,.0004],'828282')
                for x0 in [-.823,-.52]:
                    b.bars([x0,y,z],[x0+.017,y,z],.079,'2a2a2a',41,12)
    with m.group(bone=rig.get('steer')) as b:
        for s in [-1.,1.]:
            pipe(b,[FRONT+[0,.0,.042*s],fork, [.364,1.077,0], [.404,1.133,.045*s],
                     [.478,1.175,.241*s],[.421,1.14,.36*s]],.015)
        if e!=15:
            pipe(b,[[.451,.747,0],[.548,.793,0],[.735,.819,0]],.009)
    with m.group(bone=rig.get('lamp')) as b:
        if e==3:
            b.loft([[.709,.822,0,.071,.071],[.709,.87,0,.121,.12],[.709,1.,0,.13,.133],
                    [.709,1.064,0,.091,.091],[.709,1.081,0,.054,.054]],'c8c8c8',41,'y',16,3)
            for j in range(9):
                b.ring([.709,.84+j*.029,0],.095+.041*sin(pi*j/9.),.004,'383838',41,'y',26,6)
            b.ring([.711,1.1,0],.048,.004,BLACK,41,seg=17)
            stroke(b,[[.709,.83,0],[.77,.688,0]],[.008,.024],BLACK)
        elif e!=15:
            b.bars(LAMP-UP*.102,LAMP+UP*.111,.055,c,41,10)
            b.ring(LAMP,.12,.011,c,41,seg=14)
            for j in [-1,1]:
                b.bars(LAMP+UP*.109*j,LAMP+UP*.14*j,.091,c,41,9)
    with m.group(bone=rig.get('crank')) as b:
        b.ring(a+Z*.08,.11,.009,c,41,seg=30)
        for s in [-1.,1.]:pipe(b,[a+[0,0,.106*s],a+[s*.184,0,.156*s]],.012)
    for s in [-1,1]:
        with m.group(bone=rig.get(('pedal',s))) as b:b.box([0,0,0],[.135,.022,.093],c,41)
    if e!=15:
        with m.group(bone=rig.get('frame')) as b:
            for j in [-1,1]:pipe(b,[REAR+[0,.039*j,.082],BB+[0,.109*j,.083]],.005)

def build(m,rig,e):
    vehicle(m,rig,e)
    han=e==10;tang=e==11;free=e==15;song=e==3
    brushcol='dedede' if han else BLACK
    torso=PAPER if not free else '272727'
    with m.group(bone=rig.get('body')) as a:
        # A bent, tapered S neck. Leave open paper between the lifted beak
        # and the breast instead of shading a sphere under the eye.
        a.loft([[-1.,1.47,0,.004,.02],[-.702,1.398,0,.12,.164],[-.542,1.35,0,.21,.224],
               [-.335,1.325,0,.293,.244],[-.119,1.31,0,.268,.248],[.081,1.33,0,.177,.179],
               [.144,1.421,0,.08,.083],[.122,1.466,0,.022,.012]],torso,41,'x',26,5)
        a.loft([[-.021,1.24,0,.137,.14],[-.05,1.439,.0,.202,.18],[-.008,1.55,0,.161,.146],
            [.049,1.753,0,.091,.086],[.087,1.90,0,.104,.107],[.113,1.986,0,.124,.128],
            [.149,2.061,0,.078,.076]],PAPER if not free else 'eeeeee',41,'y',29,4)
        if free:
            brush(a,[[-.993,1.36,.06],[-.67,1.412,.22],[-.36,1.36,.267],[.112,1.396,.154]],
                  [.007,.131,.237,.009],'202020',17,3784)
            stroke(a,[[-.145,1.437,.14],[-.023,1.671,.138],[.032,1.885,.09]], [.024,.01,.003],GRAY)
        elif not han:
            for j in range(8):
                brush(a,[[.096-j*.016,1.904,.106],[-.023-j*.016,1.637,.133],[-.184-.024*j,1.53,.184]],
                      [.001,.003 if tang else .008,.001],'585858',0)
        if tang:
            stroke(a,[[-.1,1.621,.13],[.05,1.571,.143],[.178,1.62,.081]],[.011,.008,.004])
            stroke(a,[[-.1,1.64,.13],[.053,1.596,.148],[.186,1.641,.081]],[.006,.004,.002])
    with m.group(bone=rig.get('head')) as a:
        a.loft([[-.078,2.045,0,.009,.008],[-.048,2.043,0,.084,.092],[.01,2.042,0,.14,.142],[.11,2.042,0,.178,.173],
               [.242,2.044,0,.16,.181],[.348,2.033,0,.095,.103],[.38,2.02,0,.016,.012]],PAPER,41,'x',23,5)
        if song:woven_hat(a,[.077,2.216,0],.521,.226,'656565','1a1a1a')
        # One fluid mandible stroke over a washed pouch, hooked at the tip.
        xend=1.17 if free else 1.294 if tang else 1.241
        sag=.243 if free else .19
        # The pouch has a continuous roof at the maxilla, unlike a round bill.
        deep=.054 if free else 0.
        sections=[[.265,2.063,2.015,.086],[.32,2.068,1.932,.123],[.385,2.061,1.84,.142],
                  [.493,2.046,1.725-deep,.153],[.63,2.028,1.691-deep,.145],
                  [.782,2.014,1.711-deep*.74,.114],[.964,1.996,1.798,.094],
                  [1.094,1.979,1.901,.066],[xend,1.957,1.938,.009]]
        xx,hi,lo,width=catmull(sections,6).T
        theta=np.arange(36)[None,:]*TAU/36
        yy=lo[:,None]+(hi-lo)[:,None]*(.5+.5*np.cos(theta))
        zz=width[:,None]*np.sin(theta)
        mass=np.stack([xx[:,None]+yy*0,yy,zz],-1)
        colors=mix(rgb('c2c2c2' if song else '999999' if free else 'f0f0f0'),
                   rgb('fafafa'),(.5+.5*np.cos(theta))[...,None])
        a.grid(mass,np.broadcast_to(colors,mass.shape),41,True)
        for sign in [-1,1]:
            with a.group(scale([1.,1.,sign])) as b:
                stroke(b,[[.272,2.041,.139],[.46,2.05,.106],[.742,2.026,.084],
                    [1.044,1.986,.057],[xend,1.957,.021],[xend+.026,1.915,.012]],
                    [.003,.016 if not tang else .008,.013,.01,.014,.002],brushcol)
                stroke(b,[[.305,2.012,.147],[.5,1.989,.152],[.808,1.981,.101],[xend,1.946,.024]],
                        [.004,.006,.003,.001],brushcol)
                if song:
                    stroke(b,[[.041,2.219,.262],[.062,1.942,.164],[.088,1.888,.157],[.03,1.8,.118]],[.004,.004,.006,.002])
                    for j in range(7):
                        dx=.043*j+.011*sin(j*4.25)
                        brush(b,[[.372+dx,1.972,.155],[.435+dx,1.865+dx*.22,.17],[.531+dx,1.737+dx*.31,.148]],
                           [.0004,.0047-.00037*j,.0004],'858585',0)
                    for j in range(8):
                        brush(b,[[-.027,.018*j+1.95,.12],[.088,.006*j+2.035,.167],[.194,.003*j+2.074,.186]],
                            [.001,.004 if j%2 else .002,.0002],'8b8b8b',0)
                if tang:
                    for j in range(7):
                        stroke(b,[[.404+j*.073,1.985,.124],[.473+j*.073,1.843+.011*j,.114],
                            [.557+j*.073,1.701+.028*j,.091]],[.003,.002,.001],GRAY)
        for j in range(2 if free or song else 4):
            brush(a,[[.161,2.172,.067],[-.079,2.16+.026*j,.151],[-.313-.049*j,2.073+.121*j,.087]],
                  [.011,.034,.0],PAPER if tang else brushcol,2 if song else 0,j,BLACK if tang else None)
        if tang:
            a.ball([.095,2.216,.0],[.151,.11,.126],BLACK,41,seg=20)
            a.ring([.092,2.186,0],.15,.013,GRAY,41,'y',24,6)
            a.bars([-.154,2.139,.081],[.296,2.276,-.017],.006,BLACK,41,9)
            a.ball([-.148,2.14,.082],.021,BLACK,41,seg=9)
            for i in range(6):
                line=[[-.011,2.232,.139],[-.191-i*.022,2.263,.101],[-.43,2.351+i*.018,.103],[-.791-i*.063,2.21+.065*i,.18]]
                stroke(a,line,[.004,.007,.004,.0012],BLACK)
    # Eye sockets are driven by the same blink transforms. Bada's eye is almost
    # all paper, with the ink dot pressed against the upper edge.
    for side in [-1.,1.]:
        radius=.089 if free else .041 if tang else .035
        with m.group(bone=rig.get(('eye',side))) as a:
            a.ball([-.017,.002,.0],[1.15*radius,radius,.013],BLACK,41,seg=23)
            a.ball([-.017,.002,.011],[1.04*radius,.88*radius,.011],PAPER,41,seg=23)
            if free:
                stroke(a,[[-.132,.02,.014],[-.085,.084,.028],[-.034,.094,.027],[.081,.061,.02]],[.002,.011,.015,.001],BLACK)
            else:stroke(a,[[-.107,.039,.002],[-.024,.051,.015],[.034,.031,.017]],[.001,.007,.002],BLACK)
        with m.group(bone=rig.get(('iris',side))) as a:
            a.ball([-.011,.049 if free else .005,.023],[radius*.43,radius*.44,.016],BLACK,41,seg=19)
        with m.group(bone=rig.get(('wing',side))) as a:
            if free:
                brush(a,[[-.049,1.443,.31*side],[-.375,1.355,.381*side],[-.612,1.438,.348*side],[-1.143,1.602,.314*side]],
                    [.018,.173,.118,.001],'101010',21,193)
                for i in range(6):
                    x=-.116-.061*i
                    a.ball([x,1.47,.361*side],.011,'9d9d9d',41,seg=8)
            else:
                for j in range(12):
                    z=.301+j*.005
                    width=(.053 if tang else .067)*sin(.7+j*.144)
                    coords=[[-.028,1.436,z*side],[-.268,1.379+.013*j,(z+.036)*side],
                        [-.539-.032*j,1.281+j*.029,z*side],[-.67-.052*j,1.27+j*.038,z*.91*side]]
                    col=PAPER if tang else (['272727','4a4a4a','303030','595959'][j%4] if not han else BLACK)
                    brush(a,coords,[.012,.076,width,.0],col,2 if song else 0,j,'181818' if tang else None)
                    if han:
                        stroke(a,np.array(coords)+vec(0,.035,.022*side),[.001,.01,.007,.002],PAPER)
                    if tang:
                        stroke(a,np.array(coords)+vec(0,.001,.017*side),[.002,.003,.002,.001],GRAY)
        with m.group(bone=rig.get(('reach',side))) as a:
            points=[[-.09,1.46,.239*side],[.032,1.365,.251*side],[.251,1.224,.295*side],[.46,1.153,.317*side]]
            brush(a,points,[.04,.086,.047,.021],PAPER if not free else GRAY,2 if free else 0,12,
                BLACK if not han else None)
            if tang:
                for i in range(6):stroke(a,np.array(points)+[.0,.012*i-.04,.027*side],.0025,GRAY)
        for key in ['upper','lower']:
            with m.group(bone=rig.get((key,side))) as a:
                stroke(a,[[0,-.527,0],[.006,-.133,0],[0,.501,0]],
                    [.049 if key=='upper' else .019,.024 if not free else .014,.011],brushcol)
                if tang:
                    stroke(a,[[0,-.48,.018],[.005,-.103,.016],[0,.501,.009]],[.016,.009,.004],PAPER)
        with m.group(bone=rig.get(('toe',side))) as a:
            stroke(a,[[-.057,.055,.0],[.026,.025,.01],[.176,.018,.0]],[.024,.019,.003],brushcol)
            a.poly([[-.025,.04,0],[.129,.022,.066],[.179,.017,0],[.111,.024,-.063]],brushcol,41)
            for z in [-.054,.054]:stroke(a,[[.005,.02,0],[.102,.018,z]], [.011,.004],brushcol)
