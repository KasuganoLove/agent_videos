"""Road building, painterly cliffs, layered foliage, rigging and coastal props."""
import random
from geometry import *
from route import *

def random_color(r,colors,gain=.07):
    return rgb(r.choice(colors))*r.uniform(1.-gain,1.+gain)

def facet(m,a,b,c,d,tint,kind=MATTE,aux=0):
    p=np.array([a,b,c,d])
    n=norm(np.cross(p[1]-p[0],p[2]-p[0]))
    m.add(p,[[0,1,2],[2,3,0]],tint,kind,n=np.tile(n,(4,1)),aux=aux)

def polygon_fan(m,verts,col,kind=ROCK,aux=0):
    m.add(verts,[[0,i,i+1] for i in range(1,len(verts)-1)],col,kind,flat=True,aux=aux)

def rough_sphere(m,p,d,tint,r,seg=8,rough=.17,kind=ROCK,rot=I,aux=0.):
    v,i=sphere(seg,max(4,int(.65*seg)))
    rng=np.random.default_rng(r.randrange(2**31))
    c=v.copy()
    c*=1.+rng.uniform(-rough,rough,(len(c),1)).astype(F)
    c[:seg]=v[:seg];c[-seg:]=v[-seg:]
    t=rgb(tint)*rng.uniform(.91,1.04,(len(c),1))
    m.add(c*d@rot[:3,:3].T+p,i,t,kind,flat=True,aux=aux)

def leaf_cloud(m,p,d,r,tones,n,size,blossoms=False):
    """Asymmetric, folded leaf clusters with a light-facing edge."""
    gen=np.random.default_rng(r.randrange(1,1000000))
    unit=norm(gen.normal(size=(n,3)))
    centers=p+(unit*d)*gen.uniform(.68,1.01,(n,1))
    normals=norm(unit*.57+gen.normal(size=(n,3))*.45+UP*.92)
    a=norm(np.cross(normals,norm(gen.normal(size=(n,3)))))
    b=norm(np.cross(a,normals))
    w=gen.uniform(.33,1.34,(n,1))*size
    a*=w;b*=w*(.8 if blossoms else .46)
    v=np.stack([centers-a,centers+b,centers+a,centers-b,centers+normals*w*.42],1)
    idx=np.arange(n)[:,None]*5+np.array([0,1,4,1,2,4,2,3,4,3,0,4])
    shades=np.array([rgb(x) for x in tones])[gen.integers(0,len(tones),n)]*(.93+.17*unit[:,1:2])
    shades=np.repeat(shades[:,None,:],5,axis=1);shades[:,1]*=1.13;shades[:,0]*=.89
    m.add(v,idx,shades.reshape(-1,3),LEAF,n=np.repeat(normals,5,axis=0),
          aux=np.repeat(np.clip(gen.uniform(.06,.12,n),0,1),5))

def bluff(m,x,y,z,width,height,depth,tint,r,seg=14,tiers=9,lean=.09,striped=True,cap=None):
    a=np.arange(seg)[None,:]*TAU/seg+r.uniform(0,3)
    rng=np.random.default_rng(r.randrange(2**30))
    u=np.linspace(0,1,tiers)[:,None]
    v=np.clip(u+rng.uniform(-.047,.047,(tiers,1)),0.,1.)
    v[-1]=1;v[0]=0
    band=rng.uniform(.82,1.03,(1,seg))
    summit=rng.uniform(.43,.81)
    taper=1.-v*(1.-summit)
    taper[-1]*=.74
    radius=taper*band*rng.uniform(.93,1.075,(tiers,seg))
    lateral=(u-.2)*width*lean
    yshift=rng.uniform(-.09,.055,(1,seg))
    p=np.stack([x+width*np.cos(a)*radius+lateral,
                y+height*(v+v**3*yshift+.021*np.cos(a*2.)*v),
                z+depth*np.sin(a)*radius],axis=-1)
    colors=rgb(tint)*rng.uniform(.87,1.13,(1,seg,1))
    colors=colors*rng.uniform(.91,1.05,(tiers,1,1))
    if striped:
        colors[::3]*=.93
        colors[1::4]*=np.array([1.095,1.04,.962])
    m.grid(p,colors,ROCK,wrap=True,flat=True)
    if cap is not None:
        pts=p[-1].copy()
        above=pts.copy();above[:,1]+=height*.014
        above[:,0]=x+(above[:,0]-x)*1.04;above[:,2]=z+(above[:,2]-z)*1.04
        m.grid(np.stack([pts,above]),cap,ROCK,wrap=True,flat=True)
        polygon_fan(m,above,cap,ROCK)
    else:polygon_fan(m,p[-1],tint)

def pine(m,seed=456,tint=None,bark='493f35',flat=True):
    r=random.Random(seed)
    leaves=tint or ['18524c','235e57','174844','377461','527e5a']
    bend=r.uniform(-.15,.15)
    spine=np.array([[0,0,0],[.036,.19,.019],[-.031,.395,.044],[bend,.56,.030],[bend-.093,.76,-.055],[bend-.057,.973,0]])
    m.tube(spine,[.071,.051,.039,.038,.023,.008],bark,TIMBER,7,2,True)
    for k in range(14):
        t=(k+1)/15
        base=spine[int(2+2.9*t)]
        az=k*2.407
        d=(.12+(1.-t)*.41)*r.uniform(.77,1.16)
        v=vec(cos(az),0,sin(az))
        end=base+v*d+vec(0,.09+.11*t,0)
        mid=(base+end)*.5+vec(0,-.075,0)
        m.tube([base,mid,end],[.025*(1-t*.39),.018,.008],bark,TIMBER,6,2,True)
        for j in range(4):
            pos=end+[r.uniform(-.15,.15),r.uniform(-.035,.064),r.uniform(-.14,.14)]
            size=r.uniform(.085,.159)
            rough_sphere(m,pos,[size*1.3,size*.39,size],random_color(r,leaves),r,7,.29,LEAF,rz(r.uniform(-.23,.23)))
            if j%2==0:leaf_cloud(m,pos,[size*1.44,size*.55,size*1.21],r,leaves,9,size*.28)
    rough_sphere(m,spine[-1],[.29,.082,.22],leaves[3],r,9,.31,LEAF)

def bamboo(m,r,dark,light):
    leaves=[]
    for i in range(9):
        angle=r.uniform(-.19,.21)
        bot=vec(r.uniform(-.39,.39),0,r.uniform(-.26,.26))
        height=r.uniform(.9,1.46)
        axis=vec(angle,height,r.uniform(-.14,.14))
        m.bars(bot,bot+axis,.013,dark,TIMBER,6,r2=.005)
        for j in range(5,10):
            base=bot+axis*(j*.093)
            angle=r.random()*TAU
            arm=vec(cos(angle),r.uniform(.25,1.1),sin(angle))*.13
            m.bars(base,base+arm,.004,dark,TIMBER,5,r2=.001)
            for k in [-1,1,2]:
                v=arm*k*.38+vec(0,r.uniform(-.06,.06),.037*k)
                leaf=base+arm
                n=norm(np.cross(v,Z))*.009
                facet(m,leaf,leaf+.42*v+n,leaf+v,leaf+.45*v-n,light,LEAF,.12)

def blossom(m,seed=972):
    r=random.Random(seed)
    trunk='553c3b'
    m.tube([[0,0,0],[.045,.22,0],[-.08,.46,.04],[-.07,.64,0],[.031,.86,.07]],[.068,.054,.043,.027,.009],trunk,TIMBER,8,3)
    for i in range(11):
        angle=i*2.4
        d=r.uniform(.25,.48)
        apex=vec(d*cos(angle),r.uniform(.64,.99),d*sin(angle))
        root=vec(-.06,.414+.014*i,.014)
        mid=(apex+root)*.5+[0,-.08,.018]
        m.tube([root,mid,apex],[.031,.015,.006],trunk,TIMBER,7)
        for j in range(13):
            center=apex+[r.uniform(-.19,.19),r.uniform(-.12,.15),r.uniform(-.16,.16)]
            tone=random_color(r,['ffb79d','fae5c6','ffd8be','ffa099','bc606b','efd5ba'])
            size=r.uniform(.048,.112)
            if j%2==0:
                m.tube([mid,mix(mid,center,.61)+[.02,-.01,.03],center],[.009,.006,.0015],trunk,TIMBER,5)
            rough_sphere(m,center,[size*1.01,size*.54,size*.87],tone*.86,r,8,.24,LEAF)
            leaf_cloud(m,center,[size*1.35,size*.91,size*1.09],r,
                       ['fff2da','ffd7ce','e97975','f49e92','f6c3bc','ffdad0','ffc5b9'],82,size*.19,True)

def cypress(m,seed=452):
    r=random.Random(seed)
    m.bars([0,0,0],[0,.98,0],.038,'554231',TIMBER,7,r2=.009)
    for j in range(12):
        f=(j+1)/12.
        rough_sphere(m,[.026*sin(j*.83),.11+.77*f,.014*cos(j*.61)],
                     [.151*(1-.6*f),.19*(1.1-.23*f),.143*(1-.55*f)],
                     random_color(r,['325150','273f3c','2b5150','1f3f45']),r,8,.28,LEAF)

def flora(m,route,a,b,count,colors,seed=1,width=.4,h=.66,offset=0.):
    r=np.random.default_rng(seed)
    s=r.uniform(a,b,count);side=r.choice([-1.,1.],count)
    z=side*(route.half+offset+r.uniform(-width,width,count))
    points=route.side(s,z)-UP*.071
    ht=r.uniform(.17,1.,count)*h;angle=r.uniform(-pi,pi,count)
    d=np.array([np.cos(angle),angle*0,np.sin(angle)]).T
    normal=np.stack([-np.sin(angle),angle*0,np.cos(angle)],axis=1)
    hw=ht[:,None]*r.uniform(.023,.077,(count,1))
    root=points;tip=root+ht[:,None]*(UP+d*r.uniform(.04,.57,(count,1))-X*.23)
    neck=mix(root,tip,.56)+d*.023
    v=np.stack([root-hw*normal,root+hw*normal,neck+hw*.62*normal,tip,neck-hw*.62*normal],axis=1)
    ids=np.array([0,1,2,0,2,4,4,2,3])+np.arange(count)[:,None]*5
    c=np.array([rgb(q) for q in colors])[r.integers(0,len(colors),count)]
    c=np.repeat(c[:,None,:],5,1);c[:,:2]*=.58;c[:,3]*=1.24
    m.add(v,ids,c.reshape(-1,3),GRASS,flat=True,aux=np.tile([0,0,.26,.95,.26],count))

def ribbon(m,route,a,b,z0,z1,y0,y1,col,mat=ROAD,step=.52,aux=0.,flat=False):
    u=np.linspace(a,b,max(3,int((b-a)/step)+1))
    p=np.stack([route.side(u,z0,y0),route.side(u,z1,y1)],1)
    m.grid(p,col,mat,flat=flat,aux=aux)

def roadbed(m,route,a=None,b=None,top='b0916f',base='765747',thickness=.42,half=None,strip=True):
    a=-38 if a is None else a
    b=route.length+65 if b is None else b
    w=route.half if half is None else half
    ribbon(m,route,a,b,-w,w,0,0,top,ROAD,step=.31)
    for side in [-1,1]:
        ribbon(m,route,a,b,side*w,side*w,-thickness,.0,base,ROCK,step=.62)
        if strip:
            ribbon(m,route,a,b,side*(w-.085),side*w,.01,.012,'cbb591',TIMBER)
            ribbon(m,route,a,b,side*(w+.002),side*(w+.002),.012,-.088,'9e775b',TIMBER)
    for s in [a,b]:
        facet(m,route.side(s,-w),route.side(s,w),route.side(s,w,-thickness),route.side(s,-w,-thickness),base,TIMBER)

def planks(m,route,a,b,colors,r,length=.29,w=None,rope=False):
    w=route.half if w is None else w
    steps=max(1,round((b-a)/length))
    for i,s in enumerate(np.linspace(a,b,steps,endpoint=False)):
        t=s+(b-a)/steps
        w1=w+r.uniform(-.032,.032);w2=w+r.uniform(-.032,.032)
        p=route.side(s,-w1);q=route.side(s,w2)
        x=route.side(t-.009,w2);y=route.side(t-.009,-w1)
        tone=random_color(r,colors)
        facet(m,p,q,x,y,tone,TIMBER)
        for u,v in [(p,y),(q,x),(p,q)]:
            facet(m,u,v,v-[0,.125,0],u-[0,.125,0],tone*.67,TIMBER)
    steps=np.arange(a,b,2.1)
    for side in [-1,1]:
        z=side*(w-.13)
        ribbon(m,route,a,b,z,z,-.42,-.095,'674537',TIMBER)
        if rope:
            hold=route.side(steps,z)
            m.bars(hold-[0,.54,0],hold+[0,.79,0],.049,'75503c',TIMBER,8)
            m.bars(hold+[0,.63,0],hold+[0,.717,0],.054,'c4ad79',ROPE,10)
            for t1,t2 in zip(hold[:-1],hold[1:]):
                m.tube([t1+UP*.69,(t1+t2)*.5+UP*.57,t2+UP*.69],.017,'8e7553',ROPE,6,4)

def raised_arc(m,route,start,stop,tone,step=8.,base=-13.,width=None):
    hd=route.half if width is None else width
    for side in [-1,1]:
        w=side*(hd-.25)
        for s in np.arange(start,stop,step):
            x=np.linspace(s,s+step,19)
            y=-.39-step*.68*(1.-np.maximum(0.,np.sin((x-s)*pi/step))**.48)
            outer=route.side(x,w,y);bottom=outer-UP*.53
            m.grid(np.stack([outer,bottom],1),tone,ROCK,flat=True)
            m.grid(np.stack([route.side(x,w,-.28),outer],1),rgb(tone)*.92,ROCK,flat=True)
            m.grid(np.stack([bottom,route.side(x,w-side*.44,y-.53)],1),rgb(tone)*.74,ROCK,flat=True)
            p=route.side(s,w,-step*.63);h=p[1]-base
            if h>0:
                m.box(p-UP*h*.5,[.81,h+.69,.81],tone,ROCK)
                m.box(p+[0,.59,0],[1.15,.42,1.1],rgb(tone)*1.04,ROCK)

def masonry(m,route,a,b,r,colors,half=None,span=1.55):
    w=half or route.half
    for s in np.arange(a,b,span):
        z=-w
        while z<w-.015:
            w2=min(w,z+r.uniform(.5,1.52))
            q=[route.side(x,z1,r.uniform(.0006,.004)) for x,z1 in [(s,z),(s,w2-.012),(s+span-.018,w2-.012),(s+span-.018,z)]]
            facet(m,*q,random_color(r,colors,.04),ROAD)
            z=w2

def rock_scatter(m,route,s0,s1,num,r,cols,offset=0,width=1.2,amplitude=.18):
    for i in range(num):
        t=r.uniform(s0,s1);z=r.choice([-1,1])*(route.half+offset+r.uniform(-width,width))
        sz=r.uniform(.05,1.)**2*amplitude+.006
        p=route.side(t,z,-sz*.18)
        rough_sphere(m,p,[sz*1.6,sz*.74,sz],random_color(r,cols),r,6,.27,ROCK)

def flag(m,h,width,offset,col,trim='ffaa52',swallow=False):
    u=np.linspace(0,1,24)
    levels=np.array([0,.045,.078,.852,.914,.947,1])
    x=-u*width
    p=np.zeros((len(u),len(levels),3),dtype=F)
    p[...,0]=x[:,None]
    p[...,1]=h-offset*levels[None,:]-.12*offset*u[:,None]*np.sin(4*u[:,None])
    p[...,2]=.13*width*u[:,None]*np.sin(u[:,None]*6+levels[None,:]*1.57)
    if swallow:p[-1,:,0]+=width*.26*np.sin(levels*pi)
    colors=np.broadcast_to(rgb(col),p.shape).copy()
    colors[:,1,:]=rgb(trim);colors[:,5,:]=rgb(trim)
    m.grid(p,colors,CANOPY,aux=np.broadcast_to(u[:,None],p.shape[:2]))

def platform(m,route,s,across=0.):
    return m.group(route.place(s,z=across))

def replicate(m,proto,coords):
    if not coords:return
    m.add_batch(*proto.pack(),coords)
