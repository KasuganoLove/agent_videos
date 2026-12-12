"""Native, untranscoded verification path for Windows.

This backend uses the production scene constructors, simulation, shader sources,
framebuffer layout and P010 resolve. Only persistent GPU allocations differ.
The film master and the browser package are never opened here.
"""
import os,sys,time,ctypes,math
from pathlib import Path
LIVE=Path(__file__).resolve().parent
FROZEN=hasattr(sys,'_MEIPASS')
if FROZEN:
    PAYLOAD=Path(sys._MEIPASS)/'art'
else:
    WORK=LIVE.parents[1]/'codex_tmp'
    PAYLOAD=WORK/'live63'/'data'
    sys.path.insert(0,str(LIVE.parent/'film'))
os.environ['OMP_NUM_THREADS']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,glfw
import moderngl as gl
import movie,titles,press
import render
from render import bind,source
from record import Shutter
from story import *
from geometry import look,perspective,vec,UP,norm

def incoming(key):
    buf=np.fromfile(PAYLOAD/(key+'.tex'),dtype='u1')
    w,h,c,mip,x,y,cw,ch=map(int,buf[:32].view('<u4'))
    px=np.zeros((h,w,c),np.uint8)
    px[y:y+ch,x:x+cw]=buf[32:].reshape(ch,cw,c)
    return (w,h),c,px,mip

class Resident(movie.Movie):
    def __init__(self,ctx):
        self.shelf={};self.hidden=False;self.no_text=False
        self.exposing=None;self.beam=None
        self.spin=(0.,0.,1.)
        # Create the original FBOs in the current WGL window, not a headless one.
        previous=gl.create_standalone_context
        gl.create_standalone_context=lambda **k:ctx
        try:super().__init__(3840,4,1,True,True)
        finally:gl.create_standalone_context=previous
        self.gpu.ctx=ctx
        self.lettering=True
        if FROZEN:self.silkData=np.load(PAYLOAD/'silk-01.npy')
        self.labels={};self.panels={}
        self.direct=self.gpu.render
        self.gpu.render=self.draw_state
        titles.page=lambda w,h,k:k
    def texture(self,name):
        dims,ch,raw,mip=incoming(name)
        tex=self.gpu.ctx.texture(dims,ch,data=raw)
        tex.repeat_x=False;tex.repeat_y=False
        if mip:tex.build_mipmaps()
        else:tex.filter=(gl.LINEAR,gl.LINEAR)
        return tex
    def artwork(self):
        for k in [0,1,2,3,4]+[100+p.id for p in PLATES]:
            self.labels[k]=self.texture('label'+str(k))
        for e in (20,21,23,24):self.panels[e]=self.texture('panel'+str(e))
        self.gpu.displayPrints=[self.texture('press'+str(j)) for j in range(3)]
        if (PAYLOAD/'beam.bin').is_file() and '--unpacked-traces' not in sys.argv:
            from beam import Memory
            self.beam=Memory(PAYLOAD/'beam.bin')
    def state_at(self,t,era=None):
        if self.beam is not None and self.exposing is not None and (era if era is not None else chapter(t))==19:
            self.load(19)
            current,index,center=self.exposing
            data=self.beam.load(self,current,index,t,center)
            if data is not None:return data
        return super().state_at(t,era)
    def draw_state(self,st,bones,read=True,jitter=(0.,0.),targetPanel=None):
        gpu=self.gpu
        e=st.era
        if self.no_text:st.caption=None
        if st.caption is not None:
            gpu.type=self.labels[st.caption];gpu.lastType=st.caption
        if e in self.panels:
            gpu.bezels[e%2]=self.panels[e];gpu.hudEras[e%2]=e
        if self.spin!=(0.,0.,1.):self.orbit(st.camera)
        if self.hidden:
            groups=gpu.groups
            gpu.groups={k:v for k,v in groups.items() if k!='hero'}
            if e==19:
                for buf in gpu.traces:buf.clear()
        try:return self.direct(st,bones,read,jitter,targetPanel)
        finally:
            if self.hidden:gpu.groups=groups
    def orbit(self,c):
        yaw,pitch,zoom=self.spin
        d=c.eye-c.look
        length=np.linalg.norm(d)
        angle=math.atan2(d[0],d[2])+yaw
        elev=np.clip(math.asin(np.clip(d[1]/length,-1.,1.))+pitch,-1.47,1.47)
        s=math.cos(elev)
        c.eye=c.look+vec(math.sin(angle)*s,math.sin(elev),math.cos(angle)*s)*(length/zoom)
        if c.focus:c.focus/=zoom
    def load(self,e):
        if self.era==e:return
        if e in self.shelf:
            self.era=e
            self.route,self.world,self.rig,self.bird,self.bike,self.gpu.groups=self.shelf[e]
        else:
            self.cache={}
            super().load(e)
            self.shelf[e]=self.cache[e]

class OpticalBench:
    def __init__(self,ctx):
        self.ctx=ctx
        self.film=Resident(ctx)
        self.shutter=Shutter(self.film,16,60,192.)
        self.shader=self.shutter.shader
        self.out=self.shutter.out
    def expose(self,number,quality=16):
        # Preserve the exact order and offsets of the original sixteen samples.
        k=self.shutter
        t=number/60.
        j=int(np.searchsorted(k.cuts,number,side='right')-1)
        begin,end=k.cuts[j:j+2]/60.
        samples={1:(8,),2:(4,12),3:(2,8,13),4:(1,5,10,14),8:(0,3,4,7,8,11,12,15),16:range(16)}[quality]
        for h,i in enumerate(samples):
            dt=k.times[i] if quality==16 else (((h+.5)/quality)-.5)*(192./21600.)
            if self.film.beam is not None and 10313<=number<11018 and quality>1:
                dt=k.times[i]
            sub=max(begin,min(t+dt,end-.00002))
            self.film.exposing=(number,i if quality>1 else 16,sub)
            self.film.frame(sub,k.offsets[i] if quality>1 else (0,0),False)
            self.shader['firstPass'].value=int(h==0)
            self.shader['lastPass'].value=int(h+1==quality)
            self.shader['weight'].value=1./quality
            self.ctx.memory_barrier()
            self.shader.run(120,100)
            self.ctx.memory_barrier()
        self.film.exposing=None
    def frame_bytes(self,number,quality=16):
        self.expose(number,quality)
        return self.out.read()
def window(show,title='归潮公路 · 原画放映',w=1420,h=650):
    if not glfw.init():raise RuntimeError('无法启动 GLFW')
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR,4)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR,3)
    glfw.window_hint(glfw.OPENGL_PROFILE,glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.VISIBLE,glfw.TRUE if show else glfw.FALSE)
    glfw.window_hint(glfw.SAMPLES,0)
    glfw.window_hint(glfw.DOUBLEBUFFER,1)
    win=glfw.create_window(w,h,title,None,None)
    if not win:raise RuntimeError('未能创建 OpenGL 4.3 窗口')
    glfw.make_context_current(win)
    ctx=gl.create_context(require=430)
    glfw.swap_interval(0)
    return win,ctx
