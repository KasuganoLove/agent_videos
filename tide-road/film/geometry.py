"""Mesh and rig construction. Y is up. The bicycle faces +X, with its left side at +Z."""
from dataclasses import dataclass
from functools import lru_cache
from math import sin, cos, pi, atan2
import numpy as np
import mapbox_earcut

TAU = 2*pi
UP = np.array([0.,1.,0.])
X = np.array([1.,0.,0.])
Z = np.array([0.,0.,1.])
I = np.eye(4, dtype=np.float32)
F = np.float32
def vec(x,y,z):
    return np.array([x,y,z],dtype=F)

def norm(a):
    a=np.asarray(a,dtype=F)
    return a/np.maximum(1.e-10,np.linalg.norm(a,axis=-1,keepdims=True))

def mix(a,b,t):
    return a+(b-a)*t

def sat(t):
    return min(1.,max(0.,t))

def ease(a,b,v):
    f=sat((v-a)/(b-a))
    return f*f*(3.-2.*f)

def smooth(t):
    x=sat(t)
    return x*x*x*(10.-15.*x+6.*x*x)

def shift(p):
    m=I.copy()
    m[:3,3]=p
    return m

def scale(s):
    m=I.copy()
    m[:3,:3]*=np.asarray(s,dtype=F)
    return m

def rot(axis,t):
    x,y,z=norm(axis)
    a=cos(t);b=sin(t);q=1-a
    return np.asarray([[a+q*x*x,q*x*y-z*b,q*x*z+y*b,0],
                       [q*x*y+z*b,a+q*y*y,q*y*z-x*b,0],
                       [q*x*z-y*b,q*y*z+x*b,a+q*z*z,0],[0,0,0,1]],dtype=F)

def rx(t):
    return rot(X,t)
def ry(t):
    return rot(UP,t)
def rz(t):
    return rot(Z,t)

def pivot(p,rotation):
    return shift(p)@rotation@shift(-np.asarray(p))

def local(p,matrix):
    return np.asarray(p)@matrix[:3,:3].T+matrix[:3,3]

def frame(x,y,z,p):
    m=I.copy()
    m[:3,0]=x;m[:3,1]=y;m[:3,2]=z;m[:3,3]=p
    return m

def align_y(a,b):
    p,q=np.asarray(a),np.asarray(b)
    d=q-p
    y=norm(d)
    z=norm(np.cross(X if abs(y[0])<.94 else Z,y))
    x=np.cross(y,z)
    return frame(x,d,z,(p+q)*.5)

def look(eye,at,roll=0):
    z=norm(eye-at)
    x=norm(np.cross(UP,z));y=np.cross(z,x)
    if roll:
        x,y=x*cos(roll)+y*sin(roll),y*cos(roll)-x*sin(roll)
    m=I.copy()
    m[0,:3]=x;m[1,:3]=y;m[2,:3]=z;m[:3,3]=-m[:3,:3]@eye
    return m

def perspective(fovy,ratio,near=.045,far=1400):
    q=1/np.tan(fovy*.5)
    return np.array([[q/ratio,0,0,0],[0,q,0,0],[0,0,-(near+far)/(far-near),-2*near*far/(far-near)],[0,0,-1,0]],dtype=F)

def ortho(side,near,far):
    m=I.copy()
    m[0,0]=m[1,1]=2./side;m[2,2]=-2/(far-near);m[2,3]=-(far+near)/(far-near)
    return m

@lru_cache(None)
def color(text):
    h=text.lstrip('#')
    if len(h)==3:h=''.join(ch*2 for ch in h)
    return np.array([int(h[i:i+2],16) for i in [0,2,4]],dtype=F)/255.

def rgb(v):
    return color(v) if isinstance(v,str) else np.asarray(v,dtype=F)

# Material values feed the lighting pass, including edge weight, emission,
# roughness and wind. Colors in the model are pigment swatches in sRGB.
MATTE, ENAMEL, METAL, DARK, FEATHER, CLOTH, GLOW, GLASS = range(8)
ROCK, TIMBER, LEAF, GRASS, FOAM, ROPE, ROOF, ROAD = range(8,16)
WATER, INK, GOLD, LIGHT, STAR, CLOUD, CANOPY, PETAL = range(16,24)
HERO = {ENAMEL, METAL, DARK, FEATHER, CLOTH, GLASS, GOLD}

@lru_cache(None)
def grid_indices(rows,cols,wrap=False):
    ids=np.arange(rows*cols,dtype=np.uint32).reshape(rows,cols)
    l=ids[:-1] if wrap else ids[:-1,:-1]
    r=np.roll(ids[:-1],-1,axis=1) if wrap else ids[:-1,1:]
    return np.stack([l,r,l+cols,r,r+cols,l+cols],-1).reshape(-1,3)

def normals(pts,idx):
    p=pts[idx]
    faces=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    out=np.zeros_like(pts)
    for n in range(3):
        np.add.at(out,idx[:,n],faces)
    return norm(out)

@lru_cache(None)
def sphere(n,m):
    u=np.arange(n)*TAU/n
    v=np.linspace(-pi/2,pi/2,m+1)[:,None]
    p=np.stack([np.cos(u)*np.cos(v),np.sin(v)+np.zeros_like(u),np.sin(u)*np.cos(v)],-1).astype(F)
    return p.reshape(-1,3),grid_indices(m+1,n,True)

@lru_cache(None)
def boxdata():
    pts=[];ns=[];ids=[]
    for k in range(3):
        for s in [-1,1]:
            n=np.zeros(3);n[k]=s
            u=np.roll(n,1);v=np.cross(n,u)
            ids.extend([[len(pts),len(pts)+1,len(pts)+2],[len(pts)+2,len(pts)+3,len(pts)]])
            pts.extend([.5*(n+x*u+y*v) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
            ns.extend([n]*4)
    return np.array(pts,dtype=F),np.array(ns,dtype=F),np.array(ids,dtype=np.uint32)

def catmull(points, count=5, closed=False):
    p=np.array(points,dtype=F)
    pad=np.concatenate([p[-1:] if closed else p[:1],p,p[:2] if closed else p[-1:]])
    a,b,c,d=[pad[i:i+len(p)-1+int(closed)] for i in range(4)]
    t=np.arange(count,dtype=F)[None,:,None]/count
    q=b[:,None,:]+t*.5*((c-a)[:,None,:]+t*((2*a-5*b+4*c-d)[:,None,:]+t*(-a+3*b-3*c+d)[:,None,:]))
    q=q.reshape(-1,p.shape[-1])
    return q if closed else np.concatenate([q,p[-1:]])

def ribbon_frame(points):
    d=norm(np.gradient(points,axis=0))
    ref=X if abs(d[0,0])<.8 else Z
    t=norm(np.cross(d[0],ref));axes=[t]
    for v in d[1:]:
        a=t-np.dot(t,v)*v
        t=a/max(.00001,np.linalg.norm(a))
        axes.append(t)
    return np.array(axes,dtype=F),np.cross(d,axes)

class Mesh:
    def __init__(self):
        self.vert=[];self.tri=[];self.count=0
        self.matrix=I;self.bone=0

    def add(self,pos,indices,col,mat=MATTE,n=None,flat=False,aux=0.,uv=None,bone=None):
        pos=np.asarray(pos,dtype=F).reshape(-1,3)
        i=np.asarray(indices,dtype=np.uint32).reshape(-1,3)
        if n is None:n=normals(pos,i)
        else:n=np.asarray(n,dtype=F).reshape(-1,3)
        m=self.matrix
        if m is not I:
            pos=local(pos,m)
            n=norm(n@np.linalg.inv(m[:3,:3]))
        q=np.empty((len(pos),14),dtype=F)
        q[:,:3]=pos;q[:,3:6]=n;q[:,6:9]=rgb(col)
        q[:,9]=-(mat+1) if flat else mat
        q[:,10]=self.bone if bone is None else bone
        q[:,11]=aux
        q[:,12:14]=0 if uv is None else uv
        self.vert.append(q);self.tri.append(i+self.count);self.count+=len(pos)

    def group(self,transform=I,bone=None):
        other=Mesh()
        other.vert=self.vert;other.tri=self.tri
        other.matrix=self.matrix@transform
        other.bone=self.bone if bone is None else bone
        # Groups have their own vertex base; the parent merges on exit.
        other.vert=[];other.tri=[]
        other.owner=self
        return other

    def __enter__(self):
        return self

    def __exit__(self,typ,value,tb):
        if not typ and self.count:
            owner=self.owner
            v,f=self.pack()
            owner.vert.append(v);owner.tri.append(f+owner.count);owner.count+=len(v)

    def pack(self):
        if len(self.vert)==1:return self.vert[0],self.tri[0]
        return np.concatenate(self.vert),np.concatenate(self.tri)

    def add_batch(self,verts,idx,transforms,cols=None,bones=None):
        m=np.asarray(transforms,dtype=F);num=len(m)
        if not num:return
        v=np.broadcast_to(verts,(num,*verts.shape)).copy()
        v[:,:,:3]=verts[:,:3]@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3]
        v[:,:,3:6]=norm(verts[:,3:6]@np.linalg.inv(m[:,:3,:3]))
        if cols is not None:v[:,:,6:9]*=np.array(cols,dtype=F)[:,None,:]
        if bones is not None:v[:,:,10]=np.asarray(bones)[:,None]
        f=(idx[None,...]+(np.arange(num,dtype=np.uint32)*len(verts)+self.count)[:,None,None])
        self.vert.append(v.reshape(-1,14));self.tri.append(f.reshape(-1,3));self.count+=len(verts)*num

    def grid(self,p,col,mat=MATTE,wrap=False,flat=False,aux=0,n=None,bone=None):
        p=np.asarray(p,dtype=F);rows,cols=p.shape[:2]
        if not isinstance(col,str) and np.ndim(col)>1:col=np.reshape(col,(-1,3))
        if np.ndim(aux)>0:aux=np.reshape(aux,(-1,))
        self.add(p,grid_indices(rows,cols,wrap),col,mat,n=n,flat=flat,aux=aux,bone=bone)

    def box(self,p,d,col,mat=MATTE,r=I,aux=0):
        v,n,i=boxdata()
        self.add((v*d)@r[:3,:3].T+p,i,col,mat,n=n@r[:3,:3].T,aux=aux)

    def ball(self,p,d,col,mat=MATTE,r=I,seg=16,rings=None,flat=False,aux=0):
        v,i=sphere(seg,rings or max(5,seg//2))
        self.add((v*d)@r[:3,:3].T+p,i,col,mat,n=norm(v/d)@r[:3,:3].T,flat=flat,aux=aux)

    def bars(self,a,b,r,col,mat=MATTE,seg=10,r2=None,flat=False,aux=0,cap=True):
        a=np.atleast_2d(np.asarray(a,dtype=F));b=np.atleast_2d(np.asarray(b,dtype=F))
        k=len(a);axis=norm(b-a)
        ref=np.where((np.abs(axis[:,0])>.85)[:,None],Z,X)
        radial=norm(np.cross(axis,ref));sec=np.cross(axis,radial)
        theta=np.arange(seg)*TAU/seg
        radius=np.broadcast_to(np.asarray(r,dtype=F),(k,))
        radius2=radius if r2 is None else np.broadcast_to(np.asarray(r2,dtype=F),(k,))
        edge=(radial[:,None,:]*np.cos(theta)[None,:,None]+sec[:,None,:]*np.sin(theta)[None,:,None]).astype(F)
        pa=a[:,None,:]+edge*radius[:,None,None];pb=b[:,None,:]+edge*radius2[:,None,None]
        pos=np.concatenate([pa,pb],axis=1)
        taper=(radius-radius2)/np.maximum(1.e-5,np.linalg.norm(b-a,axis=1))
        nr=norm(edge+taper[:,None,None]*axis[:,None,:])
        ns=np.concatenate([nr,nr],axis=1)
        idx=grid_indices(2,seg,True)
        if cap:
            pos=np.concatenate([pos,pa,pb],axis=1)
            ns=np.concatenate([ns,np.repeat(-axis[:,None,:],seg,1),np.repeat(axis[:,None,:],seg,1)],axis=1)
            jj=np.arange(1,seg-1,dtype=np.uint32)
            f=np.stack([jj*0,jj,jj+1],axis=1)
            idx=np.concatenate([idx,f+2*seg,f+3*seg])
        num=pos.shape[1]
        faces=idx[None,...]+(np.arange(k,dtype=np.uint32)*num)[:,None,None]
        if not isinstance(col,str) and np.ndim(col)==2:col=np.repeat(col,num,0)
        self.add(pos,faces,col,mat,n=ns,flat=flat,aux=aux)

    def tube(self,points,r,col,mat=MATTE,seg=8,curve=0,flat=False,aux=0):
        p=np.array(points,dtype=F)
        radii=np.broadcast_to(np.array(r,dtype=F),(len(p),))
        if curve:
            a=catmull(np.column_stack([p,radii]),curve);p=a[:,:3];radii=np.maximum(a[:,3],.0001)
        v,w=ribbon_frame(p)
        angles=np.arange(seg)*TAU/seg
        n=(v[:,None,:]*np.cos(angles)[None,:,None]+w[:,None,:]*np.sin(angles)[None,:,None])
        self.grid(p[:,None,:]+n*radii[:,None,None],col,mat,True,flat,aux,n=n)

    def ring(self,p,r,minor,col,mat=MATTE,axis='z',seg=56,sides=8,arc=(0,TAU),aux=0):
        theta=np.linspace(*arc,seg+1)[:,None,None];phi=(np.arange(sides)*TAU/sides)[None,:,None]
        a,b,c={'z':(X,UP,Z),'x':(UP,Z,X),'y':(X,Z,UP)}[axis]
        u=np.cos(theta)*a+np.sin(theta)*b; n=np.cos(phi)*u+np.sin(phi)*c
        self.grid(p+u*r+n*minor,col,mat,True,aux=aux,n=n)

    def loft(self,stations,col,mat=MATTE,axis='x',seg=28,curve=0,flat=False,aux=0):
        # Stations are centre xyz and the two elliptical radii transverse to the spine.
        s=np.array(stations,dtype=F)
        if curve:s=catmull(s,curve)
        a,b={'x':(UP,Z),'y':(X,Z),'z':(X,UP)}[axis]
        t=np.arange(seg)[None,:,None]*TAU/seg
        y=np.maximum(.0001,s[:,3,None,None]);z=np.maximum(.0001,s[:,4,None,None])
        p=s[:,None,:3]+a*np.cos(t)*y+b*np.sin(t)*z
        self.grid(p,col,mat,True,flat,aux)

    def poly(self,points,col,mat=MATTE,flat=True,aux=0):
        p=np.asarray(points,dtype=F)
        if len(p)==3:idx=[[0,1,2]]
        else:
            face=np.sum(np.cross(p,np.roll(p,1,axis=0)),axis=0)
            uv=np.delete(p,np.argmax(abs(face)),axis=1)
            idx=mapbox_earcut.triangulate_float32(uv,np.array([len(p)],np.uint32))
        self.add(p,idx,col,mat,flat=flat,aux=aux)

    def beam(self,a,b,w,h,col,mat=MATTE,aux=0):
        m=align_y(a,b)
        self.box(m[:3,3],(w,1,h),col,mat,m,aux)
