"""Tailored geo: crowns, plates, calligraphic feathers and travelling garments."""
from geometry import *
from courier import flight_feather,HEAD
from bicycle import LAMP
from route import metres,pedal_phase

INK='17353c'
JADE='207e77'
GILT='efb43e'
BONE='fff4d4'
ROUGE='bb3422'
AZURE='1d4679'

def line(m,p,w,c,mat=MATTE):
    m.tube(p,w,c,mat,7,4)
def plaque(m,p,r,col,rim=None,light=0.):
    p=np.array(p)
    m.ball(p,[r,r,.009],col,GLOW if light else ENAMEL,seg=20,aux=light)
    if rim:m.ring(p+Z*.003,r,.007,rim,GOLD,seg=20,sides=6)
def star(m,p,r,c,legs=4,emit=.0):
    p=np.asarray(p)
    a=np.arange(legs*2)*pi/legs
    v=np.stack([np.cos(a),np.sin(a),a*0],1)*(np.where(np.arange(legs*2)%2,.34,1.)*r)[:,None]
    m.poly(p+v,c,GLOW if emit else GOLD,aux=emit)
def collar(m,y,rad,w,c,trim=GILT):
    a=vec(.03,y,0.)
    m.bars(a-UP*w*.5,a+UP*w*.5,rad,c,ENAMEL,32,rad*.92)
    for k in (-1.,1.):m.ring(a+UP*(k*w*.46),rad*(.965-k*.04),.008,trim,GOLD,'y',44,6)

def taper(m,coords,width,c,tone=FEATHER):
    p=catmull(coords,5)
    v=norm(np.cross(np.gradient(p,axis=0),Z))
    w=np.sin(np.linspace(.01,pi-.01,len(p)))**.7*width
    d=np.stack([p+v*w[:,None],p+Z*.005,p-v*w[:,None]],1)
    m.grid(d,c,tone)
def plume(m,a,b,width,col,bow=.0):
    flight_feather(m,a,b,width,.022,col,bow=bow,sharp=.66,seg=9)
def vane(m,a,b,w,c,trim=None):
    p=vec(*a);q=vec(*b);v=norm(q-p);n=np.cross(Z,v)
    u=np.linspace(0.,1.,13)[:,None];mid=p+(q-p)*u
    radius=w*(np.sin(pi*(.995*u+.003)))**.56
    hull=np.stack([mid+n*radius,mid+Z*.012,mid-n*radius],1)
    m.grid(hull,c,ENAMEL)
    if trim:
        m.tube(mid+n*radius,.0052,trim,GOLD,6)
        m.tube(mid-n*radius,.0052,trim,GOLD,6)
        m.tube(mid+Z*.018,np.linspace(.0042,.001,len(mid)),trim,GOLD,5)

def crown_disk(m,sun,c=GILT):
    m.bars([.087,2.305,-.022],[.087,2.305,.022],.139,sun,ENAMEL,32)
    for sign in [-1,1]:
        z=.024*sign
        m.ring([.087,2.305,z],.14,.012,c,GOLD,seg=34)
        m.ring([.087,2.305,z],.095,.0046,c,GOLD,seg=34)
        for j in range(14):
            a=j*TAU/14
            m.ball([.087+.117*cos(a),2.305+.117*sin(a),z],.006,c,METAL,seg=6)

def egypt(m,rig):
    with m.group(bone=rig.get('head')) as a:
        crown_disk(a,'ce4421')
        # Ribbed lapis nemes. The stripes are separate folded ribbons.
        for side in [-1.,1.]:
            corners=np.array([[.297,2.165,.165],[.163,2.236,.19],[-.063,2.24,.13],
                        [-.179,2.089,.083],[-.229,1.911,.092],[-.236,1.708,.121],[-.256,1.578,.197]])
            edge=np.array([[.282,2.144,.179],[.197,2.114,.21],[.16,2.08,.209],[.136,2.025,.211],
                        [.084,1.943,.184],[.069,1.788,.163],[.106,1.639,.195]])
            p=catmull(corners,5);q=catmull(edge,5)
            spans=np.linspace(0.,1.,8)[None,:,None]
            shell=p[:,None,:]*(1.-spans)+q[:,None,:]*spans
            shell[:,:,2]+=.024*np.sin(spans[0,:,0]*pi)
            shell[:,:,2]*=side
            for j in range(30):
                a.grid(shell[j:j+2],GILT if j%2 else '18436a',GOLD if j%2 else ENAMEL)
            for edge in (shell[:,0],shell[:,-1]):a.tube(edge,.012,GILT,GOLD,6)
            line(a,[[.302,2.11,.222*side],[.249,2.137,.239*side],[.176,2.109,.242*side],[.072,2.087,.24*side]],.010,'12242a')
            line(a,[[.269,2.015,.211*side],[.219,1.994,.221*side],[.206,1.93,.218*side],[.165,1.959,.222*side]],[.005,.012,.007,.001],'162d36')
            line(a,[[.29,2.159,.16*side],[.191,2.193,.182*side],[.016,2.185,.178*side],[-.141,2.09,.12*side]],.022,GILT,GOLD)
        line(a,[[.297,2.17,.013],[.357,2.281,.015],[.348,2.342,.0],[.37,2.353,.0]],[.031,.042,.02,.006],GILT,GOLD)
        plaque(a,[.26,2.062,.219],.051,BONE,INK)
        plaque(a,[.272,2.067,.231],.033,INK)
        plaque(a,[.283,2.077,.244],.009,BONE)
    with m.group(bone=rig.get('body')) as b:
        for j,c in enumerate([GILT,JADE,GILT,'132f50',ROUGE,GILT]):
            b.ring([.032,1.66-j*.044,0],.167+.021*j,.032,c,GOLD if c==GILT else ENAMEL,'y',46,9)
        for j in range(33):
            a=j*TAU/33
            b.ball([.032+.239*cos(a),1.504,.239*sin(a)],[.018,.039,.016],GILT,METAL,seg=7)
        plaque(b,[.121,1.461,.284],.086,JADE,GILT)
        star(b,[.121,1.461,.297],.073,GILT)
        for s in [-1.,1.]:
            for j in range(9):
                with b.group(scale([1,1,s])) as side:
                    x=-1.07+.037*j
                    y=1.31+.049*j
                    vane(side,[-.147,1.45,.317+j*.003],[x,y,.291+j*.005],.05,
                         [JADE,AZURE,ROUGE,INK][j%4],GILT)
            for j in range(6):
                with b.group(scale([1,1,s])) as side:
                    vane(side,[-.082,1.39+j*.022,.35],[-.49-.02*j,1.259+j*.067,.358],
                         .043,[GILT,JADE,'233c51'][j%3],GILT)
    with m.group(bone=rig.get('lamp')) as a:
        for j in range(12):
            u=TAU*j/12
            a.bars(LAMP+vec(.11*cos(u),-.095,.11*sin(u)),LAMP+vec(.158*cos(u),-.024,.158*sin(u)),.019,GILT,GOLD,6,.003)
    with m.group(bone=rig.get('frame')) as a:
        a.box([-.773,.837,0],[.33,.119,.31],'183f65',ENAMEL)
        for i in [-1,1]:a.box([-.773,.837+i*.057,0],[.353,.013,.328],GILT,GOLD)

def woven_hat(m,p,r,h,c,binding):
    with m.group(shift(p)@rz(.10)) as a:
        a.loft([[0,0,0,r,r],[0,.08*h,0,r*.99,r*.99],[0,.72*h,0,.42*r,.42*r],
            [0,h,0,.05*r,.05*r]],c,MATTE,'y',45,1)
        for j in range(29):
            t=j*TAU/29
            a.bars([.0,h*.966,0],[r*cos(t),.01,r*sin(t)],.003,binding,MATTE,5)
        for j in range(1,5):
            a.ring([0,h*.135*j,0],r*(1.017-.12*j),.0032,binding,TIMBER,'y',55,6)
        a.ring([0,0,0],r,.012,binding,TIMBER,'y',56,6)
        a.ball([0,h,0],[.043,.021,.041],binding,MATTE,seg=10)

def traveler(m,rig):
    with m.group(bone=rig.get('head')) as a:
        woven_hat(a,[.093,2.226,0],.481,.233,'c1ac75','574b35')
        for s in (-1.,1.):
            line(a,[[.037,2.22,s*.274],[.104,1.905,s*.175],[.16,1.812,s*.111]],[.006,.005,.002],'493e32')
            for j in range(3):
                taper(a,[[.046,2.181,.034*s],[-.342,2.07-j*.048,.063*s],[-.617-j*.051,2.16-j*.062,.025*s]],.043,'263334')
    with m.group(bone=rig.get(('wing',1))) as a:
        for j in range(9):
            taper(a,[[-.041,1.46,.322],[-.32,1.325+.036*j,.348],[-.69-.054*j,1.208+.054*j,.266]],.052,['233538','17202a','405355'][j%3])
        for j in range(8):
            taper(a,[[-.062,1.44,.347],[-.282,1.358+.026*j,.356],[-.57-.035*j,1.279+.043*j,.36]],.019,['d6d5c5','747f72'][j%2])
    with m.group(bone=rig.get('lamp')) as a:
        a.ball(LAMP,[.14,.173,.14],'bb3122',CLOTH,seg=21)
        for j in range(-4,5):
            a.ring(LAMP+[0,j*.033,0],.142*np.sqrt(1.-(j*.033/.174)**2),.006,'76241d',TIMBER,'y',24,6)
        a.bars(LAMP+[0,-.171,0],LAMP+[0,-.279,0],.013,'b63424',CLOTH,8,.033)

def print_runner(m,rig):
    with m.group(bone=rig.get('head')) as a:
        for j in [0,1]:
            q=np.linspace(0,TAU,68)
            pts=np.stack([.171+.181*np.cos(q),2.186+.045*np.cos(q)+.013*np.sin(q*11+j*pi),.181*np.sin(q)],-1)
            a.tube(pts,.019,BONE if j else '285377',CLOTH,8)
        for j in range(2):
            taper(a,[[.014,2.147,.143],[-.193,2.193,.219],[-.431,2.262+j*.142,.159],[-.641+.069*j,2.17+.35*j,.15]],.061,BONE)
            taper(a,[[-.021,2.165,.163],[-.202,2.22,.241],[-.431,2.262+j*.142,.176],[-.612+.069*j,2.17+.35*j,.171]],.021,'295579')
        for i in range(5):plume(a, [.155,2.21,.001],[-.181+.069*i,2.272+.027*i,.012],.036,'282331')
    with m.group(bone=rig.get('body')) as a:
        collar(a,1.476,.267,.131,'1b4064',BONE)
        a.loft([[-.707,1.33,0,.032,.03],[-.48,1.314,0,.241,.269],[-.26,1.321,0,.318,.294],
                [-.132,1.336,0,.273,.251],[.087,1.424,0,.197,.231]],'1e4670',CLOTH,'x',27,4)
    with m.group(bone=rig.get(('wing',1))) as a:
        for j in range(8):
            vane(a,[-.019,1.47,.313],[-.634-j*.05,1.208+j*.045,.28+j*.012],.055,'274d78',BONE)
        plaque(a,[-.24,1.412,.389],.128,'1d375c',BONE)
        for j in range(5):
            a.ball([-.24+.052*cos(j*TAU/5),1.412+.052*sin(j*TAU/5),.404],[.057,.032,.008],BONE,CLOTH,rz(j*TAU/5),seg=11)
        plaque(a,[-.24,1.412,.418],.019,'bf3521')
    with m.group(bone=rig.get('frame')) as a:
        a.bars([-.793,.53,.24],[-.793,.84,.24],.131,'223756',CLOTH,14)
        for j in [0,1]:a.ring([-.793,.57+.23*j,.24],.13,.011,'f7e4b4',ROPE,'y',28,5)

def costume(m,rig,e):
    if e==2:egypt(m,rig)
    if e==3:traveler(m,rig)
    if e==4:print_runner(m,rig)
    if 5<=e<=8:
        from nautical import gear
        gear(m,rig,e)
    if e==0 or e>=10:
        from maskwork import attire
        attire(m,rig,e)

def action(rig,e,root,t):
    if e==7:
        for j in range(3):
            center=vec(-.281-.21*j,1.385+.026*j,.363+.006*j)
            body=rig.transforms[rig.get('body')]
            rig.set(('wheelwork',j),body@pivot(center,rz(pedal_phase(t)*[.42,-.73,.55][j])))
