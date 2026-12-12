"""Render a deterministic shutter sample sequence into a ten-bit Scope master."""
import argparse
import subprocess
from pathlib import Path
from time import perf_counter
from math import ceil
import numpy as np
from movie import Movie,TEMP,LENGTH,shotStarts
from render import source,gl

def seq(n,base):
    total=0;f=1/base
    while n:
        total+=(n%base)*f
        n=n//base;f/=base
    return total

class Shutter:
    def __init__(self,film,count,fps,angle):
        self.film=film;self.fps=fps
        gpu=film.gpu;ctx=gpu.ctx
        self.size=gpu.size
        self.width,self.height=self.size
        self.shader=ctx.compute_shader(source('resolve.comp'))
        self.out=ctx.buffer(reserve=self.width*self.height*3)
        self.out.bind_to_storage_buffer(3)
        self.exposure=ctx.texture(gpu.size,4,dtype='f2')
        self.exposure.bind_to_image(0,read=True,write=True)
        gpu.screen.color_attachments[0].bind_to_image(1,read=True,write=False)
        self.shader['dims'].value=self.size
        self.count=count
        coords=np.array([[seq(i+1,2),seq(i+1,3)] for i in range(count)])
        self.offsets=(coords-coords.mean(0))*.85
        self.times=((np.arange(count)+.5)/count-.5)*angle/(360.*fps)
        self.weights=np.ones(count)/count
        self.cuts=np.array([0,round(172.8*fps)]+[round((199.2+j*.3)*fps) for j in range(5)]+[round(LENGTH*fps)])

    def frame(self,index):
        t=index/self.fps
        # A shutter is never allowed to reach back through an edit.
        which=int(np.searchsorted(self.cuts,index,side='right')-1)
        lo,hi=self.cuts[which:which+2]/self.fps
        ctx=self.film.gpu.ctx
        for i in range(self.count):
            time=max(lo,min(t+self.times[i],hi-.00002))
            self.film.frame(time,self.offsets[i],read=False)
            self.shader['firstPass'].value=int(i==0)
            self.shader['lastPass'].value=int(i==self.count-1)
            self.shader['weight'].value=float(self.weights[i])
            ctx.memory_barrier()
            self.shader.run(ceil(self.width/32),ceil(self.height/16))
            ctx.memory_barrier()
        return self.out.read()

def encoder(width,height,fps,output,quality,cpu):
    args=['ffmpeg','-nostdin','-loglevel','error','-hide_banner','-y','-f','rawvideo',
          '-pixel_format','p010le','-video_size',f'{width}x{height}','-framerate',str(fps),'-i','pipe:0','-an']
    if cpu:
        args+=['-c:v','libx265','-preset','medium','-crf',str(quality),'-pix_fmt','yuv420p10le','-x265-params','log-level=error']
    else:
        args+=['-c:v','hevc_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq',str(quality),'-b:v','0',
               '-spatial-aq','1','-aq-strength','6','-temporal-aq','1','-rc-lookahead','32','-bf','4','-b_ref_mode','middle']
    args+=['-profile:v','main10','-g',str(2*fps),'-tag:v','hvc1','-color_primaries','bt709','-color_trc','bt709',
           '-colorspace','bt709','-color_range','tv','-movflags','+faststart',str(output)]
    return subprocess.Popen(args,stdin=subprocess.PIPE,bufsize=width*height*6,
                            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))

def record(options):
    width=options.width;h=round(options.width/2.4)
    if h%2 or width%2:raise ValueError('A 4:2:0 negative must have even dimensions')
    first=round(options.start*options.fps);stop=round(options.end*options.fps)
    if not 0<=first<stop<=round(LENGTH*options.fps):raise ValueError('Frame range outside cut')
    output=TEMP/(options.name+'.mp4')
    part=TEMP/(options.name+'.unfinished.mp4')
    movie=Movie(width,options.msaa,1,True,True)
    shutter=Shutter(movie,options.samples,options.fps,options.angle)
    job=encoder(width,h,options.fps,part,options.cq,options.cpu)
    total=stop-first
    checkpoints={1,5,15,30,60,90,total}
    checkpoints.update(round(total*i/100) for i in range(1,101))
    checkpoints.update(round(total*i/5) for i in range(1,6))
    print(f'Rolling {width}x{h} {options.fps} fps · {total} frames · {options.samples} shutter samples',flush=True)
    t0=perf_counter()
    try:
        for frame in range(first,stop):
            packed=shutter.frame(frame)
            job.stdin.write(packed)
            done=frame-first+1
            if done in checkpoints:
                elapsed=perf_counter()-t0
                print(f'{done}/{total} frames | {elapsed:.3f} s | {done/elapsed:.2f} fps | ETA {round(elapsed*(total-done)/done)} s',flush=True)
        job.stdin.close()
        if job.wait()!=0:raise RuntimeError('encoder failed')
        if movie.gpu.ctx.error!='GL_NO_ERROR':raise ValueError('GPU reported an error')
        part.replace(output)
    finally:
        if job.poll() is None:job.kill();job.wait()
    print('Printed',output,'in',round(perf_counter()-t0,2),'seconds',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--fps',type=int,default=60)
    p.add_argument('--start',type=float,default=0.)
    p.add_argument('--end',type=float,default=LENGTH)
    p.add_argument('--name',default='negative')
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--angle',type=float,default=184.)
    p.add_argument('--msaa',type=int,default=4)
    p.add_argument('--cq',type=float,default=15.)
    p.add_argument('--cpu',action='store_true')
    record(p.parse_args())
