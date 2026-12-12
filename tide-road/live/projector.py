"""Interactive WGL projection with three time policies and a production-quality still."""
from engine import *
from sound import Track
from screen import Display,BARWIDTH,BARHEIGHT
from time import perf_counter as now
import traceback
import json
import hashlib

class Projector:
    def __init__(self,quiet=False):
        self.started=now()
        self.quiet=quiet
        if not quiet:
            try:ctypes.windll.user32.SetProcessDPIAware()
            except Exception:pass
        sw,sh=ctypes.windll.user32.GetSystemMetrics(0),ctypes.windll.user32.GetSystemMetrics(1)
        width=max(850,min(1900,int(sw*.83),int(sh*1.43)))
        self.win,self.ctx=window(not quiet,w=width,h=round(width*.527))
        glfw.set_window_size_limits(self.win,680,350,glfw.DONT_CARE,glfw.DONT_CARE)
        self.frame=0;self.running=False;self.cover=True;self.mode=0
        self.help=False;self.loading=True;self.sub='启动图形设备';self.progress=.0;self.full=False;self.has_bar=True
        self.updated=now();self.dirty=True;self.drag=None;self.refine=False;self.last_upload=0.
        self.view_change=False;self.hover=False;self.play_after=False;self.resume=False
        self.clock_lead=.009;self.previous=-1;self.low_until=0.;self.exposure_ms=0.
        self.screen=Display(self.ctx,self)
        self.paint()
        self.audio=Track(silent=quiet)
        self.bench=OpticalBench(self.ctx)
        self.scene=self.bench.film
        self.fill()
        if self.loading:return
        self.bind()
        self.paint()
        self.dirty=False
    def paint(self):
        self.screen.draw(self.win,self)
    def fill(self):
        self.sub='准备纸张、题字与展墙';self.progress=.035;self.paint()
        self.scene.artwork()
        stages=[p for p in PARTS if p.id!=9]
        for i,part in enumerate(stages):
            glfw.poll_events()
            if glfw.window_should_close(self.win):return
            self.sub=part.title;self.progress=.081+.89*(i/len(stages));self.paint()
            self.scene.load(part.id)
            self.bench.expose(round(part.picked*60),1)
            self.ctx.finish()
            if self.ctx.error!='GL_NO_ERROR':raise RuntimeError('GL preparation failed for '+part.title)
            if self.quiet:
                t=now()-self.started
                print(f'{i+1}/25 frames | {t:.3f} s | {(i+1)/t:.2f} fps',flush=True)
        self.sub='';self.loading=False;self.progress=1.
    def bind(self):
        glfw.set_key_callback(self.win,self.key)
        glfw.set_cursor_pos_callback(self.win,self.move)
        glfw.set_mouse_button_callback(self.win,self.click)
        glfw.set_scroll_callback(self.win,self.wheel)
        glfw.set_framebuffer_size_callback(self.win,lambda *a:setattr(self,'dirty',True))
        glfw.set_window_iconify_callback(self.win,lambda win,hide:self.pause() if hide else self.wake())
    def wake(self):
        self.updated=now()
        if not self.has_bar:
            glfw.set_input_mode(self.win,glfw.CURSOR,glfw.CURSOR_NORMAL)
            self.dirty=True
        self.has_bar=True
    def normal(self):
        self.scene.spin=(0.,0.,1.)
        self.scene.hidden=False;self.scene.no_text=False
    def changed(self,refine=True):
        self.cover=False;self.dirty=True
        self.view_change=True;self.refine=refine
        self.last_upload=now()
    def pause(self):
        if self.running:
            self.running=False;self.audio.end()
            self.changed(False)
        self.wake()
    def play(self):
        if self.frame>=FRAMES-1:self.frame=0
        self.normal()
        self.help=False;self.cover=False;self.running=True;self.dirty=True
        self.previous=self.frame-1
        self.clock_lead=.008 if self.mode==0 else .066
        self.low_until=0.
        self.audio.begin(self.frame,with_audio=self.mode!=2);self.wake()
    def toggle(self):
        if self.help:self.show_help();return
        if self.running:self.pause()
        else:self.play()
    def goto(self,f,run=None,quick=False):
        if run is None:run=self.running
        self.pause()
        self.frame=min(FRAMES-1,max(0,int(f)))
        if run:self.play()
        else:self.changed(quick)
    def select(self,m):
        running=self.running
        self.pause();self.mode=m;self.dirty=True
        if running:self.play()
    def next(self,s):
        k=index_at(self.frame/60)
        self.normal();self.goto(round(PARTS[(k+s)%len(PARTS)].begin*60),self.running or self.cover)
    def mute(self):
        self.audio.mute=not self.audio.mute
        if self.running and self.mode!=2:self.audio.begin(self.frame)
        self.dirty=True
    def fullscreen(self):
        self.full=not self.full;self.dirty=True
        if self.full:
            self.saved=(*glfw.get_window_pos(self.win),*glfw.get_window_size(self.win))
            mon=glfw.get_primary_monitor();v=glfw.get_video_mode(mon)
            glfw.set_window_monitor(self.win,mon,0,0,v.size.width,v.size.height,v.refresh_rate)
        else:glfw.set_window_monitor(self.win,None,*self.saved,glfw.DONT_CARE)
        glfw.swap_interval(0)
        self.wake()
    def show_help(self):
        if self.help:
            self.help=False;self.dirty=True
            if self.resume:self.play()
        else:
            self.resume=self.running;self.pause();self.help=True;self.dirty=True
    def key(self,w,k,scan,action,mods):
        if action not in (glfw.PRESS,glfw.REPEAT):return
        self.wake()
        if self.help:
            if k in (glfw.KEY_ESCAPE,glfw.KEY_SPACE,glfw.KEY_H,glfw.KEY_ENTER):self.show_help()
            return
        if k==glfw.KEY_ESCAPE:
            if self.full:self.fullscreen()
            elif self.scene.spin!=(0.,0.,1.) or self.scene.hidden or self.scene.no_text:
                self.normal();self.changed(False)
            else:glfw.set_window_should_close(self.win,True)
        elif k==glfw.KEY_SPACE:self.toggle()
        elif k==glfw.KEY_F:self.fullscreen()
        elif k==glfw.KEY_H:self.show_help()
        elif k==glfw.KEY_M:self.mute()
        elif k==glfw.KEY_HOME:self.goto(0)
        elif k in (glfw.KEY_LEFT,glfw.KEY_RIGHT):
            direction=1 if k==glfw.KEY_RIGHT else -1
            if mods&glfw.MOD_SHIFT:self.next(direction)
            else:self.goto(self.frame+direction*300,quick=action==glfw.REPEAT)
        elif k in (glfw.KEY_COMMA,glfw.KEY_PERIOD):
            self.goto(self.frame+(1 if k==glfw.KEY_PERIOD else -1),False,action==glfw.REPEAT)
        elif k in (glfw.KEY_1,glfw.KEY_2,glfw.KEY_3):self.select(k-glfw.KEY_1)
        elif k in (glfw.KEY_0,glfw.KEY_B,glfw.KEY_T):
            self.pause()
            if self.cover:self.goto(round(64.51*60),False)
            if k==glfw.KEY_0:self.normal()
            if k==glfw.KEY_B:self.scene.hidden=not self.scene.hidden
            if k==glfw.KEY_T:self.scene.no_text=not self.scene.no_text
            self.changed(False)
    def move(self,w,x,y):
        self.wake()
        if not self.drag:return
        kind,px,py,sp=self.drag
        if kind=='time':
            xx=self.screen.hit(w,x,y)[0]
            self.goto(round((xx-38.)/(BARWIDTH-76.)*(FRAMES-1)),False,True)
        elif kind in ('stage','orbit'):
            if kind=='stage' and math.hypot(x-px,y-py)<5:return
            self.drag=('orbit',px,py,sp);self.pause()
            if self.cover:self.frame=round(64.51*60)
            scale=max(160.,glfw.get_window_size(w)[0]/2.4)
            self.scene.spin=(sp[0]-(x-px)*2.5/scale,max(-1.22,min(1.22,sp[1]+(y-py)*1.99/scale)),sp[2])
            self.changed()
    def click(self,w,btn,action,mods):
        if btn!=glfw.MOUSE_BUTTON_LEFT:return
        self.wake();x,y=glfw.get_cursor_pos(w);u,v=self.screen.hit(w,x,y)
        if action==glfw.RELEASE:
            prev=self.drag;self.drag=None
            if prev:
                if prev[0]=='time' and self.play_after:self.play()
                elif prev[0]=='stage':self.toggle()
                else:self.changed(False)
            return
        if self.help:self.show_help();return
        if 0<=v<BARHEIGHT and 0<=u<BARWIDTH:
            if v<36:
                self.play_after=self.running
                self.drag=('time',x,y,None)
                self.move(w,x,y)
            elif u<101:self.toggle()
            elif u<186:self.next(1)
            elif 796<u<954:self.show_help()
            elif 954<=u<1505:self.select(min(2,max(0,round((u-1030)/191))))
            elif 1540<u<1665:self.mute()
            elif u>=1665:self.fullscreen()
        else:self.drag=('stage',x,y,self.scene.spin)
    def wheel(self,w,x,y):
        if self.help:return
        self.pause()
        if self.cover:self.frame=round(64.51*60)
        a,b,z=self.scene.spin
        self.scene.spin=(a,b,min(3.44,max(.52,z*math.exp(y*.11))))
        self.changed()
    def samples(self):
        if self.mode!=0:return 16
        e=chapter(self.frame/60.)
        if self.frame<self.low_until:return 1
        if crossover(self.frame/60.) or e in (3,12,14):return 1
        if e==19 and self.scene.beam is not None:return 3
        return 2
    def advance(self):
        # Account for exposure latency in the high-fidelity real-time clock.
        if self.mode==2:n=self.previous+1
        else:
            target=(self.audio.clock()+self.clock_lead)*60
            n=max(self.frame,round(target))
            if self.previous==self.frame and .55<target-self.previous<1.65:n=self.previous+1
        if n>=FRAMES:
            if self.mode!=2 and self.audio.clock()<LENGTH:
                return .001
            self.audio.end();self.running=False;self.frame=0;self.cover=True;self.dirty=True;self.wake()
            return .0
        if n==self.previous:return .0012
        self.frame=n;self.previous=n
        q=self.samples()
        start=now()
        self.bench.expose(n,q)
        self.paint()
        self.ctx.finish()
        cost=now()-start;self.exposure_ms=cost*1000.
        if self.mode==0:
            if cost>.0168:self.low_until=n+18
            self.clock_lead=.87*self.clock_lead+.13*min(cost,.015)
        else:self.clock_lead=.65*self.clock_lead+.35*min(.225,cost)
        self.dirty=self.view_change=self.refine=False
        return .0
    def loop(self):
        while not glfw.window_should_close(self.win):
            glfw.poll_events()
            if self.full and self.has_bar and self.running and now()-self.updated>1.71:
                self.has_bar=False;glfw.set_input_mode(self.win,glfw.CURSOR,glfw.CURSOR_HIDDEN)
            if self.running:
                timeout=self.advance()
                if timeout>0:glfw.wait_events_timeout(timeout)
            else:
                if self.refine and not self.drag and now()-self.last_upload>.13:self.changed(False)
                if self.dirty:
                    if not self.cover and self.view_change:self.bench.expose(self.frame,1 if self.refine else 16)
                    self.paint();self.view_change=self.dirty=False
                glfw.wait_events_timeout(.018 if self.drag or self.refine else .153)
    def close(self):
        self.audio.close()
        glfw.destroy_window(self.win)

def main():
    silent='--test' in sys.argv or '--compare' in sys.argv
    if silent and FROZEN:
        target=Path(sys.argv[-1]).resolve()
        if target.name!='live63' or target.parent.name!='codex_tmp':raise ValueError('Invalid verification path')
        sys.stdout=(target/'bench-stream.log').open('w',encoding='utf8',buffering=1)
        sys.stderr=sys.stdout
    p=Projector(silent)
    try:
        if p.loading:return
        if silent:
            import probe
            probe.run(p,Path(sys.argv[-1]),'--compare' in sys.argv)
        else:p.loop()
    finally:p.close()

if __name__=='__main__':
    try:main()
    except Exception:
        if '--test' in sys.argv or '--compare' in sys.argv:
            traceback.print_exc(file=sys.stderr)
            raise SystemExit(1)
        error=traceback.format_exc()[-1900:]
        ctypes.windll.user32.MessageBoxW(None,'放映机启动或绘制失败。请检查 OpenGL 4.3 支持。\n\n'+error,'画中游',16)
    finally:glfw.terminate()
