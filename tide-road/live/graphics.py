"""Non-video resources used as textures inside the film: type, interface art, the
physical gallery, the closing mural and the seeded surface noise field."""
from bake import *
from PIL import Image,ImageDraw
from titles import page,font
from interfaces import art

def write_texture(name,arr,alpha=False,mip=False):
    src=np.asarray(arr,dtype=np.uint8)
    h,w,c=src.shape
    if alpha:
        box=Image.fromarray(src[:,:,3]).getbbox()
        if not box:raise ValueError(name)
        left,top,right,bottom=box
        left=max(left-2,0);top=max(top-2,0)
        crop=src[top:min(h,bottom+2),left:min(w,right+2)]
    else:crop=src;top=left=0
    with (DATA/(name+'.tex')).open('wb') as f:
        put(f,w,h,c,int(mip),left,top,crop.shape[1],crop.shape[0])
        emit(f,crop,'u1')

def textures():
    keys=list(range(5))+[100+p.id for p in PLATES]
    start=perf_counter()
    for i,key in enumerate(keys):
        write_texture('label'+str(key),page(WIDTH,HEIGHT,key),True)
        step=perf_counter()-start
        print(f'{i+1}/{len(keys)} frames | {step:.3f} s | {(i+1)/step:.2f} fps',flush=True)
    for k in (20,21,23,24):write_texture('panel'+str(k),art(WIDTH,HEIGHT,k),True)
    name=Image.new('RGB',(1248,302),'#ffecca')
    d=ImageDraw.Draw(name)
    d.rectangle((11,10,1236,290),outline='#9e7741',width=7)
    d.text((624,145),'鹈鹕（本人）',font=font('STZHONGS.TTF',171),fill='#211a17',anchor='mm',stroke_width=3)
    for j,item in enumerate([TEMP/'plates.png',TEMP/'last-rock.png',name]):
        a=Image.open(item).convert('RGB') if isinstance(item,Path) else item
        write_texture('press'+str(j),a,mip=True)
    write_texture('noise',np.random.default_rng(37391).integers(0,256,(256,256,3),dtype=np.uint8))
    audio=TEMP/'mix'/'tide.wav'
    for name,opts in [('sound.m4a',['-c:a','aac','-b:a','320k','-movflags','+faststart']),
                      ('sound.pcm',['-c:a','pcm_s16le','-f','s16le'])]:
        subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(audio),'-map','0:a','-ar','48000','-ac','2',*opts,str(DATA/name)],check=True)
    assert (DATA/'sound.pcm').stat().st_size==FRAMES*800*4
    print('Artwork and 48 kHz score ready')
if __name__=='__main__':textures()
