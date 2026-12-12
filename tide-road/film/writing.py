"""An SVG construction drawing, read once by the pen, editor and stand-alone file.
In the film each path is attached to a mechanical joint after it leaves the pen.
Coordinates in the source are the neutral, side-on drawing in hundredths of a metre.
"""
import re
from pathlib import Path
from math import pi
from PIL import Image,ImageDraw
from geometry import *
from panel import ribbon
from titles import font
from bicycle import R,BB
from route import pedal_phase,pose_time

MINT='71e6de'
CREAM='f4edcf'
ORANGE='ffb14c'
RED='ff635c'
VIOLET='95adff'
DIM='5597b9'
BLACK='0a1825'
EYE='ffefaf'
# one record = one editor line = one physical stroke event
# Commands are absolute by design. A fresh move never draws a connector.
PLAN=[
 ('rw',MINT,(65,224,35.7)),('fw',MINT,(195,224,35.7)),
 ('rw',DIM,'M33 224 L97 224 M65 192 L65 256 M42 201 L88 247 M42 247 L88 201'),
 ('fw',DIM,'M163 224 L227 224 M195 192 L195 256 M172 201 L218 247 M172 247 L218 201'),
 ('frame',MINT,'M65 224 L101 177 L122 224 Z M101 177 L172 177 L122 224'),
 ('steer',MINT,'M195 224 L166 157 Q165 146 177 144 L184 144'),
 ('frame',CREAM,'M101 177 L96 162 M83 161 Q92 155 113 161'),
 ('frame',MINT,(122,224,10)),
 ('crank',ORANGE,'M104 224 L140 224 M99 224 L109 224 M135 224 L145 224'),
 ('lamp',ORANGE,'M171 174 L213 174 L213 157 L189 157 L189 174 M193 157 Q201 142 209 157'),
 ('body',CREAM,'M29 119 Q66 119 81 109 Q98 94 125 109 Q132 99 125 65'),
 ('body',CREAM,'M148 69 Q143 89 146 114 Q145 151 107 156 Q64 169 29 119'),
 ('body',VIOLET,'M38 122 Q100 105 115 119 Q79 156 38 122 Z'),
 ('body',MINT,'M52 124 Q74 135 97 122 M65 120 Q83 126 106 118'),
 ('head',CREAM,'M125 65 Q114 53 125 40 Q107 35 106 29 L132 36 Q156 22 167 55'),
 ('head',ORANGE,'M162 53 Q190 44 253 68 Q210 126 162 63 Z M166 62 L253 68'),
 ('head',EYE,(154,52,6)),('head',MINT,(156,51,2)),
 ('body',RED,'M124 91 L152 91 L152 103 L118 98 C108 88 88 107 67 87'),
 ('body',RED,'M122 94 Q108 76 86 88 Q59 96 37 73'),
 (('reach',1),CREAM,'M122 114 Q134 132 173 145 Q128 138 114 128'),
 ('femurL',VIOLET,'M102 145 L125 187'),('shinL',ORANGE,'M125 187 L101 222 L115 222'),
 ('femurR',CREAM,'M102 145 L151 181'),('shinR',ORANGE,'M151 181 L137 222 L151 222'),
 ('frame',RED,'M38 162 L66 162 L66 182 L38 182 Z M38 162 L52 174 L66 162'),
 ('frame',MINT,'M38 184 L89 184 M52 184 L65 224')]
STROKE='.0'
START=.81;STEP=7.00/(len(PLAN)+3)
PADX=172;BASEY=233;DY=42;SIZE=32
def code_line(p):
    bone,col,data=p
    attr='' if col==MINT else ' stroke="#'+col+'"'
    if isinstance(data,tuple):
        x,y,r=data
        return f'  <circle cx="{x}" cy="{y}" r="{r}"{attr}/>'
    packed=re.sub(r'\s*([A-Z])\s*',r'\1',data)
    return f'  <path d="{packed}"{attr}/>'
LINES=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 274"',
       ' fill="none" stroke="#71e6de" stroke-width="1.6" stroke-linecap="round">']
LINES.extend(code_line(row) for row in PLAN)
LINES.append('</svg>')
def decode(data):
    if isinstance(data,tuple):
        x,y,r=data;t=np.linspace(0.,TAU,82)
        return [np.stack([x+r*np.cos(t),y+r*np.sin(t)],1)]
    tokens=iter(re.findall(r'[A-Z]|-?\d+(?:\.\d+)?',data));result=[];q=[]
    def point():return np.array([float(next(tokens)),float(next(tokens))])
    for cmd in tokens:
        if cmd=='M':
            if q:result.append(np.array(q))
            q=[point()]
        elif cmd=='L':q.append(point())
        elif cmd=='Z':q.append(q[0])
        elif cmd in ['Q','C']:
            t=np.linspace(.0625,1.,16)[:,None]
            a=q[-1];b=point();c=point()
            if cmd=='Q':pts=a*(1-t)**2+b*2.*(1-t)*t+c*t*t
            else:pts=a*(1-t)**3+b*3.*t*(1-t)**2+c*3.*t*t*(1-t)+point()*t**3
            q.extend(pts)
        else:raise ValueError(cmd)
    if q:result.append(np.array(q))
    return result

def xyz(xy,z):
    return np.column_stack([xy[:,0]*.01-1.30,2.60-xy[:,1]*.01,np.full(len(xy),z)])
def draw(m,rig):
    for i,(name,tint,data) in enumerate(PLAN):
        paths=decode(data)
        length=sum(np.linalg.norm(np.diff(p,axis=0),axis=1).sum() for p in paths)
        cursor=0.
        with m.group(bone=rig.get(name)) as g:
            for xy in paths:
                points=xyz(xy,.051+i*.008)
                # Interpolating the length between vertices makes the pen
                # continuous even on long strokes with only two endpoints.
                spans=np.linalg.norm(np.diff(xy,axis=0),axis=1)
                pct=(np.r_[0.,np.cumsum(spans)]+cursor)/length
                cursor+=spans.sum()
                begin=START+(i+2)*STEP
                radius=.006 if tint==DIM else .0091
                normal,second=ribbon_frame(points)
                theta=np.arange(8)*TAU/8
                v=points[:,None,:]+radius*(np.cos(theta)[None,:,None]*normal[:,None,:]+np.sin(theta)[None,:,None]*second[:,None,:])
                g.grid(v,tint,59,True,aux=np.repeat(begin+STEP*pct,8))
    return m

def action(rig,root):
    # Fit the rest-shape upper and lower leg strokes to the same knee and
    # pedal anchors as the moving 3-D legs, instead of a second animation.
    for sign,end,knee,foot in [(-1,'L',[125,187],[101,222]),(1,'R',[151,181],[137,222])]:
        def loc(p):return vec(p[0]/100.-1.30,2.60-p[1]/100.,0)
        for name,p,q,actual in [('femur'+end,[102,145],knee,'upper'),('shin'+end,knee,foot,'lower')]:
            a,b=loc(p),loc(q)
            inv=np.linalg.inv(align_y(a,b))
            bone=rig.transforms[rig.get((actual,sign))]
            if actual=='lower':
                kneeAt=local([0,-.5,0],bone)
                footAt=local([-.034,.014,.0],rig.transforms[rig.get(('toe',sign))])
                bone=align_y(kneeAt,footAt)
            rig.set(name,bone@scale([1.,1.,.15])@inv)

def editor(im):
    d=ImageDraw.Draw(im);f=font('consola.ttf',SIZE)
    # Chrome and source lie to the left of the moving drawing.
    def text(x,y,txt,size,c):
        d.text((x,y),txt,font=font('consola.ttf',size),fill=c,anchor='lm')
    d.rectangle((.0,0,1983,1600),fill='#0b1724')
    d.rectangle((0,0,1983,135),fill='#101f30')
    d.rectangle((0.,1524,1983,1600),fill='#142e3d')
    d.line((0,135,1983,135),fill='#274457',width=3)
    d.line((1980,0,1980,1600),fill='#336071',width=4)
    d.rounded_rectangle((93,29,661,138),radius=20,fill='#0b1724')
    d.rectangle((93,103,661,136),fill='#0b1724')
    text(134,82,'<>',47,'#73ded9')
    text(225,82,'courier.svg',41,'#d9e6eb')
    d.ellipse((594,71,613,90),fill='#efa757')
    text(151,1560,'SVG     280 × 274     UTF-8',33,'#90ebd7')
    text(1492,1560,'100%     READY',33,'#81c4cf')
    text(2184,84,'PREVIEW',39,'#77b6c3')
    d.polygon([(2108,85),(2130,64),(2152,85),(2130,106)],outline='#77b6c3',width=3)
    d.ellipse((2124,79,2136,91),fill='#77b6c3')
    d.line((2022,135,3821,135),fill='#1e3d51',width=3)
    for i,src in enumerate(LINES):
        y=BASEY+i*DY
        text(73,y,str(i+1).rjust(2),30,'#536e89')
        x=PADX
        tokens=re.findall(r'"[^"]*"|[A-Za-z]+|[^A-Za-z"]+',src)
        for word in tokens:
            color='#8299b5'
            if word in ('svg','circle','path'):color='#ff906c'
            elif word.startswith('"'):color='#acd79c'
            elif word[0].isalpha():color='#65cfe1'
            d.text((round(x),y),word,font=f,fill=color,anchor='lm')
            x+=f.getlength(word)
        if x>1978:raise ValueError((i,x,src))
    # The unused margin of the source texture stores a one-texel lookup table
    # for the true glyph widths; retrieved by the editor shader per row.
    for i,src in enumerate(LINES):
        length=round(f.getlength(src))
        d.rectangle((24+i*24,1490,43+i*24,1506),fill=(length//256,length%256,0,255))
def export():
    path=Path(__file__).resolve().parents[1]/'成片'/'画中游-骑行图.svg'
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text('\n'.join(LINES)+'\n',encoding='utf8')
    print('SVG',path.name,len(PLAN),'elements',len(LINES),'lines',STEP)
if __name__=='__main__':
    export()
    editor(Image.new('RGBA',(3840,1600)))
