"""Cut outlines, tapered strokes and inlaid friezes in a three-dimensional volume."""
from props import *
from inkride import brush

PRINT=40
CUT=41
MOTIF=42
def dot(m,xy,rx,ry,c,z=0.,angle=0.,depth=.009):
    m.ball([*xy,z],[rx,ry,depth],c,MOTIF,rz(angle),seg=18)
def slab(m,x,y,z,w,h,c):
    m.box([x,y,z],[w,h,.04],c,PRINT)
def region(m,p,c,z=0.,border=None,width=.006):
    pts=np.column_stack([p,np.full(len(p),z)])
    m.poly(pts,c,PRINT)
    if border:line(m,np.append(pts[:,:2],pts[0:1,:2],0),width,border,z+.003,0)
def line(m,xy,r,c,z=.0,detail=4,kind=CUT):
    v=np.column_stack([xy,np.full(len(xy),z)])
    m.tube(v,r,c,kind,6,detail)
def ring(m,x,y,r,th,c,z=0.,arc=(0,TAU)):
    m.ring([x,y,z],r,th,c,CUT,seg=40,sides=6,arc=arc)
def petal(m,xy,w,c,z=.0,wet=0,edge=None):
    pts=[[*pair,z] for pair in xy]
    brush(m,pts,w,c,wet,96,edge,CUT)
def sun(m,x,y,r,n,c,edge,z=0.):
    dot(m,(x,y),r,r,c,z)
    ring(m,x,y,r+.017,.011,edge,z+.02)
    for j in range(n):
        v=vec(cos(j*TAU/n),sin(j*TAU/n),.0)
        p=vec(x,y,z)
        m.bars(p+v*(r+.054),p+v*(r+.098+r*.21*(j%2)),.011,edge,CUT,6,.002)
def frieze(m,y,z,x0,x1,size,method,colors):
    a,b,c=colors
    width=size*.8
    slab(m,(x0+x1)/2,y,z-.027,x1-x0,size*1.2,a)
    for dy in [-.51,.51]:
        slab(m,(x0+x1)/2,y+size*dy,z+.017,x1-x0,.015,b)
    for i,x in enumerate(np.arange(x0,x1,width)):
        with m.group(shift([x,y,z+.027])@scale([width,width,1])) as t:
            if method==0:
                region(t,[(0,-.57),(.49,.57),(.98,-.57)],b)
                region(t,[(.22,-.57),(.49,.09),(.76,-.57)],a,.005)
                dot(t,(.5,-.331),.089,.089,c,.014)
            elif method==1:
                line(t,[(.0,-.43),(.85,-.43),(.85,.45),(.146,.45),(.146,-.186),(.582,-.186),(.582,.193),(.332,.193)],.059,b,.038,0)
            elif method==2:
                region(t,[(.04,0.),(.5,.518),(.96,0),(.5,-.518)],b)
                ring(t,.5,.0,.181,.061,a,.02)
                dot(t,(.5,.0),.097,.097,c,.027)
            elif method==3:
                for j in range(4):
                    dot(t,(.5+.217*cos(j*pi*.5),.21*sin(j*pi*.5)),.217,.112,b,.01,j*pi*.5)
                dot(t,(.5,0),.118,.118,c,.019)
def classic_road(m,rail,top,edge,strip):
    ribbon(m,rail,-35,rail.length+35,-4.5,3.5,0.,0.,top,PRINT,.4)
    for s in [-1,1]:
        ribbon(m,rail,-35,rail.length+35,1.287*s,1.317*s,.004,.004,edge,PRINT)
        ribbon(m,rail,-35,rail.length+35,1.371*s,1.384*s,.005,.005,strip,PRINT)
