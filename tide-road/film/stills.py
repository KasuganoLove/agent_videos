"""Archive the twenty paintings from the released negative in reading order."""
from io import BytesIO
from time import perf_counter
import subprocess
import sys
from PIL import Image,ImageDraw
from release import RELEASE,FF,MASTER,TEMP
from story import PLATES
from titles import font,track

GALLERY=RELEASE/'归潮公路·画中游-二十幕剧照.jpg'
def grab(source,t,w):
    f=round(t*60)
    stamp=(f-.004)/60
    h=round(w/2.4)
    buffer=subprocess.check_output(FF+['-threads','5','-ss',str(stamp),'-i',str(source),
        '-map','0:v:0','-frames:v','1','-vf',f'scale={w}:{h}:flags=lanczos:in_color_matrix=bt709',
        '-pix_fmt','rgb24','-c:v','rawvideo','-f','rawvideo','pipe:1'])
    return Image.frombytes('RGB',(w,h),buffer)
def gallery(source=MASTER,out=GALLERY):
    w,h=936,390
    col=4
    gap=30;mx=69;my=204
    stride=h+132
    width=w*col+(col-1)*gap+2*mx
    height=my+5*stride+36
    img=Image.new('RGB',(width,height),'#0f191d')
    d=ImageDraw.Draw(img)
    gold='#e3b37d';paper='#fff0d6';grey='#b3c5bf'
    d.text((mx-9,91),'归潮公路',font=font('STXINGKA.TTF',113),fill=paper,anchor='lm')
    d.rounded_rectangle((mx+477,41,mx+667,124),radius=8,fill='#993623')
    d.rounded_rectangle((mx+481,45,mx+663,120),radius=6,outline='#ffc78a',width=2)
    track(d,'画中游',(mx+571,82),font('STKAITI.TTF',48),4.,paper)
    track(d,'THE TIDE ROAD',(mx+974,97),font('timesbd.ttf',37),11.,gold)
    d.text((width-mx,89),'二 十 幕 剧 照',font=font('STZHONGS.TTF',56),fill=paper,anchor='rm')
    d.line((mx,168,width-mx,168),fill='#6a6854',width=2)
    start=perf_counter()
    for i,p in enumerate(PLATES):
        t={0:13.01,12:77.54,15:104.77,19:176.53,23:210.39}.get(p.id,p.picked)
        x=mx+(i%col)*(w+gap);y=my+(i//col)*stride
        f=round(t*60);frame=grab(source,t,w)
        img.paste(frame,(x,y))
        d.text((x+3,y+h+47),f'{p.ordinal:02d}',font=font('timesi.ttf',43),fill=gold,anchor='lm')
        d.text((x+76,y+h+46),p.title,font=font('STZHONGS.TTF',40),fill=paper,anchor='lm')
        stamp=f'{f//3600:02d}:{f//60%60:02d}.{round((f%60)/.6):02d}'
        d.text((x+w-3,y+h+46),stamp,font=font('consola.ttf',29),fill=grey,anchor='rm')
        d.text((x+76,y+h+90),p.en,font=font('timesi.ttf',32),fill=grey,anchor='lm')
        d.text((x+w-3,y+h+91),p.date,font=font('STZHONGS.TTF',26),fill=grey,anchor='rm')
        elapsed=perf_counter()-start
        print(f'{i+1}/20 frames | {elapsed:.3f} s | {(i+1)/elapsed:.2f} fps',flush=True)
    img.save(out,quality=96,subsampling=0,optimize=True)
    img.resize((1632,round(1632*height/width)),Image.Resampling.LANCZOS).save(TEMP/'twenty-preview.jpg',quality=95,subsampling=0)
    print('Finished gallery',img.size,flush=True)
if __name__=='__main__':
    if '--test' in sys.argv:gallery(TEMP/'work-sound.mp4',TEMP/'gallery-prototype.jpg')
    else:gallery()
