"""Compare structural points through each moving gate. Units are 4K display pixels."""
from route import *
from director import camera_at,radians
from bicycle import Armature, Bicycle,FRONT,REAR
from courier import Courier
from render import TEMP
import json

def sample(rail,t,rig,bike,bird):
    rail.animate(bike,bird,t)
    c=camera_at(t,rail)
    vp=perspective(radians(c.fov),2.4)@look(c.eye,c.look,c.roll)
    def point(name,v):return local(np.array(v),rig.transforms[rig.keys[name]])
    framepoints=[point('fw',FRONT),point('rw',REAR),point('lamp',LAMP)]
    for sign in [-1,1]:
        framepoints.extend([point(('pedal',sign),[0,0,0]),point(('eye',sign),[0,0,0])])
    framepoints.extend([point('head',[1.23,1.92,0]),point('body',[-.27,1.38,.12])])
    coords=np.array(framepoints)@vp[:,:3].T+vp[:,3]
    return (coords[:,:2]/coords[:,3:]+1.)*np.array([1920,800])
def compare():
    rig=Armature();m=Mesh();bike=Bicycle(m,rig);bird=Courier(m,rig)
    bird.silk.pose=lambda *a:None
    results=[]
    for a,b in zip(PARTS,PARTS[1:]):
        if b.id in (9,25):continue
        first,second=Route(a.id),Route(b.id)
        centre=b.begin
        values=[]
        for offset in range(-27,28):
            t=centre+offset/60.
            left=sample(first,t,rig,bike,bird)
            right=sample(second,t,rig,bike,bird)
            values.append(np.linalg.norm(left-right,axis=1))
        values=np.array(values)
        results.append(dict(into=b.title,time=round(centre,3),at_gate=round(float(values[27].max()),4),
           through=round(float(values.max()),4),axles=round(float(values[:,:2].max()),4)))
    (TEMP/'registration.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
    for r in results:print(r['time'],r['into'],r['at_gate'],r['through'],r['axles'])
    print(len(results),'crossings,',len(results)*55,'frame pairs')
if __name__=='__main__':compare()
