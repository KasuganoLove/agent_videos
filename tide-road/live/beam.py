"""Re-evaluate the camera, hardware and phosphor from four exact sets of joints."""
import numpy as np
from pathlib import Path
from director import camera_at,palette
from render import State
from route import sim_time
from titles import typography

class Memory:
    def __init__(self,path):
        with Path(path).open('rb') as f:
            first,n,s,d,slots,channels=map(int,np.fromfile(f,'<u4',6))
            self.slots=np.fromfile(f,'<i4',slots)
            self.columns=np.fromfile(f,'<i4',channels)
            self.common=np.fromfile(f,'<f4',d)
            row=np.empty((n*s,channels),'<u4')
            for offset in range(0,channels,128):
                c=min(128,channels-offset)
                data=np.fromfile(f,'u1',c*4*n*s).reshape(c,4,n*s)
                v=data.transpose(2,0,1).copy().view('<u4').reshape(n*s,c)
                np.cumsum(v,axis=0,dtype='<u4',out=row[:,offset:offset+c])
        self.values=row.view('<f4').reshape(n,s,channels)
        self.first=first
        self.previous=-1
        self.sizes=16*len(self.slots)
    def load(self,m,fr,sample,t,center):
        i=fr-self.first
        if i<0 or i>=len(self.values):return None
        if self.previous!=fr*17+sample:
            self.common[self.columns]=self.values[i,sample]
            self.previous=fr*17+sample
        age=center-t
        lag=0 if age<.01 else 1 if age<.047 else 2 if age<.101 else 3
        width=self.sizes
        offset=0 if not lag else 3+lag*(width+3)
        if not isinstance(m.rig.transforms,np.ndarray):
            m.rig.transforms=np.asarray(m.rig.transforms,dtype='<f4')
        pos=self.common[offset:offset+3]
        a=offset+(3 if lag else 6)
        m.rig.transforms[self.slots]=self.common[a:a+width].reshape(-1,4,4).transpose(0,2,1)
        cam=camera_at(t,m.route)
        state=State(t,cam,palette(19,t),pos,self.common[3:6],19,age=t-m.route.start,timestamp=t,motion=sim_time(t))
        if not lag:typography(state,m.w,m.h)
        return state
