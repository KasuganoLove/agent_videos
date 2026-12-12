"""Travelling light, gravity-driven spray, foam and streaks in world coordinates."""
from geometry import *
from route import motion_time, velocity, LAMP
from bicycle import FRONT

def lamp_center(route,t):
    matrix,steer=route.bike_pose(t+route.shift)
    return local(LAMP,matrix@pivot(FRONT,ry(steer)))

class Arc:
    def __init__(self,route,beacon=None):
        self.up=beacon is not None
        if self.up:
            self.start=132.18;self.stop=136.37
            self.source=lamp_center(route,self.start)
            self.target=beacon
            self.spline=catmull([self.source,[78.45,9.71,.6],[78.7,12.16,1.69],[77.21,14.34,.35],
                [77.93,16.21,-3.96],[81.36,18.37,-7.49],[85.6,20.93,-7.7],
                [90.31,23.19,-6.74],[94.39,23.68,-2.37],[95.45,21.34,-2.78],self.target],64)
        else:
            self.start=91.57;self.stop=95.68
            self.source=vec(39.,13.6,-28.)
            self.target=lamp_center(route,self.stop)
            self.spline=catmull([self.source,[41.55,13.14,-21.3],[40.41,10.34,-15.94],[36.83,6.73,-10.02],
                [34.28,6.17,-6.86],[33.064,5.81,-3.18],[32.48,4.32,.47],[33.155,2.54,2.149],
                [33.65,1.59,4.12],[34.72,.89,4.33],self.target],64)
    def at(self,t):
        u=sat((t-self.start)/(self.stop-self.start))
        f=u*(len(self.spline)-1)
        i=min(len(self.spline)-2,int(f))
        return mix(self.spline[i],self.spline[i+1],f-i)
    def weight(self,t):
        return ease(self.start-.05,self.start+.29,t)*(1.-ease(self.stop-.1,self.stop+.14,t))
    def size(self,t):
        return .033+.113*ease(132.26,133.63,t) if self.up else .084+.31*(1.-sat((t-self.start)/(self.stop-self.start)))**1.64

def emissary(world,beacon=None):
    """Continuous tapered strands, with a travelling cutoff in the fragment pass."""
    path=Arc(world.route,beacon)
    world.arc=path
    def flight(t,_):
        return shift(path.at(t))@scale(max(.00001,path.size(t)*path.weight(t)))
    with world.animated(('sunseed',path.up),flight) as star:
        star.ball([0,0,0],1.,'ffbf51',GLOW,seg=22,aux=2.96)
    mesh=world.flares
    times=np.linspace(path.start,path.stop,519)
    centers=np.array([path.at(t) for t in times])
    p=(times-path.start)/(path.stop-path.start)
    width=np.array([path.size(t) for t in times])
    a,b=ribbon_frame(centers)
    gold=['ffd373','ff8e34','ffe7ad','ffad46']
    for j in range(4):
        twist=p*TAU*(2.4+j*.57)+2.17*j
        offset=(a*np.cos(twist)[:,None]+b*np.sin(twist)[:,None])
        offset*=((width*.84+.058*j)*np.sin(np.pi*p)**.73)[:,None]
        mid=centers+offset*(j!=0)
        first,last=ribbon_frame(mid)
        angle=np.arange(7)*TAU/7
        normal=first[:,None,:]*np.cos(angle)[None,:,None]+last[:,None,:]*np.sin(angle)[None,:,None]
        radius=width*(.475 if j==0 else .113)
        v=mid[:,None,:]+normal*radius[:,None,None]
        meta=np.repeat(times,7)
        shape=np.stack([np.repeat(radius,7),np.full(len(times)*7,j)],-1)
        mesh.add(v,grid_indices(len(times),7,True),gold[j],33,n=normal,aux=meta,uv=shape)
    rng=np.random.default_rng(33531)
    indices=rng.integers(3,len(times)-3,1020)
    amt=rng.uniform(-1.,1.,(len(indices),3))
    spread=norm(amt)*rng.uniform(.1,.86,(len(indices),1))*(width[indices,None]*3.83)
    points=centers[indices]+spread
    sizes=width[indices,None]*rng.uniform(.009,.069,(len(indices),1))
    v=points[:,None,:]+np.stack([a[indices],-b[indices],-a[indices],b[indices]],1)*sizes[:,None,:]
    cols=np.array([rgb(c) for c in gold])[rng.integers(0,4,len(indices))]
    mesh.add(v,4*np.arange(len(indices))[:,None]+[0,1,2,0,2,3],np.repeat(cols,4,axis=0),33,
        aux=np.repeat(times[indices],4),uv=np.tile([0.,4.],(len(indices)*4,1)))

def spray(mesh,p,v,born,radius,colors,mode):
    # An elongated octahedron, transported along its parabolic trajectory in the vertex shader.
    count=len(p)
    shape=np.stack([np.repeat(radius,6),np.tile(np.arange(6),count)],1)
    idx=6*np.arange(count)[:,None]+[0,2,3,0,3,4,0,4,5,0,5,2,1,3,2,1,4,3,1,5,4,1,2,5]
    mesh.add(np.repeat(p,6,axis=0),idx,np.repeat(colors,6,axis=0),mode,
             n=np.repeat(v,6,axis=0),aux=np.repeat(born,6),uv=shape,flat=True)

def tire_wash(world):
    r=np.random.default_rng(8042)
    route=world.route
    cols=np.array([rgb(c) for c in ['bcfcff','70bad9','7398a3','8fc8d4','5294a4','dafffe']])
    def wake(t0,t1,z,number,strength,width,front):
        t=r.uniform(t0,t1,number)
        born=np.array([motion_time(ti) for ti in t])
        s=np.array([route.distance(ti+route.shift) for ti in t])+(.649 if front else -.649)
        s+=r.normal(0,.026,number)
        direction,up,side=route.axes(s)
        scale=r.uniform(.42,1.,number)
        sign=r.choice([-1,1],number)
        pos=route.side(s,z+sign*r.uniform(.011,width,number),.014)
        forward=r.uniform(-1.36,.73,number)*strength
        lateral=sign*r.uniform(.213,1.31,number)*strength
        initial=up*(strength*scale)[:,None]+direction*forward[:,None]+side*lateral[:,None]
        sizes=r.uniform(.0025,.010,number)*(1+.16*strength)
        spray(world.effects,pos,initial,born,sizes,cols[r.integers(0,len(cols),number)],34)
    for front in [True,False]:
        wake(72.,79.1,0.,2180,.91,.045,front)
        wake(84.20,88.8,0.,1770,1.21,.043,front)
    wake(83.43,83.95,0.,721,2.63,.16,True)
    wake(83.99,84.38,0.,650,2.18,.11,False)
    # The breaker hits the far rail and throws a second sheet over the bow.
    # Select each droplet from the impact-time distribution then solve v0
    # to arrive at a thin curtain around the brass lantern.
    n=2380
    t=r.normal(84.747,.107,n)
    s=np.array([route.distance(ti+route.shift) for ti in t])+.69
    duration=r.uniform(.236,.464,n)
    born=np.array([motion_time(ti) for ti in t])-duration
    origin=route.side(s+r.uniform(-.29,.77,n),r.uniform(-2.4,-1.68,n),r.uniform(-.65,.28,n))
    target=route.side(s+r.normal(0,.37,n),r.normal(0,.31,n),r.uniform(.24,1.8,n))
    initial=(target-origin)/duration[:,None]+UP*(4.905*duration[:,None])
    sizes=r.uniform(.0037,.0195,n)
    spray(world.effects,origin,initial,born,sizes,cols[r.integers(0,len(cols),n)],34)
    # Wind-whipped crests. The starting points are kept well below the bridge
    # across the gap; they must not spoil the outline of the gliding bird.
    n=4970
    born=r.uniform(71.,85.,n)
    anchor=np.array([route.distance(ti+route.shift) for ti in np.interp(born,
            np.array([motion_time(q) for q in np.linspace(71.,89.,240)]),np.linspace(71.,89.,240))])
    x=anchor+r.uniform(-10.,15.,n)
    z=r.uniform(-10.,-3.,n)
    pos=np.stack([x,r.uniform(-6.2,-4.8,n),z],1)
    speed=r.uniform([-3.1,3.1,-.9],[1.05,8.76,2.5],(n,3))
    spray(world.effects,pos,speed,born,r.uniform(.011,.054,n),cols[r.integers(0,5,n)],35)
