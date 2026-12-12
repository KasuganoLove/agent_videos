"""Export three more arrangements of the same rig to draw the cover in WebGL."""
from encode import *
from keyart import LAYERS as POSTER,layer
import base64
class Capture(Exception):pass
def setup():
    data=[]
    for e in [3,2,6]:
        t=POSTER[e]
        m=make_model(e)
        ids=geometric_data(m,e,DATA/'unused',False)
        def capture(s,*args):
            s.opacity=0.
            row=frame_state(m,t,e,ids,s)
            data.append([e,base64.b64encode(row.tobytes()).decode('ascii')])
            raise Capture()
        m.gpu.render=capture
        try:layer(m,e,t)
        except Capture:pass
    assert len(data)==3
    (WEB/'cover.json').write_text(json.dumps(data),encoding='ascii')
if __name__=='__main__':setup()
