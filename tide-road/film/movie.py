"""A frame is evaluated from absolute film time, including cloth, steering and optics."""
from pathlib import Path
import random
import argparse
import time as clock
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from geometry import *
from render import Renderer,TEMP,State,project
from bicycle import Armature,Bicycle
from courier import Courier
from route import Route,CUTS,chapter,NAMES,LENGTH,motion_time,sim_time,pedal_phase,pose_time
from story import *
from director import camera_at,palette,shotStarts
from props import particles,seabird,facet

class World:
    def __init__(self,route,rig):
        self.route=route;self.rig=rig
        self.rng=random.Random(98219+route.era*7781)
        self.solids=Mesh();self.far=Mesh();self.effects=Mesh();self.flares=Mesh()
        self.animations=[];self.flocks=[]
        self.sea=[None,-5.9,-1.9,-14.,-4.2,-7.4,-2.65,-6.85,-4.25,None][route.era] if route.era<10 else {12:-2.5,14:-1.,17:-3.,23:-3.9}.get(route.era)
        self.static=Mesh()

    def airborne(self,kind,n,tones,diameter):
        particles(self.effects,self.rng.randrange(100000),kind,n,tones,diameter)

    def animated(self,key,fn):
        self.animations.append((key,fn))
        return self.solids.group(bone=self.rig.get(key))

    def flock(self,s0,s1,count,near=False):
        r=self.rng
        for i in range(count):
            phase=r.random()*TAU
            p0=self.route.sample((s0+s1)*.5)
            p0=p0+vec(r.uniform(-10,14),r.uniform(1.52,6.3),r.uniform(-12,-3) if near else r.uniform(-36,-9))
            speed=r.uniform(5.9,8.21)
            weight=r.uniform(.54,1.36)
            k=('flock',self.route.era,len(self.flocks))
            self.flocks.append((k,p0,speed,phase,weight))
            for part in ['body','feathers']:
                with self.solids.group(bone=self.rig.get((k,part))) as bird:
                    seabird(bird,part=part)

    def tick(self,t):
        localTime=t-self.route.start+self.route.shift
        for name,fn in self.animations:self.rig.set(name,fn(t,localTime))
        for key,p0,speed,phase,weight in self.flocks:
            q=localTime-.5*(self.route.end-self.route.start)
            pos=p0+vec(q*speed,.568*sin(t*.83+phase)+.55*cos(t*.32),1.18*sin(phase+q*.53))
            m=shift(pos)@ry(-.166*cos(phase+q*.53))@rz(.053*cos(t*.83+phase))@rx(.181*sin(t*1.04+phase))@scale(weight)
            self.rig.set((key,'body'),m)
            self.rig.set((key,'feathers'),m@scale([1,1.+.65*sin(t*6.3+phase),1]))

    def generate(self):
        if self.route.era==0 or self.route.era>=10:
            import gallery
            gallery.make(self)
        elif self.route.era<=2 or self.route.era==9:
            import origins
            origins.make(self)
        elif self.route.era in [3,4]:
            import scrolls
            scrolls.make(self)
        else:
            import voyage
            voyage.make(self)
        sea=Mesh()
        if self.sea is not None:
            y=self.sea
            facet(sea,[-1200,y,-1200],[-1200,y,1200],[1200,y,1200],[1200,y,-1200],'468',16)
        return [('world',self.solids,True,True,'light'),('distant',self.far,True,True,'light'),
                ('effects',self.effects,False,False,'light'),('magic',self.flares,False,True,'light'),('sea',sea,False,False,'sea')]

class Movie:
    def __init__(self,width=1440,samples=4,quality=1,quiet=False,lettering=False):
        self.w=width;self.h=round(width/2.4)
        self.gpu=Renderer(self.w,self.h,samples,quality)
        self.lettering=lettering
        self.quiet=quiet
        self.cache={}
        self.silkData=None
        self.era=-1
        self.rig=Armature()
        self.scenePage=None

    def cache_silk(self):
        cloth=self.bird.silk
        path=TEMP/'silk-01.npy'
        if self.silkData is None:
            if not path.is_file():
                def wind(t):
                    return 1.+.19*sin(t*1.56)+.24*cos(t*.615)+.63*ease(125.2,129.2,t)*(1-ease(139.2,142.2,t))
                cloth.simulate(LENGTH+1,wind)
                np.save(path,cloth.frames)
            self.silkData=np.load(path)
        cloth.frames=self.silkData

    def load(self,era):
        if self.era==era:return
        before=clock.perf_counter()
        self.era=era
        if era in self.cache:
            self.route,self.world,self.rig,self.bird,self.bike,self.gpu.groups=self.cache.pop(era)
            self.cache[era]=(self.route,self.world,self.rig,self.bird,self.bike,self.gpu.groups)
            return
        while len(self.cache)>2:
            oldest=next(iter(self.cache))
            oldgroups=self.cache.pop(oldest)[-1]
            for draw,_,_ in oldgroups.values():draw.release()
        self.gpu.groups={}
        self.rig=Armature()
        self.route=Route(era)
        main=Mesh()
        self.bike=Bicycle(main,self.rig,era);self.bird=Courier(main,self.rig,era)
        self.cache_silk()
        from livery import finish
        main=finish(main,self.rig,era)
        self.gpu.add('hero',main)
        self.world=World(self.route,self.rig)
        groups=self.world.generate()
        for name,mesh,cast,mirror,kind in groups:
            if mesh.count:self.gpu.add(name,mesh,cast,mirror,kind)
        if not self.quiet:
            print('SCENE',era,'triangles',sum(g[0].count for g in self.gpu.groups.values()),'build',round(clock.perf_counter()-before,3),flush=True)
        self.world.solids=self.world.far=self.world.effects=self.world.flares=None
        self.cache[era]=(self.route,self.world,self.rig,self.bird,self.bike,self.gpu.groups)

    def state_at(self,t,era=None):
        if era is None:era=chapter(t)
        t=display_time(t)
        if era==9:era=8
        self.load(era)
        if era==25:
            from press import camera,pass_by
            from render import Sky
            at=pass_by(t,self.bike,self.bird)
            sky=Sky(sun=(-.22,.73,.79),horizon='fbd29f',skyTop='19191e',shadowColor='8a8084',
                    air='aba798',haze='1b2936',rayColor='ffdfac',fog=.0,ink=.62,glow=.13,hatch=0.,power=.0,
                    flare=0.,cloudiness=0.,heat=0.,grain=.25)
            state=State(t,camera(t),sky,at,vec(0,-10,0),25,age=t-BY_ID[25].begin,timestamp=t,motion=t)
            if self.lettering:
                from titles import typography
                typography(state,self.w,self.h)
            return state
        from livery import articulate
        sourceTime=t-self.route.shift
        root,lamp=self.route.animate(self.bike,self.bird,t)
        self.world.tick(sourceTime)
        articulate(self.rig,era,root,t)
        sky=palette(era,sourceTime)
        shot=camera_at(t,self.route)
        state=State(sourceTime,shot,sky,root[:3,3],lamp,era,sea=self.world.sea,beacon=getattr(self.world,'beacon',None))
        state.age=t-self.route.start;state.timestamp=t
        state.motion=motion_time(sourceTime) if era==5 else sim_time(t)
        if hasattr(self.world,'arc'):
            state.ember=self.world.arc.at(sourceTime)
            state.brilliance=self.world.arc.weight(sourceTime)
        if self.lettering:
            from titles import typography
            typography(state,self.w,self.h)
        return state

    def frame(self,t,jitter=(0,0),read=True):
        gate=crossover(t)
        if gate is None:
            if chapter(t)==19:
                self.load(19)
                self.gpu.lag(self,t,[.028,.072,.142],jitter)
            state=self.state_at(t)
            return self.gpu.render(state,self.rig.transforms,read,jitter)
        for side,code in enumerate(gate[:2]):
            if code==19:
                self.load(19)
                self.gpu.lag(self,t,[.028,.072,.142],jitter)
            state=self.state_at(t,code)
            self.gpu.render(state,self.rig.transforms,False,jitter,targetPanel=side)
        p=state.lamp if gate[1]==6 else self.route.sample(self.route.distance(t))
        return self.gpu.cross(gate,project(self.gpu.matrix,p),read)

def proof(movie,times,prefix,cols=3,cell=532):
    rows=(len(times)+cols-1)//cols
    size=round(cell/2.4)
    poster=Image.new('RGB',(cols*cell,rows*(size+19)),'#16252b')
    draw=ImageDraw.Draw(poster)
    from titles import font as make_font
    font=make_font('consola.ttf',13)
    for i,t in enumerate(times):
        frame=movie.frame(t)
        image=Image.fromarray(frame).convert('RGB')
        image.save(TEMP/(prefix+'-%06.2f.jpg'%t),quality=96,subsampling=0)
        x=i%cols*cell; y=i//cols*(size+19)
        poster.paste(image.resize((cell,size),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+8,y+size+1),'%06.2f    %02d'%(t,BY_ID[chapter(t)].ordinal),font=font,fill='#ebcf9b')
        if movie.gpu.ctx.error!='GL_NO_ERROR':raise ValueError('OpenGL error')
    poster.save(TEMP/(prefix+'.jpg'),quality=94)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--times',nargs='+',type=float)
    arg.add_argument('--width',type=int,default=1200)
    arg.add_argument('--prefix',default='test')
    arg.add_argument('--samples',type=int,default=4)
    arg.add_argument('--cell',type=int,default=520)
    arg.add_argument('--cols',type=int,default=3)
    arg.add_argument('--title',action='store_true')
    arg.add_argument('--bench',type=int,default=0)
    args=arg.parse_args()
    film=Movie(args.width,args.samples,lettering=args.title)
    proof(film,args.times,args.prefix,args.cols,args.cell)
    if args.bench:
        t0=clock.perf_counter()
        for n in range(args.bench):film.frame(args.times[-1]+n/120)
        print('fps',round(args.bench/(clock.perf_counter()-t0),2))
