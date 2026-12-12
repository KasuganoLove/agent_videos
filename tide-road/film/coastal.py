"""Wind-eroded headlands with a skirt of boulders and wind-bent maritime pines."""
import random
from terrain import *

def maritime_pine(m,seed):
    r=random.Random(seed)
    green=['325c44','53633a','1a4b40','548644','999644']
    m.tube([[0,-.08,0],[0,.13,.01],[-.14,.48,.08],[-.25,.67,.07],[-.43,.94,.16]],
           [.056,.043,.031,.024,.009],'613a2d',TIMBER,6,3)
    for j in range(7):
        h=.45+j*.067
        axis=vec(cos(j*2.4),.14,sin(j*2.4))
        start=vec(-.38*h,h,.11)
        end=start+axis*r.uniform(.16,.54)-X*.11+UP*.106
        m.tube([start,mix(start,end,.41)-UP*.03,end],[.023,.012,.009],'5b3827',TIMBER,6)
        for i in range(4):
            p=end+vec(r.uniform(-.19,.11),r.uniform(-.032,.062),r.uniform(-.15,.13))
            w=r.uniform(.096,.245)
            rough_sphere(m,p,[w*1.43,.053+w*.19,w],r.choice(green),r,7,.32,LEAF)

def worn_rock(m,position,scaleR,seed,tint,pines,limit):
    # Slices are narrowest at high water. Undercuts, benches and fissures break
    # the contour before small debris and the pine canopy are laid on top.
    r=np.random.default_rng(seed)
    count=39
    phi=np.arange(count)*TAU/count
    f=np.array([-.21,-.02,.034,.09,.17,.23,.35,.42,.44,.54,.59,.67,.8,.81,.90,.99,1.])
    shelves=np.array([1.36,1.22,1.04,.93,.99,.956,.94,.91,.85,.82,.76,.78,.69,.63,.524,.441,.362])
    a=phi[None,:]+r.uniform(0,TAU)
    w,h,d=scaleR
    veins=r.uniform(.76,1.,(1,count))
    broad=1+.093*np.cos(a*3.-.52)+.11*np.sin(a*5.)
    mass=shelves[:,None]*veins*broad*r.uniform(.974,1.028,(len(f),count))
    lean=r.uniform(-.19,.23)
    crown=r.uniform(-.014,.032,(1,count))+.021*np.sin(a)
    y=f[:,None]+.018*np.sin(.017*position[0]+a+f[:,None]*.14)+crown*f[:,None]
    x=w*(np.cos(a)*mass+f[:,None]*lean)
    z=d*(np.sin(a)*mass+f[:,None]*.086)
    p=np.stack([x,h*y,z],-1)+position
    colors=rgb(tint)*r.uniform(.76,1.06,(1,count,1))*r.uniform(.88,1.12,(len(f),1,1))
    colors[:4]*=.62
    colors[3:8]*=np.array([.87,.91,1.09])
    colors[-1]=rgb('61723f')
    m.grid(p,colors,ROCK,wrap=True,flat=True)
    polygon_fan(m,p[-1],'637345')
    for i in range(limit):
        top=p[r.choice([-1,-2]),r.integers(0,count)]
        pines.append(shift(top-UP*.14)@ry(r.uniform(-1.52,1.26))@scale(r.uniform(.36,1.)*min(h*.22,3.24)))

def karst_arch(m,x,y,z,radius,height,seed):
    rnd=random.Random(seed)
    unit=np.linspace(0,1,57)
    centers=np.stack([x-radius*np.cos(unit*pi),y+height*np.sin(unit*pi)**1.36,
                      z+.78*np.sin(unit*pi*2.)],-1)
    normals,binormals=ribbon_frame(centers)
    a=np.arange(17)*TAU/17.
    n=normals[:,None,:]*np.cos(a)[None,:,None]+binormals[:,None,:]*np.sin(a)[None,:,None]
    amp=(.12+.38*abs(unit-.5)**1.4+.023*np.sin(unit*TAU*5.6))*radius
    r=np.random.default_rng(seed)
    pos=centers[:,None,:]+n*amp[:,None,None]*r.uniform(.84,1.17,(len(unit),len(a),1))
    c=r.uniform(.79,1.13,(len(unit),len(a),1))*rgb('925841')
    c[n[:,:,1]>.61]=rgb('758350')
    m.grid(pos,c,ROCK,wrap=True,flat=True)
    for j in range(27):
        i=rnd.randrange(5,52)
        p=centers[i]+vec(rnd.uniform(-.41,.41),amp[i]*.71,0)
        size=rnd.uniform(.17,.754)
        rough_sphere(m,p,[size*1.43,size,size],rnd.choice(['735640','705032','788044','454d38']),rnd,7,.26,LEAF)

def isles(m,sea,layout,locations,seed):
    rnd=random.Random(seed)
    pines=[]
    for i,(x,z,w,h,d) in enumerate(layout):
        tone=rnd.choice(['805044','925c4b','744340','7e5242'])
        worn_rock(m,vec(x,sea,z),(w,h,d),seed+i,tone,pines,rnd.randint(2,6))
        for j in range(10):
            a=(j*.1+rnd.uniform(-.062,.062))*TAU
            b=rnd.uniform(1.,1.52)
            p=vec(x+cos(a)*b*w,sea-.41,z+sin(a)*b*d)
            size=rnd.uniform(.059,.37)*w
            rough_sphere(m,p,[size,rnd.uniform(1.,2.34)*size,size*.91],
                         rnd.choice(['746250','574544','59403e','775c42']),rnd,9,.29,ROCK,rz(rnd.uniform(-.41,.43)))
    tree=Mesh();maritime_pine(tree,seed+2)
    replicate(m,tree,pines)
    for x,z,span,h in locations:karst_arch(m,x,sea-.47,z,span,h,seed+int(x))
