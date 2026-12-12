"""A per-application 48 kHz clock. No changes to the device or system volume."""
import ctypes as c
from ctypes import wintypes as w
from time import perf_counter
from pathlib import Path
from engine import PAYLOAD,LENGTH

class WaveFormat(c.Structure):
    _pack_=1
    _fields_=[('tag',w.WORD),('chans',w.WORD),('rate',w.DWORD),('speed',w.DWORD),
              ('block',w.WORD),('bits',w.WORD),('extra',w.WORD)]
class Header(c.Structure):
    _fields_=[('data',c.c_void_p),('size',w.DWORD),('used',w.DWORD),('user',c.c_size_t),
              ('flags',w.DWORD),('loops',w.DWORD),('next',c.c_void_p),('reserved',c.c_size_t)]
class Time(c.Structure):
    _fields_=[('type',w.DWORD),('count',w.DWORD),('pad',w.DWORD)]

class Track:
    def __init__(self,silent=False):
        self.start=0.;self.running=False;self.mute=False
        self.start_time=0.;self.correction=0.;self.last=0.
        self.handle=w.HANDLE(None)
        self.data=(PAYLOAD/'sound.pcm').read_bytes()
        self.samples=len(self.data)//4
        assert self.samples==round(LENGTH*48000)
        self.buf=c.c_char_p(self.data)
        self.header=None
        self.silent=silent
        self.device=c.WinDLL('winmm')
        if silent:return
        fmt=WaveFormat(1,2,48000,192000,4,16,0)
        status=self.device.waveOutOpen(c.byref(self.handle),c.c_uint32(0xffffffff),c.byref(fmt),0,0,0)
        if status:self.handle=w.HANDLE(None)
    def begin(self,frame,with_audio=True):
        self.end()
        self.start=frame/60.;self.correction=0.
        self.start_time=perf_counter()
        self.running=True;self.last=self.start
        if not with_audio or not self.handle or self.mute:return
        index=frame*800
        if index>=self.samples:return
        data=c.cast(self.buf,c.c_void_p).value+index*4
        h=Header(data,(self.samples-index)*4,0,0,0,0,None,0)
        if self.device.waveOutPrepareHeader(self.handle,c.byref(h),c.sizeof(h)):return
        self.header=h
        if self.device.waveOutWrite(self.handle,c.byref(h),c.sizeof(h)):
            self.device.waveOutUnprepareHeader(self.handle,c.byref(h),c.sizeof(h))
            self.header=None
        self.start_time=perf_counter()
    def end(self):
        self.running=False
        if self.header is not None:
            self.device.waveOutReset(self.handle)
            self.device.waveOutUnprepareHeader(self.handle,c.byref(self.header),c.sizeof(self.header))
            self.header=None
    def clock(self):
        elapsed=perf_counter()-self.start_time
        if self.header is not None:
            q=Time(2,0,0)
            if not self.device.waveOutGetPosition(self.handle,c.byref(q),c.sizeof(q)):
                unit={1:1000.,2:48000.,4:192000.}.get(q.type)
                if unit:
                    position=q.count/unit
                    if position>0 and abs(elapsed-position)<.24:
                        self.correction+=.072*(position-elapsed-self.correction)
        self.last=max(self.last,self.start+elapsed+self.correction)
        return self.last
    def close(self):
        self.end()
        if self.handle:
            self.device.waveOutClose(self.handle);self.handle=w.HANDLE(None)
