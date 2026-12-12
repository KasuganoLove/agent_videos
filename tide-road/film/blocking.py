"""Screen-space visibility test for every travelling shot.

The rider is drawn twice at the actual camera transform. A second depth pass
measures how much is hidden by buildings, rails or other moving scenery.
"""
import json
from movie import *
from render import source,bind,perspective,look,gl
from math import radians

MASK='''#version 430
uniform float show;
in vec3 rest;
flat in int kind;
out vec4 mask;
void main(){
    mask=vec4(show,show*float(rest.y>1.715&&kind!=5),show*float(rest.y<.724&&rest.y>-.04),1.);
}
'''
def measure(movie,era,n,progress=None):
    movie.load(era)
    rnd=movie.gpu;ctx=rnd.ctx
    fbo=ctx.simple_framebuffer(rnd.size,components=4)
    shader=ctx.program(vertex_shader=source('light.vert'),fragment_shader=MASK)
    arrays={k:b.make(ctx,shader) for k,(b,_,_) in rnd.groups.items() if k not in ('effects','magic')}
    result=[]
    start=BY_ID[era].begin
    tlist=np.arange(round(start*n),round(BY_ID[era].end*n))/n
    for t in tlist:
        state=movie.state_at(t)
        cam=state.camera
        vp=perspective(radians(cam.fov),rnd.ratio)@look(cam.eye,cam.look,cam.roll)
        matrices=np.ascontiguousarray(np.array(movie.rig.transforms,dtype=F).transpose(0,2,1))
        rnd.bones.write(matrices)
        ctx.enable_only(gl.DEPTH_TEST);ctx.depth_func='<='
        bind(shader,'time',float(t));bind(shader,'VP',vp);bind(shader,'gale',state.sky.wind);bind(shader,'hero',state.hero)
        bind(shader,'motion',state.motion);bind(shader,'era',int(era));bind(shader,'age',float(state.age))
        fbo.use();fbo.clear();bind(shader,'show',1.)
        arrays['hero'].render()
        before=np.frombuffer(fbo.read(components=4),dtype=np.uint8).reshape(-1,4)
        bind(shader,'show',.0)
        for k,a in arrays.items():
            if k!='hero':a.render()
        after=np.frombuffer(fbo.read(components=4),dtype=np.uint8).reshape(-1,4)
        h=rnd.h;w=rnd.w
        full=(before[:,:3]>126).sum(0);seen=(after[:,:3]>126).sum(0)
        ratios=np.divide(seen,np.maximum(1,full))
        bins=np.nonzero(before[:,1].reshape(h,w))
        edge=0.
        if bins[0].size>0:
            edge=min(bins[0].min(),h-1-bins[0].max())/h
        result.append([round(float(t),5),int(era),*map(int,full),*[round(float(x),4) for x in ratios],round(edge,4)])
        if progress:progress(len(result))
    for a in arrays.values():a.release()
    shader.release();fbo.release()
    return result

def assess(data):
    for shot in sorted(set(row[1] for row in data)):
        table=np.array([row for row in data if row[1]==shot])
        visibility,head=table[:,5],table[:,6]
        coverage=table[:,2]/(480*200)
        problems=table[(visibility<.72)&(table[:,2]>0)]
        notice=','.join(f'{row[0]:.1f}' for row in problems[:8])
        if np.any(coverage<.0001):notice+=' empty'
        print(f'{shot:>2} · {table[0,0]:6.2f}  coverage {np.mean(coverage)*100:4.1f}% min vis {np.min(visibility)*100:3.0f}% head {np.mean(head)*100:3.0f}%  {notice}')

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--eras',nargs='+',type=int,default=ORDER[:-2])
    arg.add_argument('--rate',type=int,default=6)
    arg.add_argument('--label',default='visibility')
    opt=arg.parse_args()
    film=Movie(480,1,0,True)
    table=[]
    start=clock.perf_counter()
    total=sum(round(BY_ID[e].end*opt.rate)-round(BY_ID[e].begin*opt.rate) for e in opt.eras)
    milestones={1,15,60,150,300,480,600,780,960,*[round(total*i*.01) for i in range(1,101)]}
    def progress(n):
        done=len(table)+n
        if done in milestones:
            elapsed=clock.perf_counter()-start
            print(f'{done}/{total} frames | {elapsed:.3f} s | {done/elapsed:.2f} fps',flush=True)
    for era in opt.eras:
        rows=measure(film,era,opt.rate,progress)
        table.extend(rows)
        print(f'Era {era}: {len(table)}/{total} sampled, {clock.perf_counter()-start:.1f}s',flush=True)
    (TEMP/f'{opt.label}.json').write_text(json.dumps(table),encoding='utf8')
    print('Visibility report',TEMP/f'{opt.label}.json')
