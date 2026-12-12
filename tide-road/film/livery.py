"""Shape language for the courier. Local material IDs travel with each bone."""
from geometry import *
from bicycle import R,FRONT,REAR,LAMP,BB
from courier import flight_feather

# The principal inks on rim, raised fillet and engraved detail.
MATERIALS={
 0:('60291e','e6ae6e','8c4126'),2:('13374c','efb347','55a095'),
 3:('283d3b','ddc29a','425452'),4:('152c4b','c64a30','ecdb9d'),
 6:('244b84','ffbb39','7ee6df'),7:('122036','d4833d','62f7eb'),
 10:('d9d3b6','f4eacb','cdcdbe'),11:('1d2523','ebe4cf','443933'),
 13:('153736','ca5138','71bbb1'),14:('24544c','e2b444','db6551'),15:('252522','b6b5a5','1c2524'),
 16:('29120d','f2a73c','972711'),18:('100f1a','17131e','100e12'),19:('85ffc4','a6ffd5','46f5b2'),
 20:('25224f','ffac42','e2fff9'),22:('5b267b','ff88d4','64fcf5'),24:('264c6e','f9ab4b','6fe2e0')}
def wheel(m,x,e):
    a,b,c=MATERIALS[e]
    p=vec(x,R,0)
    w=GLOW if e in (6,7,19,22,24) else GOLD
    thick=.021 if e in [10,11,15,18,19] else .032
    m.ring(p,R-thick,thick,a,DARK,seg=92,sides=11)
    m.ring(p,R-1.89*thick,.0081,b,w,seg=86,sides=7,aux=.46)
    m.bars(p-Z*.073,p+Z*.073,.044,b,GOLD,16)
    for side in (-1.,1.):
        m.ring(p+Z*side*thick,R-thick,.0045,b,w,seg=77,sides=6,aux=.33)
        m.bars(p+Z*side*.058,p+Z*side*.084,.024,a,METAL,12)
    num={0:7,2:8,3:15,4:16,6:9,7:12,10:12,11:10,13:6,14:16,15:7,16:10,18:10,19:10,20:8,22:5,24:10}.get(e,12)
    for j in range(num):
        ang=j*TAU/num
        v=vec(cos(ang),sin(ang),0);n=np.cross(v,Z)
        if e in (6,14,16,22):
            t=np.linspace(0,1,22);q=ang+t*(1.31 if e==6 else .34)
            p0=p+np.stack([np.cos(q),np.sin(q),t*0.],-1)*(.025+t*.283)[:,None]
            m.tube(p0,.0048 if e!=16 else .008,c if e!=16 else a,w if e in (6,22) else METAL,6,aux=.67)
            if e in (14,16):
                p1=p0+np.sin(t[:,None]*pi)*n*.038
                m.tube(p1,.0052,b,GOLD,6)
                m.ball(p0[10]+n*.017,.009,c,GOLD,seg=9)
            if e==6:
                m.ball(p0[18],.012,'ffe280',GLOW,seg=10,aux=1.06)
                m.tube(p0[8:]+n*.018,.0028,b,GLOW,6,aux=.41)
        elif e in (2,4,7,13):
            v2=p+v*.272
            m.bars(p+v*.027,p+v*.317,.011 if e!=4 else .005,b if e==7 else a,GOLD,8,.006)
            for s in [-1.,1.]:
                z=Z*.013*s
                m.poly([p+v*.041+z,v2+n*.022+z,p+v*.314+z,v2-n*.022+z],b if e!=4 else (b if j%4==0 else c),GOLD)
            m.ball(p+.26*v,.012,c,w,seg=8,aux=.79)
        else:
            thick2=.009 if e in (0,10,20) else .005
            m.bars(p+.015*v,p+.316*v,thick2,c if e not in (0,11,15) else a,METAL,7,.0047)
    if e in (2,4,7,13,16):
        m.ring(p,.244,.004,a,METAL,seg=57,sides=5)
        m.ring(p,.203,.0045,b,GOLD,seg=60,sides=5)
        m.ring(p,.071,.009,b,GOLD,seg=30,sides=6)
        if e==7:
            for t in np.arange(60)*TAU/60:
                u=vec(cos(t),sin(t),0)
                m.box(p+u*.231,[.019,.006,.011],'ffd36d',GLOW,rz(t),.96)

def decorate(m,rig,e):
    from vestments import costume
    costume(m,rig,e)

def finish(m,rig,e):
    # Every generated group is marked by its anatomical or mechanical part
    # before decoration. No outside texture is projected onto the character.
    if e==24:
        from writing import draw
        mesh=draw(Mesh(),rig)
        for v in mesh.vert:v[:,12]=121
        return mesh
    if e==20:
        import bitroad
        cubes=Mesh()
        bitroad.rider(cubes,rig)
        for v in cubes.vert:v[:,12]=121
        return cubes
    if e in (3,10,11,15):
        from inkride import build
        page=Mesh()
        build(page,rig,e)
        if e==10:
            from inkride import han_cap
            han_cap(page,rig)
        if e==11:
            from inkride import tang_silk
            tang_silk(page,rig)
        for chunk in page.vert:chunk[:,12]=121
        return page
    vertices,indices=m.pack()
    vertices=vertices.copy()
    ids={i:k for k,i in rig.keys.items()}
    part=np.full(max(ids)+1,14,np.int32)
    tags={'body':1,'head':2,'wing':3,'back':4,'reach':5,'flight':6,'upper':7,'lower':8,'toe':9,
          'eye':10,'iris':11,'brow':12,'closed':12,'cloth':13,'fw':15,'rw':15,'lamp':16,'steer':17,
          'crank':18,'pedal':18,'cog':18,'link':18,'prop':18}
    for i,k in ids.items():part[i]=tags.get(k if isinstance(k,str) else k[0],14)
    group=part[vertices[:,10].astype(int)]
    vertices[:,12]=100+group
    v=vertices[:,:3]
    # The nose, pouch, tail and proportions are still in the bind pose.
    bill=(group==2)&(v[:,0]>.326)
    if e in (0,3,10,11,15,16,18,19):
        amount={0:.19,3:.095,10:.22,11:.15,15:.27,16:.21,18:.16,19:.16}[e]
        v[bill,0]+=(v[bill,0]-.326)*amount
        v[bill,1]+=(1.994-v[bill,1])*amount*.83
    if e in [0,2,7,10,12,13,14,15,16,18,19,20,24]:
        # Replace the touring luggage, crest or original primary feathers.
        keep=(group!=13)
        if e in (0,2,7,10,12,13,14,15,16,18,19):
            # Remove original bags and the rolled document, but retain frame
            # triangles spanning the axle, rear stays and saddle.
            xyz=v[indices].mean(axis=1)
            bags=(group[indices[:,0]]==14)&(xyz[:,0]<-.516)&(xyz[:,1]>.57)
            indices=indices[~bags]
        if e in (2,7,10,13,14,16):
            keep &= (group!=4)
            keep &= ~((group==2)&(v[:,0]<-.06)&(v[:,1]>2.088))
        if e in (20,24):keep=(group!=17)|(v[:,0]<.7)
        if e in (13,16):keep &= (group>=14)
        if e==16:keep &= ~((group==14)&(v[:,0]<-.461)&(v[:,1]>.412))
        indices=indices[np.all(keep[indices],axis=1)]
    out=Mesh();out.vert=[vertices];out.tri=[indices];out.count=len(vertices)
    start=len(out.vert)
    if e in [2,7,10,12,13,14]:
        with out.group(bone=rig.get('frame')) as carrier:
            for s in [-1,1]:
                carrier.bars([-.65,.35,s*.061],[-.861,.802,s*.098],.009,'50402e',METAL,9)
                carrier.bars([-.96,.793,s*.097],[-.315,.793,s*.065],.013,'765538',METAL,9)
                carrier.bars([-.96,.804,s*.095],[-.34,.811,s*.065],.007,'eba651',GOLD,8)
            carrier.box([-.706,.807,0],[.506,.016,.2],'59382c',TIMBER)
    decorate(out,rig,e)
    for data in out.vert[start:]:
        data[:,12]=np.where(data[:,12]==0,121,data[:,12])
    return out

def articulate(rig,e,root,t):
    from vestments import action
    if e==24:
        import writing
        writing.action(rig,root)
    action(rig,e,root,t)
