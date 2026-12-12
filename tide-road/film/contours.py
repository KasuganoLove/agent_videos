"""A proof of registration using the actual era-dependent actor meshes.
Pale blue and coral expose changes in the silhouette. The shared area is dark.
"""
from blocking import *
from titles import font
from scipy.ndimage import binary_dilation

WIDTH=960
HEIGHT=400

def draw(movie,shade,fb,t,e):
    st=movie.state_at(t,e)
    cam=st.camera
    gpu=movie.gpu;ctx=gpu.ctx
    vp=perspective(radians(cam.fov),gpu.ratio)@look(cam.eye,cam.look,cam.roll)
    matrices=np.ascontiguousarray(np.array(movie.rig.transforms,dtype=F).transpose(0,2,1))
    gpu.bones.write(matrices)
    ctx.enable_only(gl.DEPTH_TEST);ctx.depth_func='<='
    for k,v in dict(VP=vp,time=st.t,motion=st.motion,gale=st.sky.wind,age=st.age,hero=st.hero,era=e,show=1.).items():
        bind(shade,k,v)
    layer=gpu.groups['hero'][0].make(ctx,shade)
    fb.use();fb.clear()
    layer.render()
    data=np.frombuffer(fb.read(components=4),dtype='uint8').reshape(HEIGHT,WIDTH,4)[::-1,:,0]
    layer.release()
    return data>127

def verify():
    before=clock.perf_counter()
    movie=Movie(WIDTH,1,0,True)
    ctx=movie.gpu.ctx
    fb=ctx.simple_framebuffer((WIDTH,HEIGHT),components=4)
    shade=ctx.program(vertex_shader=source('light.vert'),fragment_shader=MASK)
    stations=[(a,b) for a,b in zip(PARTS,PARTS[1:]) if b.id not in (9,25)]
    proof=Image.new('RGB',(4*450,6*216),'#0c181d')
    ink=ImageDraw.Draw(proof)
    face=font('msyh.ttc',15)
    reports=[]
    for n,(a,b) in enumerate(stations):
        ratios=[]
        for k in (-24,-12,0,12,24):
            t=b.begin+k/60.
            old=draw(movie,shade,fb,t,a.id)
            new=draw(movie,shade,fb,t,b.id)
            overlap=np.sum(old&new)
            ratio=2.*overlap/(max(1,old.sum()+new.sum()))
            ratios.append(round(float(ratio),5))
            if k==0:
                img=np.full((HEIGHT,WIDTH,3),(242,236,217),dtype='uint8')
                img[old]=[224,117,79]
                img[new]=[28,169,202]
                img[new&old]=[24,31,40]
                cell=Image.fromarray(img)
                x=n%4*450;y=n//4*216
                proof.paste(cell.resize((448,187),Image.Resampling.LANCZOS),(x,y))
                ink.text((x+13,y+200),a.title+'  →  '+b.title,font=face,fill='#f2d5a0',anchor='lm')
                ink.text((x+437,y+200),f'{b.begin:.1f} s',font=face,fill='#ccdada',anchor='rm')
            if b.id==19:
                # Triangles on separate roads are transformed at different
                # world origins. A subpixel difference can toggle isolated
                # samples on a spoke. Test the extent as well as the count.
                stray=(old&~binary_dilation(new))|(new&~binary_dilation(old))
                print('Relative frame',k,'area',int(old.sum()),'different',int((old^new).sum()),
                      'beyond one sample',int(stray.sum()),flush=True)
                assert ratio>.9998 and not stray.any(),'Unregistered silhouette at ignition'
        done=(n+1)*5;elapsed=clock.perf_counter()-before
        reports.append(dict(time=b.begin,previous=a.title,incoming=b.title,overlap=ratios))
        print(f'{done}/{len(stations)*5} frames | {elapsed:.3f} s | {done/elapsed:.3f} fps',flush=True)
    ink.multiline_text((1375,1135),'过框轮廓对照   /   23\n\n朱红为上一景，青色为下一景，重合部分为黑色。\n比较两套世界中相同时间、相同机位的角色投影。',font=face,spacing=9,fill='#f0d9ae')
    proof.save(TEMP/'contours.png',compress_level=3)
    (TEMP/'contours.json').write_text(json.dumps(reports,indent=2,ensure_ascii=False),encoding='utf8')
    print('Checked',len(stations),'gates, contour continuity at switch-on confirmed')
if __name__=='__main__':verify()
