"""Build the local player with chapter stills, poster and a music-only alternate."""
from pathlib import Path
import base64
import subprocess
from io import BytesIO
from PIL import Image
import json,sys
from time import perf_counter

from release import HERE, RELEASE, TEMP, MASTER, WEB, FF
from story import PARTS,PLATES,LENGTH

def b64(value):
    return base64.b64encode(value).decode('ASCII')

def frame(path,t):
    jpg=subprocess.check_output(FF+['-ss',str(t),'-threads','6','-i',str(path),'-map','0:v:0','-frames:v','1','-vf',
        'crop=iw:iw/2.4,scale=480:200:flags=lanczos','-pix_fmt','yuvj444p','-q:v','2','-c:v','mjpeg','-f','image2pipe','pipe:1'])
    if not jpg.startswith(b'\xff\xd8'):raise ValueError('invalid thumbnail')
    return b64(jpg)

def author(src,dest):
    chapters=[]
    start=perf_counter()
    # The gate gallery uses the actual mixed frame. The last two entries
    # are an exposed mural and the gallery pullback rather than travelling gates.
    for index,part in enumerate(PARTS):
        show=round(({6:144.246,9:264.56,25:270.12}.get(part.id,part.begin))*60)/60.
        transition=frame(src,max(0.,show-.000042)) if index else ''
        sample={0:13.01,15:104.77,19:176.53,23:210.39}.get(part.id,part.picked)
        chapters.append(dict(name=part.title,time=part.begin,ordinal=part.ordinal,date=part.date,
                             en=part.en,frame=frame(src,round(60*sample)/60-.000042),cross=transition,still=show))
        elapsed=perf_counter()-start
        count=2*index+1
        print(f'{count}/{2*len(PARTS)-1} frames | {elapsed:.3f} s | {count/elapsed:.2f} fps',flush=True)
    assert len(chapters)==len(PARTS) and sum(1 for c in chapters if c['ordinal'])==len(PLATES)==20
    poster=Image.open(RELEASE/'归潮公路·画中游-海报.jpg').convert('RGB')
    poster.thumbnail((2400,1000),Image.Resampling.LANCZOS)
    data=BytesIO()
    poster.save(data,'JPEG',quality=94,subsampling=0,optimize=True)
    template=(HERE/'room.html').read_text(encoding='utf-8')
    content=(template.replace('@@FILM@@',src.name)
            .replace('@@POSTER@@',b64(data.getvalue())).replace('@@DURATION@@',str(LENGTH))
            .replace('@@END@@',f'{round(LENGTH)//60:02d}:{round(LENGTH)%60:02d}')
            .replace('@@MUSIC@@',b64((TEMP/'mix'/'score.m4a').read_bytes()))
            .replace('@@SCENES@@',json.dumps(chapters,ensure_ascii=False)+';')
            .replace('/* PLAYER */',(HERE/'room.js').read_text(encoding='utf-8')))
    dest.write_text(content,encoding='utf-8')
    print('Built local screening room',dest.name,'·',len(chapters),'chapters ·',dest.stat().st_size,'bytes')

if __name__=='__main__':
    if '--test' in sys.argv:author(TEMP/'work-sound.mp4',TEMP/'room-test.html')
    else:author(MASTER,WEB)
