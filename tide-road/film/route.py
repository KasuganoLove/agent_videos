"""The road, shot clock and wheel contact solve shared by the entire film."""
from geometry import *
from bicycle import R,AX,GEAR,LAMP

from story import *

def curve(x,keys):
    for (a,h),(b,g) in zip(keys,keys[1:]):
        if x<=b:return h+(g-h)*ease(a,b,x)
    return keys[-1][1]

def _ease(a,b,t):
    u=np.clip((t-a)/(b-a),0.,1.)
    return u*u*(3.-2*u)

def _integral(v,t):
    return np.r_[0.,np.cumsum(.5*(v[:-1]+v[1:])*np.diff(t))]

def base_speed(t):
    speed=5.18+.33*np.sin(t*.85)+.22*np.cos(t*1.45)
    speed*=.29+.71*_ease(4.,13.,t)
    speed*=1-.22*_ease(37.,42.,t)+.22*_ease(52.,58.,t)
    speed*=1+.47*_ease(70.,78.,t)-.47*_ease(86.,90.,t)
    speed*=1+.25*_ease(97.,105.,t)-.25*_ease(114.,119.,t)
    speed*=1.-_ease(131.3,136.72,t)
    return speed

def timebase():
    t=np.linspace(0.,LENGTH,round(LENGTH*600)+1)
    # Original coast, gap and tower retain their physical timing. Inserted
    # lengths of road are stitched to the incoming and outgoing velocities.
    def bridge(t,a,b,v0,v1):
        u=(t-a)/(b-a)
        return v0+(v1-v0)*_ease(a,b,t)+np.sin(pi*u)**2*(.25*np.sin(1.26*t)-.66)
    speed=base_speed(t)
    for a,b,offset in [(38.4,52.8,14.4),(72.,112.8,55.2),(158.4,223.2,120.)]:
        first=speed[np.argmin(abs(t-a))]
        other=base_speed(t-offset)
        last=other[np.argmin(abs(t-b))]
        speed=np.where(t>=b,other,np.where(t>a,bridge(t,a,b,first,last),speed))
    def slow(a,b,c,d,k):
        return 1.-k*_ease(a,b,t)+k*_ease(c,d,t)
    # The wall drawing comes to life, then the court poses on a downbeat.
    speed*=.012+.988*_ease(3.56,5.83,t)
    speed*=slow(28.73,29.9,30.68,31.87,.97)
    speed*=1.+.52*_ease(25.3,26.46,t)*(1.-_ease(27.79,28.71,t))
    speed*=1.+.45*_ease(31.57,32.5,t)*(1.-_ease(33.5,34.98,t))
    speed*=slow(100.,101.4,102.75,104.1,.73)
    speed*=slow(215.,216.55,220.92,222.21,.61)
    shutter=slow(133.35,134.4,139.2,140.25,.706)
    # A numerical integral decouples elapsed physical time from the camera.
    return t,speed,_integral(speed*shutter,t),_integral(shutter,t)

TIMES,VELOCITY,ARC,PHYSICAL=timebase()
DRIVE=(1.-_ease(133.92,134.39,TIMES)+_ease(139.1,139.97,TIMES))*(1.-_ease(251.73,252.58,TIMES))
CRANK_ARC=np.r_[0.,np.cumsum(np.diff(ARC)*.5*(DRIVE[:-1]+DRIVE[1:]))]
def metres(t):return float(np.interp(t,TIMES,ARC))
def sim_time(t):return float(np.interp(t,TIMES,PHYSICAL))
def motion_time(t):return sim_time(t+55.2)-55.2
def velocity(t):return float(np.interp(t,TIMES,VELOCITY))
def pedal_phase(t):return float(np.interp(t,TIMES,CRANK_ARC))/(R*GEAR)

def pose_time(t):
    e=chapter(t)
    if e==22:return display_time(t)
    if e in [16,20,21]:
        p=BY_ID[e];w=ease(.66,1.31,min(t-p.begin,p.end-t))
        hz={16:10,20:12,21:8}[e]
        return mix(t,p.begin+np.floor((t-p.begin)*hz+1.e-6)/hz,w)
    return t

class Route:
    def __init__(self,era):
        p=BY_ID[era]
        self.era=era;self.start=p.begin;self.end=p.end
        self.shift=p.offset
        self.offset=metres(self.start)
        self.length=metres(self.end)-self.offset
        self.lip=metres(134.4)-self.offset;self.land=metres(139.2)-self.offset
        self.gap0=self.lip+.7;self.gap1=self.land-.7
        self.half=([2.08,2.14,3.33,1.79,2.31,1.86,1.55,2.06,2.08,2.08][era]
                   if era<10 else {12:2.3,14:2.72,17:1.63}.get(era,2.08))
        self.basis=np.linspace(-240,320,56001)
        # Ease the last few metres of both roads to a shared tangent. In the
        # camera's frame their origins, tangents and road normals then agree.
        self.joints=[]
        self._measure()
        if era not in (9,25):
            for distance in [0.,self.length]:
                if era==8 and distance>0:continue
                x=float(self.abscissa(distance))
                p=self.profile(x)
                tangent=(self.profile(x+.01)-self.profile(x-.01))/.02
                self.joints.append((x,p,tangent))
            self._measure()

    def _measure(self):
        centers=self.profile(self.basis)
        ds=np.linalg.norm(np.diff(centers,axis=0),axis=1)
        total=np.r_[0.,np.cumsum(ds)]
        self.arcs=total-total[24000]

    def profile(self,x):
        x=np.asarray(x,dtype=np.float64)
        e=self.era
        z=(1.-np.cos(x*.079))*1.35+.23*np.sin(x*.155)
        h=.18*np.sin(x*.143)-.06*np.sin(x*.28)
        if e in (0,9):
            z=x*0;h=x*0
        elif e==1:
            z=-2.14*np.sin(x*.078);h=.53*np.sin(x*.102-.44)
        elif e==2:
            z=.68*np.sin(x*.072);h=.39*np.sin(x*.074)+.11*np.cos(x*.23)
        elif e==3:
            z=3.3*np.sin(x*.077+.8)+.51*np.sin(x*.113)
            h=1.67*np.sin(x*.052-.49)+.29*np.sin(x*.19)
        elif e==4:
            h=.64*np.cos(x*.069)+.28*np.sin(x*.14);z=-2.*np.sin(x*.086)
        elif e==5:
            # The parabola joins the splined launch and landing ramps with
            # matching slopes; the two catches are separated by open water.
            a=self.lip-.26; b=self.land-.32
            k=(x-a)/(b-a)
            height=1.83; fall=1.35
            air=4*height*k*(1.-k)-fall*k
            before=(4*height-fall)/(b-a)*4.7*np.expm1(np.minimum(0.,(x-a)/4.7))
            after=-fall+(-4*height-fall)/(b-a)*4.8*(-np.expm1(-np.maximum(0.,(x-b)/4.8)))
            h=np.where(x<a,before,np.where(x>b,after,air))+2.1
            z=.16*np.sin(x*.061)
        elif e==6:
            z=4.6*np.sin(x*.054);h=.96*np.sin(x*.093)+.66*np.cos(x*.047)
        elif e==7:
            z=1.75*np.sin(x*.098);h=.18*np.sin(x*.111)+1.8*_ease(34.,63.,x)
        elif e==8:
            z=.85*np.sin(x*.069)+.7*np.sin(x*.115)
            h=.04*x+3.6*_ease(12,62,x)-.04*np.maximum(0,x-67)+.13*np.sin(x*.081)
        elif e==12:
            span=self.length
            h=2.54*np.exp(-((x-span*.505)/9.86)**2)
            z=.41*np.sin(x*.154)
        elif e==14:
            z=.392*np.sin(x*.116);h=.15*np.sin(x*.19)
        elif e==17:
            z=.27*np.sin(x*.169)
            h=.073*x
        elif e==18:
            z=x*0;h=x*.262
        elif e>=10:
            z=x*0;h=x*0
        points=np.stack([x,h,z],axis=-1)
        for x0,anchor,v in self.joints:
            q=x-x0
            weight=1.-_ease(6.5,17.,abs(q))
            points+=weight[...,None]*(anchor+q[...,None]*v-points)
        return points

    def distance(self,t):
        return metres(t)-self.offset
    def abscissa(self,d):
        return np.interp(d,self.arcs,self.basis)
    def sample(self,s):
        return self.profile(self.abscissa(s))
    def axes(self,s):
        f=norm(self.sample(s+.013)-self.sample(s-.013))
        r=norm(np.cross(f,UP))
        u=norm(np.cross(r,f))
        return f,u,r
    def place(self,s,y=0.,z=0.):
        f,u,r=self.axes(s)
        return frame(f,u,r,self.sample(s)+y*UP+z*r)
    def side(self,s,z=0.,y=0.):
        f,u,r=self.axes(s)
        if np.ndim(z):z=np.asarray(z)[...,None]
        if np.ndim(y):y=np.asarray(y)[...,None]
        return self.sample(s)+z*r+y*u
    def point(self,s,z=0,y=0):
        return self.side(float(s),z,y)

    def dynamics(self,t):
        s=self.distance(t)
        f,u,r=self.axes(s)
        slope=(self.axes(s+.15)[0]-self.axes(s-.15)[0])/.30
        v=velocity(t)
        bank=np.clip(np.dot(slope,r)*v**2/9.81,-.22,.22)
        return float(bank),float(-np.dot(slope,r)*2*AX)

    def bike_pose(self,t):
        s=self.distance(t)
        bank,yaw=self.dynamics(t)
        crank=pedal_phase(pose_time(t))
        age=t-self.shift
        if self.era==5:
            q=ease(79.05,79.55,age)*(1.-ease(83.53,84.12,age))
            bank+=q*(.133*sin((age-79.)*1.42)-.13)
        wobble=.023*sin(crank)*sat(velocity(t)*.54)
        bank+=wobble
        if self.era==8:bank-=.073*ease(136.07,136.92,age)
        delta=AX
        for _ in range(2):
            poses=np.array([s-delta,s+delta])
            surface=self.sample(poses)
            tangents,normals,sides=self.axes(poses)
            wheels=surface+R*(normals*cos(bank)+sides*sin(bank))
            delta*=2*AX/np.linalg.norm(wheels[1]-wheels[0])
        forward=norm(wheels[1]-wheels[0])
        side=norm(np.cross(forward,UP));up=norm(np.cross(side,forward))
        z=side*cos(bank)-up*sin(bank)
        y=up*cos(bank)+side*sin(bank)
        center=(wheels[0]+wheels[1])*.5
        root=frame(forward,y,z,center-y*R)
        if self.era==5 and 79.90<age<83.32:
            # Weight moves aft for take-off. The rear tyre leaves last.
            amount=ease(79.90,80.35,age)*(1-ease(82.67,83.32,age))
            root=root@pivot([0,R,0],rz((-.34*atan2(forward[1],forward[0])+.022)*amount))
        if self.era==20:
            u=sat((t-self.start-2.72)/1.96)
            root=shift([0.,1.30*4.*u*(1.-u),0.])@root@pivot([0,R,0],rz(.28*sin(TAU*u)))
        return root,yaw

    def action(self,t):
        age=t-self.start
        weight=ease(1.20,2.01,min(age,self.end-t)) if self.era not in (0,8) else (ease(1.20,2.01,self.end-t) if self.era==0 else ease(1.2,2.01,age))
        shared=.021*sin(t*.932)
        t=t-self.shift
        if self.era>9:t=age
        angle=.017*sin(t*1.317)+.027*cos(t*2.16)
        lift=.02*sin(t*.65-.14)
        effort=.11+.05*cos(t*.74);spread=0
        if self.era==0:
            angle+=curve(t,[(0,0),(3.9,.42),(5.3,.42),(6.1,.06),(8.,-.19),(9.,-.24),(11.,.02)])
            lift+=curve(t,[(0,0),(6.,-.052),(7.2,.035),(8.2,.14),(10.,.11),(11.4,-.05),(14.,.10)])
        elif self.era==1:
            lift+=.13*ease(14.8,18.,t)
        elif self.era==2:
            angle+=.39*ease(27.6,29.,t)*(1-ease(31,32.,t));lift+=.21*ease(28.,30.,t)*(1-ease(32.,34.,t))
        elif self.era==3:
            lift+=.13*ease(42.65,44.,t)*(1-ease(47.9,50.,t))
            angle-=.33*ease(48,49.9,t)*(1-ease(52.,53.3,t))
        elif self.era==4:
            lift-=.1*ease(58,59.6,t)
            effort+=.48*ease(64,71,t)
        elif self.era==5:
            effort=curve(t,[(72,.55),(75,.84),(78.1,1.),(79.45,.08),(83.69,.05),(84.21,1.1),(85.08,.43),(88,.25)])
            lift+=curve(t,[(72,-.03),(76.,-.19),(77.5,.075),(79,.07),(80.7,.06),(82.2,-.12),(84,.08),(86,-.16)])
            spread=ease(78.8,80.24,t)*(1-ease(83.2,84.52,t))
            if 83.39<t<85.73:
                # The sprung saddle and the rider's chest settle after the catch.
                age=t-83.39
                effort+=.51*sin(13.*age)*np.exp(-2.54*age)
                lift-=.21*sin(14.1*age)*np.exp(-2.9*age)
        elif self.era==6:
            lift+=curve(t,[(88.8,-.21),(89.7,-.26),(91.3,.37),(93.3,.34),(94.4,.11),(95.63,-.31),
                           (96.11,-.26),(97.,.28),(100.8,.20),(101.72,.24),(103.2,.03)])
            angle+=curve(t,[(88.8,0),(91.17,.13),(93.1,.34),(94.6,.14),(95.73,-.12),(97.7,-.26),(100.1,.07),(102.9,-.08)])
        elif self.era==7:
            effort+=.47*ease(103,108,t);lift+=.11*ease(105,113,t)
        elif self.era==8:
            lift+=curve(t,[(117.6,.11),(123,-.13),(127,.06),(132,.14),(134.7,.52),(137.13,.68),(138.36,.47),(139.27,.55),(144,.40)])
            angle+=.28*ease(135.,137.8,t)
            effort+=.62*ease(119.,123.,t)*(1-ease(129.,131.,t))
        elif self.era>=10:
            angle=curve(age,[(0.,0.),(1.53,-.04),(2.91,.16),(4.01,.047),(5.16,-.118),(7.2,.0)])
            lift=.08*sin(age*1.56)+.047*cos(age*2.)
            if self.era==15:lift+=.22*ease(1.6,3.45,age)*(1.-ease(4.28,5.3,age))
            if self.era==17:angle-=.39*ease(2.93,3.42,age)*(1.-ease(4.7,5.7,age))
            if self.era in (16,18,19,20,24):angle=0.
            if self.era==20:effort+=.81*ease(1.4,2.55,age)*(1.-ease(2.68,3.22,age))
        blink=0.
        for close in [3.98,7.64,12.65,19.12,27.8,34.41,39.4,47.96,49.41,54.22,61.68,67.32,73.51,75.5,76.54,78.48,82.26,84.36,90.28,95.04,103.41,111.37,118.9,121.6,126.9,133.5,137.8,142.1]:
            blink=max(blink,ease(close-.065,close,t)*(1-ease(close+.014,close+.1,t)))
        blink=max(blink,ease(137.67,137.88,t)*(1-ease(138.21,138.51,t)))
        if self.era==15:blink=0.
        return mix(shared,angle,weight),mix(.035,lift,weight),mix(.131,effort,weight),spread,blink*weight

    def expression(self,t):
        age=t-self.start
        if self.era>=10:
            w=ease(1.,1.6,min(age,self.end-t))
            return w*(.31*sin(age*1.27)),w*(.84*sin(age*2.19)) if self.era!=15 else 1.1*w,0.
        t=t-self.shift
        # The eye leads the turn of the head; gaze drops to the empty lantern,
        # follows the spark and lifts to the light at the top of the tower.
        y=curve(t,[(0,0),(4.,0),(7.19,-.54),(8.08,.36),(10.7,.08),(16.,.58),(22.,.11),
             (27.4,.23),(28.,.66),(33.,.41),(36.,.08),(44.9,.47),(48.,-.13),(56.,.56),(62.,.23),
             (70.,0),(74.,-.43),(75.7,-.46),(76.91,.21),(78.,.55),(80.1,.39),(82.09,-.45),
             (84.32,-.81),(89.96,-.65),(90.61,.83),(93.22,.58),(94.16,.19),(95.58,-.94),(96.2,-.76),
             (98.,.37),(101.1,.42),(101.9,-.35),(102.45,.32),(115.,.59),(121.,.36),(125.,.27),
             (131.4,-.48),(133.,.72),(137.38,.85),(138.,.14),(139.,.56)])
        x=.12*cos(t*1.8)+.07*sin(3.47*t)+.32*sin(t*.34)-.75*ease(29.5,29.7,t)*(1.-ease(30.93,31.,t))
        tension=ease(72.,74.6,t)*(1.-ease(79.49,82.4,t))+.67*ease(84.13,85.75,t)*(1.-ease(90.01,90.53,t))
        w=ease(1.20,1.84,min(age,self.end-self.start-age) if self.era!=8 else age)
        return x*w,y*w,tension*w

    def animate(self,bike,bird,t):
        k=pose_time(t)
        root,steer=self.bike_pose(t);roll=metres(k)/R
        a=sim_time(k)
        angle,lift,effort,spread,blink=self.action(k)
        crank=pedal_phase(k)
        jolt=0. if t<139.2 else .148*np.exp(-2.57*(t-139.2))*sin((t-139.2)*22.3)
        feet,fork=bike.pose(root,roll,crank,steer,.026*sin(a*12)*sat(velocity(k))+jolt,ease(255.8,256.63,t))
        bird.pose(root,feet,fork,a,crank,0,spread,angle,lift,effort,blink,a,self.expression(k))
        return root,local(LAMP,root@fork)
