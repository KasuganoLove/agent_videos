"""Evaluate the cycle, its bearing points and framing against the camera timeline."""
import json
import argparse
from time import perf_counter
import numpy as np
from render import project,TEMP
from director import camera_at,shotStarts,radians
from route import *
from bicycle import Armature, Bicycle, FRONT, REAR
from courier import Courier, HEAD

def inspect(rate):
    rig=Armature()
    m=Mesh()
    bike=Bicycle(m,rig)
    bird=Courier(m,rig)
    # Cloth has no effect on the mechanical or camera measurements.
    bird.silk.pose=lambda *a:None
    del m
    def bone(name):return rig.transforms[rig.keys[name]]
    def at(name,v):return local(np.atleast_2d(v),bone(name))[0]
    rail=None
    rows=[];total=round(264*rate)
    before=perf_counter()
    times={1,20,99,225,440,*(round(total*j/5) for j in range(1,6))}
    for frame in range(total):
        t=frame/rate
        era=chapter(t)
        if rail is None or era!=rail.era:rail=Route(era)
        index=era
        root,lantern=rail.animate(bike,bird,t)
        camera=camera_at(t,rail)
        vp=perspective(radians(camera.fov),2.4)@look(camera.eye,camera.look,camera.roll)
        wheels=np.array([at('rw',REAR),at('fw',FRONT)])
        len_error=abs(np.linalg.norm(wheels[1]-wheels[0])-2*AX)
        span=rail.distance(t)+np.array([-AX,AX])
        # Two Newton steps project the hub onto the centre spline. The tyre
        # normal is confined to the wheel plane; the bank is not a height bias.
        for _ in range(2):
            diff=wheels-rail.sample(span)
            span+=np.sum(diff*rail.axes(span)[0],axis=1)
        f,u,r=rail.axes(span)
        axis=np.stack([bone('rw')[:3,2],bone('fw')[:3,2]])
        effective=R*np.sqrt(np.maximum(0.,1.-np.sum(axis*u,axis=1)**2))
        clearance=np.sum((wheels-rail.sample(span))*u,axis=1)-effective
        mask=(span>=rail.gap0)&(span<=rail.gap1) if era==5 else np.zeros(2,dtype=bool)
        if era==20 and 2.719<t-rail.start<4.681:mask[:]=True
        clearance[mask]=0.
        shin_err=0.;foot_err=0.;wrist_err=0.
        for j,s in enumerate([-1,1]):
            hip,knee,hock,point,sole=bird.contacts[j]
            shin_err=max(shin_err,abs(np.linalg.norm(hip-knee)-.514),abs(np.linalg.norm(knee-hock)-.481))
            foot_err=max(foot_err,np.max(np.abs(bone(('toe',s))-bone(('pedal',s)))))
            if rail.action(t)[3]<.0001:
                grip=vec(.449,1.155,.316*s)
                wrist_err=max(wrist_err,np.linalg.norm(at('steer',grip)-at(('reach',s),grip)))
        # Conservative projected boundaries of the goggles, beak and both tyres.
        above=[HEAD+[0,.285,0],[.227,2.32,0],[1.244,1.96,0],[-.137,2.301,0]]
        upper=local(above,bone('head'))
        ring=np.arange(32)*(TAU/32.)
        low=np.stack([R*np.cos(ring),R*np.sin(ring),ring*0],1)
        lower=np.concatenate([local(low+REAR,bone('rw')),local(low+FRONT,bone('fw'))])
        def margins(points):
            pp=points@vp[:,:3].T+vp[:,3]
            if np.min(pp[:,3])<=0:return -1.
            return float(.5-.5*np.max(abs(pp[:,:2]/pp[:,3:4])))
        eye=project(vp,at(('eye',1),[0,0,0]))
        rows.append([t,index,len_error,*clearance,shin_err,foot_err,wrist_err,
                     margins(upper),margins(lower),*eye[:2],*project(vp,lantern)[:2]])
        if frame+1 in times or frame%120==0:
            elapsed=perf_counter()-before
            print(f'{frame+1}/{total} frames | {elapsed:.3f} s | {(frame+1)/elapsed:.2f} fps',flush=True)
    a=np.array(rows)
    np.save(TEMP/'continuity.npy',a)
    if not np.all(np.isfinite(a)):raise ArithmeticError('frame data not finite')
    summary={}
    for j,name in enumerate(['wheelbase','rear tyre','front tyre','leg','sole','wing grip'],start=2):
        row=np.argmax(abs(a[:,j]))
        summary[name]={'max_mm':round(float(1000*abs(a[row,j])),4),'at':round(float(a[row,0]),4)}
    margins={}
    for i in np.unique(a[:,1]).astype(int):
        q=a[a[:,1]==i]
        margins[int(i)]=[round(float(q[0,0]),3),round(float(q[:,8].min()*100),1),round(float(q[:,9].min()*100),1)]
    result=dict(fps=rate,tested=len(a),geometry=summary,framing=margins)
    (TEMP/'continuity.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(summary)
    print('min. head/tyre margins by shot in %')
    for i,x in margins.items():print(f'{i:2} · {x[0]:6.2f} · {x[1]:6.1f} · {x[2]:6.1f}')
    print(f'Finished {len(a)} poses, {perf_counter()-before:.2f}s')

if __name__=='__main__':
    opt=argparse.ArgumentParser()
    opt.add_argument('--fps',type=int,default=60)
    inspect(opt.parse_args().fps)
