"""Deferred colour/line rendering for the Tide Road. Uses a native OpenGL context."""
from pathlib import Path
from math import radians,tan
from dataclasses import dataclass,field
import time as clock
import numpy as np
import moderngl as gl
from PIL import Image
from geometry import *

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
TEMP=BASE/'codex_tmp'/'atlas63'
TEMP.mkdir(exist_ok=True,parents=True)

def source(name):
    text=(HERE/name).read_text(encoding='utf8')
    import re
    return re.sub(r'#include (\w+)',lambda match:(HERE/(match.group(1)+'.glsl')).read_text(encoding='utf8'),text)

def bind(p,key,value):
    if key not in p:return
    if isinstance(value,np.ndarray):
        if value.ndim==2:
            p[key].write(value.T.astype(F).tobytes());return
        value=tuple(value)
    if isinstance(value,str):value=tuple(color(value))
    p[key].value=value

@dataclass
class Shot:
    eye: np.ndarray
    look: np.ndarray
    fov: float = 31.
    roll: float = 0.
    focus: float = 0.
    lens: float = 1.5
    shift: tuple = (0.,0.)

@dataclass
class Sky:
    sun: tuple=(.39,.62,-.67)
    skyTop: str='246899'
    horizon: str='ffdda1'
    haze: str='cfb99e'
    shadowColor: str='8a91b0'
    rayColor: str='ffdfad'
    air: str='bac3d8'
    cloudBase: str='ba998e'
    cloudLight: str='ffe7be'
    deepWater: str='1b627c'
    shoalWater: str='44a8ad'
    outline: str='211e29'
    grade: str='ffffff'
    cloudiness: float=.56
    fog: float=.016
    heat: float=1.
    sunRadius: float=.056
    roughness: float=.6
    wind: float=.35
    stars: float=0.
    ink: float=1.
    hatch: float=.35
    halfTone: float=0.
    flare: float=1.
    power: float=1.
    exposure: float=.0
    glow: float=.30
    grain: float=.7
    lightning: float=0.
    skyTint: float=0.

@dataclass
class State:
    t: float
    camera: Shot
    sky: Sky
    hero: np.ndarray
    lamp: np.ndarray
    era: int=1
    fade: float=1.
    sea: float|None=None
    caption: object=None
    opacity: float=1.
    beacon: object=None
    motion: float=0.
    ember: object=field(default_factory=lambda:vec(0.,-50.,0.))
    brilliance: float=0.
    age: float=0.
    timestamp: float=0.

def project(m,w):
    a=m@np.append(w,1.)
    return float(.5+.5*a[0]/a[3]),float(.5+.5*a[1]/a[3]),float(a[3])

class Batch:
    def __init__(self,ctx,mesh,shader,shadow):
        verts,faces=mesh.pack()
        self.count=len(faces)
        self.vbo=ctx.buffer(np.ascontiguousarray(verts,dtype=F))
        self.ibo=ctx.buffer(np.ascontiguousarray(faces,dtype=np.uint32))
        self.art=self.make(ctx,shader)
        self.shadow=self.make(ctx,shadow) if shadow else None
    def make(self,ctx,p):
        attrs=[];fmt=[]
        for key,size in [('ipos',3),('inor',3),('tint',3),('meta',3),('uv',2)]:
            if key in p:attrs.append(key);fmt.append(str(size)+'f')
            else:fmt.append(str(4*size)+'x')
        return ctx.vertex_array(p,[(self.vbo,' '.join(fmt),*attrs)],self.ibo)
    def release(self):
        self.art.release()
        if hasattr(self,'trace'):self.trace.release()
        if self.shadow:self.shadow.release()
        self.vbo.release();self.ibo.release()

class Renderer:
    def __init__(self,width,height,samples=2,quality=1):
        self.ctx=ctx=gl.create_standalone_context(require=430)
        self.w,self.h=width,height
        self.quality=quality
        self.size=(width,height)
        self.ratio=width/height
        self.samples=samples if samples>1 else 0
        self.programs={}
        self.fs={}
        for name in ['light','shadow','sky','sea','bloom','air','composite','gate','trail']:
            full=name in ('sky','bloom','air','composite','gate')
            vs=source('quad.vert' if full else 'light.vert')
            shader=ctx.program(vertex_shader=vs,fragment_shader=source(name+'.frag'))
            self.programs[name]=shader
            if full:self.fs[name]=ctx.vertex_array(shader,[])
        self.bones=ctx.buffer(reserve=64*8192)
        self.bones.bind_to_storage_buffer(1)
        rng=np.random.default_rng(37391)
        self.noise=ctx.texture((256,256),3,data=rng.integers(0,256,(256,256,3),dtype=np.uint8))
        self.noise.filter=(gl.LINEAR,gl.LINEAR)
        self.depthMaps=[]
        for sz in [4096 if quality>=1 else 2048,3072 if quality>=1 else 1536]:
            d=ctx.depth_texture((sz,sz))
            d.compare_func='<='
            d.repeat_x=False;d.repeat_y=False
            d.filter=(gl.LINEAR,gl.LINEAR)
            self.depthMaps.append(ctx.framebuffer(depth_attachment=d))
        def ctex(size,dtype='f2'):
            a=ctx.texture(size,4,dtype=dtype);a.filter=(gl.LINEAR,gl.LINEAR)
            a.repeat_x=False;a.repeat_y=False
            return a
        self.back=ctx.framebuffer([ctex(self.size),ctex(self.size)],ctx.depth_renderbuffer(self.size))
        self.geometry=self.back
        if self.samples:
            self.geometry=ctx.framebuffer([ctx.renderbuffer(self.size,4,samples=self.samples,dtype='f2') for _ in range(2)],
                       ctx.depth_renderbuffer(self.size,samples=self.samples))
        small=(max(1,width//2),max(1,height//2))
        self.reflected=ctx.framebuffer([ctex(small)],ctx.depth_renderbuffer(small))
        self.bloom=[ctx.framebuffer([ctex((max(1,width//4),max(1,height//4)))]) for _ in range(2)]
        self.rays=ctx.framebuffer([ctex((max(1,width//3),max(1,height//3)))])
        self.screen=ctx.framebuffer([ctex(self.size,'f2')])
        self.traces=[ctx.framebuffer([ctx.texture(self.size,1,dtype='f1')]) for i in range(3)]
        self.panels=[ctx.framebuffer([ctex(self.size,'f2')]) for _ in range(2)]
        self.matrix=None
        self.type=ctex(self.size,'f1')
        self.bezels=[ctex(self.size,'f1') for _ in range(2)]
        self.hudEras=[None,None]
        self.lastType=None
        self.groups={}
        self.timer=[]
        self.profile=ctx.info['GL_RENDERER']
        self.transparent=None

    def add(self,key,mesh,shadow=True,reflect=True,kind='light'):
        if key in self.groups:self.groups[key][0].release()
        group=Batch(self.ctx,mesh,self.programs[kind],self.programs['shadow'] if shadow else None)
        self.groups[key]=(group,reflect,kind)

    def clear(self,keep=()):
        for k in list(self.groups):
            if k not in keep:self.groups.pop(k)[0].release()

    def render(self,state,bones,read=True,jitter=(0.,0.),targetPanel=None):
        ctx=self.ctx;camera=state.camera
        eye=vec(*camera.eye);at=vec(*camera.look)
        sky=state.sky;sun=norm(sky.sun)
        self.bones.write(np.ascontiguousarray(np.array(bones,dtype=F).transpose(0,2,1)))
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func='<='
        p=self.programs
        fov=radians(camera.fov)
        proj=perspective(fov,self.ratio)
        proj[0,2]+=camera.shift[0]+jitter[0]*2/self.w
        proj[1,2]+=camera.shift[1]+jitter[1]*2/self.h
        vp=proj@look(eye,at,camera.roll)
        self.matrix=vp
        # Snap the directional shadow projections to texel centres during tracks.
        matrices=[]
        for index,side in enumerate([128.,10.5]):
            center=state.hero+vec(0.,.83,0.)
            depth=self.depthMaps[index]
            view=look(center+sun*200,center)
            scale=depth.width/side
            view[:2,3]=np.round(view[:2,3]*scale)/scale
            m=ortho(side,.1,420.)@view
            matrices.append(m)
            bind(p['shadow'],'VP',m)
            bind(p['shadow'],'time',state.t);bind(p['shadow'],'gale',sky.wind)
            bind(p['shadow'],'motion',state.motion)
            bind(p['shadow'],'hero',state.hero);bind(p['shadow'],'era',state.era)
            bind(p['shadow'],'age',state.age)
            depth.use();depth.clear(depth=1.)
            for key,(group,reflect,kind) in self.groups.items():
                if group.shadow and (index==0 or key not in ('horizon','slope','distant')):
                    group.shadow.render()
        self.depthMaps[0].depth_attachment.use(0)
        self.depthMaps[1].depth_attachment.use(1)
        self.noise.use(2)
        default=dict(shadowFar=0,shadowClose=1,noiseTex=2,solarMatrix=matrices[0],nearMatrix=matrices[1],sun=sun,
                     motion=state.motion,ember=state.ember,brilliance=state.brilliance,age=state.age,filmTime=state.timestamp,
                     hero=state.hero,lantern=state.lamp,lightPower=sky.power,era=state.era,
                     time=state.t,gale=sky.wind,skyTop=sky.skyTop,horizon=sky.horizon,haze=sky.haze,
                     shadowColor=sky.shadowColor,cloudBase=sky.cloudBase,cloudLight=sky.cloudLight,
                     air=sky.air,rayColor=sky.rayColor,roughness=sky.roughness,cloudiness=sky.cloudiness,
                     heat=sky.heat,fog=sky.fog,stars=sky.stars,sunRadius=sky.sunRadius,lightning=sky.lightning,
                     deepWater=sky.deepWater,shoalWater=sky.shoalWater)
        for prog in [p['light'],p['sea'],p['sky'],p['air']]:
            for k,v in default.items():bind(prog,k,v)
        if state.era==25:
            from press import bind_prints
            bind_prints(self)
        def solids(target,matrix,location,reflected=False):
            target.use();target.clear(.48,.53,.56,0.,depth=1.)
            ctx.disable(gl.DEPTH_TEST)
            bind(p['sky'],'eye',location);bind(p['sky'],'iVP',np.linalg.inv(matrix))
            self.fs['sky'].render(vertices=3)
            ctx.enable(gl.DEPTH_TEST)
            bind(p['light'],'eye',location);bind(p['light'],'VP',matrix)
            bind(p['light'],'clipHeight',state.sea+.005 if reflected else -5000.)
            for group,refl,kind in self.groups.values():
                if kind=='light' and (refl or not reflected):group.art.render()
        reflectedVP=vp
        if state.sea is not None:
            height=state.sea
            mirror=I.copy();mirror[1,1]=-1.;mirror[1,3]=2*height
            reflectedVP=vp@mirror
            reflectedEye=eye.copy();reflectedEye[1]=2*height-eye[1]
            solids(self.reflected,reflectedVP,reflectedEye,True)
        solids(self.geometry,vp,eye)
        if state.sea is not None:
            self.reflected.color_attachments[0].use(3)
            water=p['sea']
            for k,v in dict(VP=vp,reflectionVP=reflectedVP,mirrored=3,eye=eye,seaLevel=state.sea,hasReflection=1.).items():bind(water,k,v)
            for group,_,kind in self.groups.values():
                if kind=='sea':group.art.render()
        ctx.disable(gl.DEPTH_TEST)
        if self.samples:
            ctx.copy_framebuffer(self.back,self.geometry)
        for i,(dx,dy) in enumerate([(1.,1.),(5.6,0.),(0.,5.6),(13.,0.),(0.,13.)]):
            target=self.bloom[i%2]
            src=self.back if i==0 else self.bloom[1-i%2]
            target.use()
            src.color_attachments[0].use(4)
            bind(p['bloom'],'src',4);bind(p['bloom'],'stepUV',(dx/self.w,dy/self.h))
            bind(p['bloom'],'passNo',i);bind(p['bloom'],'strength',sky.glow)
            self.fs['bloom'].render(vertices=3)
        self.rays.use()
        self.back.color_attachments[1].use(5)
        for name,value in dict(eye=eye,iVP=np.linalg.inv(vp),normalZ=5,
                beaconPoint=state.beacon if state.beacon is not None else (0.,-300.,0.)).items():
            bind(p['air'],name,value)
        self.fs['air'].render(vertices=3)
        (self.screen if targetPanel is None else self.panels[targetPanel]).use()
        self.rays.color_attachments[0].use(8)
        self.back.color_attachments[0].use(4)
        self.back.color_attachments[1].use(5)
        target.color_attachments[0].use(6)
        self.type.use(7)
        if state.era in (20,21,23,24):
            iid=state.era%2
            if state.era!=self.hudEras[iid]:
                from interfaces import art
                self.bezels[iid].write(art(self.w,self.h,state.era).tobytes())
                self.hudEras[iid]=state.era
            self.bezels[iid].use(10)
            bind(p['composite'],'bezel',10)
        if state.caption is not None and state.caption is not self.lastType:
            self.lastType=state.caption
            self.type.write(np.ascontiguousarray(state.caption))
        uniforms=dict(beauty=4,normalZ=5,glow=6,grain=2,type=7,resolution=self.size,outline=sky.outline,grade=sky.grade,ink=sky.ink,
                      age=state.age,filmTime=state.timestamp,
                      shafts=8,motion=state.motion,emberScreen=project(vp,state.ember),brilliance=state.brilliance,lightning=sky.lightning,
                      exposure=sky.exposure,fade=state.fade,hatch=sky.hatch,halfTone=sky.halfTone,grainAmt=sky.grain,
                      time=state.t,focus=camera.focus or float(np.linalg.norm(at-eye)),lens=camera.lens,
                      sunScreen=project(vp,eye+sun*120),lampScreen=project(vp,state.lamp),lampPower=sky.power,
                      flare=sky.flare,overlay=state.opacity if state.caption is not None else 0.)
        for k,v in uniforms.items():bind(p['composite'],k,v)
        bind(p['composite'],'era',state.era)
        bind(p['composite'],'beacon',project(vp,state.beacon) if state.beacon is not None else (0.,0.,-1.))
        self.fs['composite'].render(vertices=3)
        if read:return self.read()

    def cross(self,transition,anchor,read):
        first,second,q=transition
        self.screen.use()
        p=self.programs['gate']
        self.panels[0].color_attachments[0].use(0);self.panels[1].color_attachments[0].use(1)
        self.noise.use(2)
        for k,v in dict(leftScene=0,rightScene=1,noiseTex=2,nextEra=second,prevEra=first,q=float(q),
                       anchor=tuple(anchor[:2]),resolution=self.size).items():bind(p,k,v)
        self.fs['gate'].render(vertices=3)
        if read:return self.read()

    def lag(self,movie,t,seconds,jitter):
        # Redraw previous silhouettes into independent single-channel phosphor
        # plates. A seek therefore produces the very same afterglow.
        self.ctx.disable(gl.DEPTH_TEST)
        prog=self.programs['trail']
        b=self.groups['hero'][0]
        if not hasattr(b,'trace'):b.trace=b.make(self.ctx,prog)
        rail=movie.route
        current=rail.sample(rail.distance(t))
        for j,lag in enumerate(seconds):
            stamp=t-lag
            s=movie.state_at(stamp,19)
            self.bones.write(np.ascontiguousarray(np.array(movie.rig.transforms,dtype=F).transpose(0,2,1)))
            cam=s.camera
            shift_=.291*(current-rail.sample(rail.distance(stamp)))
            pr=perspective(radians(cam.fov),self.ratio)
            pr[0,2]+=jitter[0]*2/self.w;pr[1,2]+=jitter[1]*2/self.h
            mat=pr@look(cam.eye+shift_,cam.look+shift_,cam.roll)
            for key,value in dict(VP=mat,time=s.t,age=s.age,gale=.0,hero=s.hero,motion=s.motion,era=19).items():bind(prog,key,value)
            dest=self.traces[j]
            dest.use();dest.clear()
            b.trace.render()
            if 4.8<=s.age<5.4:
                es=self.groups['effects'][0]
                if not hasattr(es,'trace'):es.trace=es.make(self.ctx,prog)
                es.trace.render()
            dest.color_attachments[0].use(11+j)
            bind(self.programs['composite'],'trail'+str(j),11+j)

    def read(self):
        data=self.screen.read(components=4,alignment=1)
        return np.frombuffer(data,dtype=np.uint8).reshape(self.h,self.w,4)[::-1]

    def save(self,path):
        image=Image.fromarray(self.read()).convert('RGB')
        image.save(path,quality=96)

if __name__=='__main__':
    renderer=Renderer(1440,600,4)
    print(renderer.profile,flush=True)
    trial=Mesh()
    trial.box([0,-.1,0],[10,.2,3],'c89969',ROAD)
    for i in range(5):
        trial.ball([i-2,.41,0],.4,['fbf5cc','146576','fb782a','b7301f','242847'][i],i,seg=36)
    renderer.add('study',trial)
    sea=Mesh();sea.box([0,-.87,0],[1800,.05,1800],'09a',WATER)
    renderer.add('sea',sea,False,False,'sea')
    for i in range(5):
        then=clock.perf_counter()
        renderer.render(State(1.,Shot(vec(-.7,1.,4.2),vec(0,.56,0)),Sky(),vec(0,0,0),vec(3.,2.,3.),sea=-.845),[I])
        print(round(clock.perf_counter()-then,3),renderer.ctx.error)
    renderer.save(TEMP/'study.jpg')
