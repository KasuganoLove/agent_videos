"""Time-continuous playback of two constrained silk streamers.

The simulation runs at fixed substeps, independent of camera, playback speed,
shutter sampling and the order in which the shots are rendered.
"""
import numpy as np
from geometry import *

class Ribbons:
    def __init__(self,mesh,rig):
        self.rig=rig
        self.count=23
        self.dt=1/120
        self.lengths=(1.37,.91)
        self.ids=[]
        for k,length in enumerate(self.lengths):
            ids=[rig.get(('cloth',k,i)) for i in range(self.count)]
            self.ids.append(ids)
            across=np.array([-.5,-.44,-.37,-.18,.18,.37,.44,.5])
            along=np.linspace(0,1,self.count)
            taper=1-.12*along-.14*along**6
            w=(.125 if k==0 else .084)*across[None,:]*taper[:,None]
            depth=.009*np.sin((across[None,:]+along[:,None]*.42)*6.28)
            v=np.stack([w*0,w,depth],-1)
            cols=np.array([color(c) for c in ['8d1d1d','d93321','ee3b28','ed3926','f4552b','e64322','c03422','85221e']])
            color_grid=np.tile(cols,(self.count,1,1))
            color_grid[-4]=color('ffd78a');color_grid[-5]=color('ffcb62')
            color_grid[-2:]*=.96
            if k:color_grid*=np.array([.86,.78,.79])
            ns=np.broadcast_to([0,0,1.],v.shape)
            mesh.grid(v,color_grid,CLOTH,n=ns,bone=np.repeat(ids,len(across)))
        self.frames=None

    def simulate(self,seconds,wind=1.,offset=0):
        n=self.count
        dt=self.dt
        t0=1.0
        d=np.array(self.lengths)[:,None]/(n-1)
        x=np.linspace(0.,1.,n)[None,:]
        q=x*np.array(self.lengths)[:,None]
        points=np.zeros((2,n,3))
        points[:,:,0]=-q;points[:,:,1]=q*.12;points[:,:,2]=q*np.array([.21,.28])[:,None]
        old=points.copy()
        length=int(np.ceil((seconds+t0)/dt))+4
        frames=np.empty((length,2,n,3),dtype=F)
        f=np.array([[.4],[2.1]])
        # Centreline clearance on the courier's arched back. A stiffer fold at
        # the neck keeps the free ends from passing through the flight feathers.
        spine=np.array([0.,.109,.254,.474,.718,.894,1.004,1.149,1.46])
        height=np.array([0.,.023,.033,.001,-.071,-.131,-.169,-.51,-1.52])
        hem=np.array([[.0],[.013]])
        crease=np.array([[.0],[.022]])
        for i in range(length):
            time=i*dt-t0+offset
            prev=points.copy()
            force=np.empty_like(points)
            g=wind(time) if callable(wind) else wind
            wave=np.sin(8.5*time-10*q+f)+.49*np.sin(13.05*time-17*q+f*1.5)
            force[:,:,0]=-40.*g-8.
            force[:,:,1]=6.+wave*(12+13*g)+8.*sin(3.6*time)-2.*x
            force[:,:,2]=6.5+g*10.1*np.sin(6.2*time-7.44*q-f)-3*points[:,:,2]
            points+=(points-old)*.955+force*dt**2
            old=prev
            points[:,0]=0
            # A stiff folded root, followed by free spans with distance constraints.
            points[:,1,0]=-d[:,0]*.86
            points[:,1,1]=d[:,0]*np.array([.41+.10*sin(time*8),-.13])
            points[:,1,2]=d[:,0]*np.array([.21,.41])
            for _ in range(5):
                for start in (0,1):
                    a=points[:,start:-1:2];b=points[:,start+1::2]
                    v=b-a
                    diff=v*(.5-.5*d[:,:,None]/np.maximum(1e-6,np.linalg.norm(v,axis=2,keepdims=True)))
                    if start==0:diff[:,0]=0
                    if start==1:diff[:,0]*=2
                    a+=diff;b-=diff
                    points[:,0]=0
                points[:,2:-1]=.945*points[:,2:-1]+.0275*(points[:,1:-2]+points[:,3:])
                floor=np.interp(-points[:,:,0],spine,height)+hem
                clear=np.maximum(0.,np.abs(points[:,:,2]+.112)-.362)
                points[:,2:,1]=np.maximum(points[:,2:,1],(floor-2.2*clear)[:,2:])
                points[:,2:7,2]=np.maximum(points[:,2:7,2],crease)
            delta=norm(np.diff(points,axis=1))*d[:,:,None]
            points[:,1:]=np.cumsum(delta,axis=1)
            frames[i]=points
        self.frames=frames

    def pose(self,root,t,spread):
        if self.frames is None:self.simulate(8,1.)
        frame=(max(-.72,t)+1.)/self.dt
        it=min(int(frame),len(self.frames)-2)
        p=mix(self.frames[it],self.frames[it+1],sat(frame-it))
        f=np.linspace(0.,1.,self.count)
        for k in (0,1):
            knots=p[k]
            knots[:,1]+=spread*f*.46
            v=norm(np.gradient(knots,axis=0))
            angle=np.sin(t*5.2-f*8.3+k)*.48+.12
            w=norm(np.stack([f*0,np.cos(angle),np.sin(angle)],1))
            z=norm(np.cross(w,v));w=norm(np.cross(v,z))
            world=np.broadcast_to(I,(self.count,4,4)).copy()
            world[:,:3,0]=-v;world[:,:3,1]=w;world[:,:3,2]=z
            world[:,:3,3]=knots+vec(-.122,1.644-k*.027,.112+k*.009)
            matrices=root@world
            for j,id in enumerate(self.ids[k]):self.rig.transforms[id]=matrices[j]
