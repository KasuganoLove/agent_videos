"""Optical titles and the opening's two lines on a single 2.40:1 negative."""
import os
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from geometry import ease
from story import BY_ID

SYSTEM_FONTS=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
FONTS=Path(os.environ.get('TIDE_FONT_DIR',SYSTEM_FONTS))
LINES=(
    ('人类画下第一只骑车的鹈鹕时，','When the first pelican on a bicycle was drawn,'),
    ('离自行车的发明，还早了几千年。','the bicycle was still thousands of years away.'),
)

@lru_cache(maxsize=None)
def font_path(name):
    """Preserve the original typeface when available. Never fetch a system font."""
    face=name.lower()
    if face.startswith(('st','fz','msyh','sim')):
        fallback=['msyh.ttc','simhei.ttf','simsun.ttc','NotoSansCJKsc-Regular.otf']
    elif face.startswith(('consol','cour')):
        fallback=['consola.ttf','cour.ttf','DejaVuSansMono.ttf']
    else:
        fallback=['times.ttf','georgia.ttf','arial.ttf','DejaVuSerif.ttf']
        if face in ('garait.ttf','timesi.ttf'):fallback.insert(0,'timesi.ttf')
        if face in ('bookosb.ttf','gothicb.ttf','georgiab.ttf','timesbd.ttf'):fallback.insert(0,'timesbd.ttf')
    for candidate in [name,*fallback]:
        for directory in (FONTS,SYSTEM_FONTS):
            path=directory/candidate
            if path.is_file():
                if candidate!=name:print(f'Title font {name} unavailable. Using {candidate}.')
                return path
    raise FileNotFoundError(f'Set TIDE_FONT_DIR to a directory containing {name} or one of {fallback}.')

def font(name,size):
    return ImageFont.truetype(str(font_path(name)),round(size))

def inscription(p):
    """Small illuminated initials for the film. The text lives in the open
    margin of each scene and disappears before the closest look at the rider."""
    e=p.id
    styles={
      0:('STXINWEI.TTF','GARAMOND','ffda98','431f16','ee9a51'),
      2:('FZYTK.TTF','GARA.TTF','163749','f8ddaa','a6361c'),
      10:('STLITI.TTF','BOOKOS.TTF','eee9d7','100f11','ece5d6'),
      11:('STXINGKA.TTF','GARAIT.TTF','221f1b','fff9e8','3a352e'),
      3:('STXINGKA.TTF','GARAIT.TTF','1f2020','f7f3e7','383838'),
      12:('STKAITI.TTF','GARA.TTF','473322','fae6be','994435'),
      13:('FZYTK.TTF','BOOKOSB.TTF','213932','f5d397','ae4e24'),
      14:('STZHONGS.TTF','GARAIT.TTF','ffebaf','193e35','f4bc51'),
      15:('STXINGKA.TTF','GARAIT.TTF','151616','fffef8','343332'),
      16:('STXINWEI.TTF','GARAIT.TTF','471d0f','ffdb98','913d14'),
      4:('FZSTK.TTF','GARA.TTF','17374e','ffe2b1','ab3123'),
      6:('STXINGKA.TTF','GARAIT.TTF','fff4c3','0a2241','ffcf64'),
      17:('FZSTK.TTF','BASKVILL.TTF','fff0d1','53222a','ffaf5d'),
      18:('STZHONGS.TTF','BASKVILL.TTF','eedeb5','211921','c0a978'),
      19:('simhei.ttf','consola.ttf','98ffc9','031612','4fdd92'),
      20:('simhei.ttf','consolab.ttf','fffad8','201743','ffd237'),
      21:('msyhbd.ttc','courbd.ttf','d5f3ff','0a2542','60d8ff'),
      22:('STXIHEI.TTF','GOTHICB.TTF','fff0fb','38183f','59eacb'),
      23:('msyhbd.ttc','GOTHICB.TTF','fbf9ff','130f20','ff7451'),
      24:('msyhbd.ttc','consola.ttf','d9f6ff','0c1423','8ce0f1')}
    face,second,ink,bg,mark=styles[e]
    if second=='GARAMOND':second='GARA.TTF'
    ink='#'+ink;mark='#'+mark
    base=tuple(int(bg[i:i+2],16) for i in [0,2,4])
    y,x=np.mgrid[0:500,0:1200]
    soft=1.-np.clip(((x/408)**2.62+(y/180)**2.25)*.65,0.,1.)
    soft=soft**1.12
    if e in (3,15):soft*=.79
    if e in (11,12,13):
        # Keep dancers, ribbons and manuscript glyphs legible just outside
        # the inscription. Under the letters the paper remains nearly bare.
        rect=(np.clip((x-202.)/188.,0.,1.)**2+np.clip((y-134.)/98.,0.,1.)**2)
        ramp=1.-np.clip(rect,0.,1.)
        soft=np.maximum(.75*soft,(.956 if e==11 else .893)*ramp**2*(3.-2.*ramp))
    if e in (21,24):
        soft*=1.-np.clip((x-144.)/115.,0.,1.)
    if e in (10,14,16):soft=soft**.8
    img=Image.new('RGBA',(1200,500),base+(0,))
    img.putalpha(Image.fromarray((soft*249).astype('uint8')))
    img=img.resize((3840,1600),Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(img)
    x=138;y=137
    offset=56 if e in (10,14,16,20,21,23,24) else 0
    y+=offset
    if e==4:
        d.rectangle((141,104,331,642),fill='#f1e0b9',outline='#1b3740',width=6)
        d.rectangle((153,116,319,630),outline='#ba4932',width=3)
        for j,ch in enumerate(p.title):
            d.text((236,213+j*159),ch,anchor='mm',font=font(face,134),fill=ink,stroke_width=1)
        d.text((371,173),p.date,anchor='lm',font=font('STZHONGS.TTF',54),fill=ink)
        d.text((371,250),p.en,anchor='lm',font=font(second,66),fill=ink)
        d.rectangle((184,649,288,752),fill=mark)
        d.text((236,698),'潮',anchor='mm',font=font('STXINGKA.TTF',76),fill='#ffedbf')
        return img
    both=e in (10,11,3,15,12)
    small=e in [19,20,21,23,24]
    if both:
        cnSize=134 if len(p.title)<6 else 116
        d.text((x,y+69),p.title,anchor='lm',font=font(face,cnSize),fill=ink,stroke_width=2)
        d.text((x+4,y+186),p.en,anchor='lm',font=font(second,64),fill=ink,stroke_width=1)
        d.text((x+97,y+273),p.date,anchor='lm',font=font('STZHONGS.TTF',48),fill=ink,stroke_width=1)
        d.rectangle((x+3,y+233,x+76,y+308),outline=mark,width=4)
        d.text((x+39,y+268),'骑',font=font('STXINGKA.TTF',59),anchor='mm',fill=mark)
    else:
        digit=font('consolab.ttf' if small else 'georgiab.ttf',51)
        d.text((x,y+12),f'{p.ordinal:02}',font=digit,fill=mark,anchor='lm')
        d.line((x+89,y+12,x+203,y+12),fill=mark,width=4)
        d.text((x+232,y+11),p.date,font=font('msyh.ttc' if small else 'STZHONGS.TTF',48),anchor='lm',fill=ink,stroke_width=1)
        textSize=100 if small else 118
        d.text((x-5,y+135),p.title,font=font(face,textSize),fill=ink,anchor='lm',stroke_width=2 if e!=22 else 3)
        d.text((x,y+245),p.en,font=font(second,56 if small else 63),fill=ink,anchor='lm',stroke_width=1)
    if e==24:
        plate=Image.new('RGBA',img.size)
        plate.paste(img,(2024,0))
        img=plate
    return img

def track(draw,word,xy,face,spacing,color):
    x,y=xy
    advance=[draw.textlength(ch,font=face) for ch in word]
    x-=(sum(advance)+(len(word)-1)*spacing)*.5
    for ch,dx in zip(word,advance):
        draw.text((round(x+dx*.5),y),ch,font=face,fill=color,anchor='mm')
        x+=dx+spacing

@lru_cache(16)
def page(w,h,key):
    iw=3840;ih=1600
    img=Image.new('RGBA',(iw,ih),(0,0,0,0));d=ImageDraw.Draw(img)
    if key in (0,1):
        # Transparent density below the lettering keeps the same ink value on
        # the sunlit stone, the dark cave wall and the passing lamp.
        levels=np.arange(ih,dtype='float32')
        v=np.clip((levels-1058)/419,0.,1.)
        gradient=np.zeros((ih,1,4),dtype=np.uint8);gradient[:,0,3]=(175*v**1.45).astype('uint8')
        gradient[:,:,0]=16;gradient[:,:,1]=15;gradient[:,:,2]=19
        img=Image.fromarray(gradient).resize((iw,ih))
        d=ImageDraw.Draw(img)
        line1,line2=LINES[key]
        for pos,txt,face in [(1367,line1,font('STZHONGS.TTF',76)),(1459,line2,font('timesi.ttf',57))]:
            d.text((1920,pos+4),txt,font=face,anchor='mm',fill=(22,20,19,200),stroke_width=4,stroke_fill=(24,19,10,150))
            d.text((1920,pos),txt,font=face,anchor='mm',fill=(255,248,221,255),stroke_width=2,stroke_fill=(27,21,17,217))
    elif key==2:
        sealColor='#a53220'
        # Hand-set baseline differences keep the movement in the calligraphic title.
        for i,(ch,x,y,sz) in enumerate(zip('归潮公路',[376,643,940,1196],[473,462,484,468],[301,327,298,310])):
            d.text((x+3,y+6),ch,font=font('STXINGKA.TTF',sz),anchor='mm',fill=(255,219,153,141),stroke_width=2)
            d.text((x,y),ch,font=font('STXINGKA.TTF',sz),anchor='mm',fill='#263537',stroke_width=2)
        track(d,'THE TIDE ROAD',(801,685),font('timesbd.ttf',48),19.6,'#263537')
        d.line((282,687,401,687),fill='#374743',width=3)
        d.line((1201,687,1321,687),fill='#374743',width=3)
        d.rounded_rectangle((1374,383,1478,568),radius=13,fill=sealColor)
        d.rounded_rectangle((1380,389,1472,562),radius=11,outline='#fbe3b0',width=3)
        for j,ch in enumerate('鹈鹕'):
            d.text((1425,431+83*j),ch,font=font('STKaiti.TTF',79),anchor='mm',fill='#fff3d5',stroke_width=1)
        track(d,'画 中 游',(802,817),font('STKAITI.TTF',83),26,'#772d21')
        data=np.array(img)
        rng=np.random.default_rng(5638)
        speck=rng.random(data.shape[:2])
        data[...,3][speck<.018]=0
        img=Image.fromarray(data)
    elif key in (3,4):
        msg='截至目前，人类共提交了 20 份答卷。' if key==3 else '鹈鹕本人对此尚未发表评论。'
        en='So far, humanity has submitted twenty entries.' if key==3 else 'The pelican has yet to comment.'
        for phrase,y,style in [(msg,1387,font('STZHONGS.TTF',76)),(en,1484,font('timesi.ttf',56))]:
            d.text((1920,y+7),phrase,font=style,anchor='mm',fill='#110d0a',stroke_width=6,stroke_fill=(17,11,8,202))
            d.text((1920,y),phrase,font=style,anchor='mm',fill='#fff1cc',stroke_width=2,stroke_fill='#1b110b')
    elif key>=100:img=inscription(BY_ID[key-100])
    if (iw,ih)!=(w,h):img=img.resize((w,h),Image.Resampling.LANCZOS)
    return np.asarray(img)

def typography(state,w,h):
    t=state.timestamp
    state.fade=ease(.02,1.07,t)*(1-ease(279.77,280.71,t))
    if state.era==25:
        for key,a,b in [(3,270.61,273.42),(4,275.93,277.85)]:
            if a<t<b:
                state.caption=page(w,h,key)
                state.opacity=ease(a,a+.267,t)*(1.-ease(b-.218,b,t))
        return
    for n,(a,b,fade_in,fade_out) in enumerate([(.58,4.51,.39,.29),(5.02,8.91,.27,.40),(14.86,19.02,.64,.42)]):
        if a<=t<=b:
            state.caption=page(w,h,n)
            state.opacity=ease(a,a+fade_in,t)*(1.-ease(b-fade_out,b,t))
            return
    p=BY_ID[state.era]
    if p.ordinal:
        age=state.age
        a,b=(9.08,12.93) if p.id==0 else ((1.01,4.46) if p.end-p.begin>8 else (.93,3.52))
        if p.id in [19,20,21,23,24]:a,b=1.02,3.44
        if a<=age<b:
            state.caption=page(w,h,100+p.id)
            state.opacity=ease(a,a+.32,age)*(1.-ease(b-.45,b,age))
