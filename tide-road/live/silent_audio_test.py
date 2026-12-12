"""Exercise the output device clock using a buffer of zero-valued samples."""
from sound import *
from time import sleep
t=Track()
try:
    assert t.handle,'No default audio device'
    t.buf=c.create_string_buffer(len(t.data))
    for frame in (0,10368,16128):
        t.begin(frame)
        assert t.header is not None
        start=perf_counter()
        q=Time(2,0,0)
        for j in range(60):
            sleep(.01);t.clock()
        ret=t.device.waveOutGetPosition(t.handle,c.byref(q),c.sizeof(q))
        active=perf_counter()-start
        print('Seek',frame,'active',round(active,4),'device',q.type,q.count,'diff ms',round((t.clock()-frame/60-active)*1000,3))
        assert not ret and q.count>0 and abs(t.clock()-frame/60-active)<.11
        t.end()
finally:
    t.close()
