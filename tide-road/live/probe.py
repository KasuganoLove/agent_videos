"""Tests for the actual loaded native player. No video input or media decoding."""
from engine import *
from pathlib import Path
from time import perf_counter as clock
import hashlib,json
from PIL import Image
def run(p,folder,entire):
    folder=folder.resolve()
    assert folder.name=='live63' and folder.parent.name=='codex_tmp'
    base=folder/'reference'
    frames=list(range(FRAMES)) if entire else json.loads((base/'index.json').read_text(encoding='utf8'))
    manifest=(folder/'negative.sha256').read_bytes() if entire else None
    if entire:assert len(manifest)==FRAMES*32
    label=('packed' if FROZEN else 'source')+('-reel' if entire else '-player')
    info={'gpu':p.ctx.info['GL_RENDERER'],'n':0,'different':[],'pose':[],'deck':len(p.scene.shelf),'load':clock()-p.started,
          'snapshots':{},'contexts':list(p.ctx.version_code.to_bytes(2,'little'))}
    total=len(frames);begin=clock()
    checkpoints={1,12,25,60,120,165,250,*(round(total*j/200) for j in range(1,201))}
    def dump(name):
        p.paint()
        p.paint()
        w,h=glfw.get_framebuffer_size(p.win)
        ogl=ctypes.WinDLL('opengl32')
        buf=ctypes.create_string_buffer(w*h*4)
        ogl.glReadBuffer(0x0405)
        ogl.glReadPixels(0,0,w,h,0x1908,0x1401,ctypes.byref(buf))
        im=Image.frombytes('RGBA',(w,h),buf.raw).convert('RGB')
        im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        im.save(folder/f'{label}-{name}.jpg',quality=95,subsampling=0)
    if not entire:dump('first')
    p.cover=False
    for j,f in enumerate(frames):
        p.frame=f
        t=clock()
        data=p.bench.frame_bytes(f)
        elapsed=clock()-t
        if entire:
            ok=hashlib.sha256(data).digest()==manifest[f*32:f*32+32]
        else:
            original=(base/f'raw-{f}.p010').read_bytes()
            ok=data==original
            info['pose'].append([f,round(elapsed*1000,2),ok])
        if not ok:info['different'].append(f)
        info['n']=j+1
        if not entire and f in [1807,3150,3871,10368,12368,13276,16302,16714]:dump(str(f))
        if j+1 in checkpoints:
            glfw.poll_events()
            status=p.ctx.error
            assert status=='GL_NO_ERROR',status
            dt=clock()-begin
            print(f'{j+1}/{total} frames | {dt:.3f} s | {(j+1)/dt:.3f} fps',flush=True)
    if not entire:
        p.frame=3871
        p.bench.expose(p.frame);a=p.bench.out.read()
        p.scene.spin=(-.74,.236,1.)
        p.bench.expose(p.frame);b=p.bench.out.read();dump('angle')
        p.scene.hidden=True
        p.bench.expose(p.frame);c=p.bench.out.read();dump('noactor')
        p.normal()
        p.bench.expose(p.frame);d=p.bench.out.read()
        assert a!=b and b!=c and a==d
        p.help=True;dump('help');p.help=False
        p.select(1);assert p.mode==1
        p.goto(10368);p.key(p.win,glfw.KEY_COMMA,0,glfw.PRESS,0);assert p.frame==10367
        p.next(1);assert p.frame==10368
        p.select(0)
        p.goto(0,True)
        while p.frame<90:
            p.advance();glfw.poll_events()
            if clock()-begin>160:raise RuntimeError('Playback stalled')
        p.pause()
        info['controls']=True
    info['elapsed']=clock()-begin
    print('Compared',info['n'],'different',len(info['different']),'seconds',round(info['elapsed'],3),'loading',round(info['load'],3),flush=True)
    (folder/(label+'.json')).write_text(json.dumps(info,indent=1),encoding='utf8')
    if info['different']:raise AssertionError(str(info['different'][:8]))
