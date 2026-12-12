"""Native screening window. All overlays are kept outside the film framebuffer."""
from engine import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
DARK='#0b171d';LINE='#294149';FOG='#9cb3b4';BONE='#f8efdb';GOLD='#ffd191';JADE='#9fe2cb'
BARWIDTH=1800
BARHEIGHT=112
@lru_cache(32)
def face(size,style='ui'):
    paths={'ui':['msyh.ttc','simhei.ttf'],'book':['STZHONGS.TTF','simsun.ttc','msyh.ttc'],
           'bold':['msyhbd.ttc','msyh.ttc'],'time':['consola.ttf','cour.ttf']}
    for choice in paths[style]+['arial.ttf']:
        try:return ImageFont.truetype(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/choice),size)
        except OSError:continue
    return ImageFont.load_default()
def text(d,x,y,value,sz=23,color=BONE,style='ui',pos='lm'):
    d.text((x,y),value,font=face(sz,style),fill=color,anchor=pos)
def symbol(d,xy,r,kind,ink):
    x,y=xy
    if kind=='play':d.polygon([(x-r*.59,y-r),(x+r,y),(x-r*.59,y+r)],fill=ink)
    elif kind=='pause':
        for s in [-.73,.25]:d.rectangle((x+r*s,y-r,x+r*(s+.48),y+r),fill=ink)
    elif kind=='advance':
        d.polygon([(x-r*.77,y-r),(x+r*.44,y),(x-r*.77,y+r)],fill=ink);d.rectangle((x+r*.63,y-r,x+r*.86,y+r),fill=ink)
    elif kind=='full':
        for i in [-1,1]:
            for j in [-1,1]:
                d.line([(x+i*r,y+j*r*.39),(x+i*r,y+j*r),(x+i*r*.39,y+j*r)],fill=ink,width=3)
    elif kind in ['sound','mute']:
        d.polygon([(x-r*.88,y-r*.34),(x-r*.46,y-r*.34),(x+r*.14,y-r*.94),(x+r*.14,y+r*.94),(x-r*.46,y+r*.34),(x-r*.88,y+r*.34)],ink)
        if kind=='sound':
            for k in [.62,.98]:d.arc((x-r*k,y-r*k,x+r*k,y+r*k),314,46,ink,3)
        else:
            for s in [-1,1]:d.line((x+.41*r,y-.27*s*r,x+.98*r,y+.26*s*r),ink,3)
def bar(y):
    return Image.new('RGB',(BARWIDTH,y),DARK)
def wx(f):
    return f'{f//3600:02d}:{f//60%60:02d}'
def header():
    im=bar(86);d=ImageDraw.Draw(im)
    x=58;y=42
    d.arc((x-23,y-23,x+23,y+23),167,373,fill=GOLD,width=2)
    d.polygon([(x-5,y-8),(x+5,y-8),(x+9,y+6),(x-9,y+6)],outline=GOLD,width=2)
    d.polygon([(x-8,y-10),(x+8,y-10),(x,y-16)],fill=GOLD)
    for i in range(3):d.line((x-22+i*4,y+6+5*i,x+22-i*4,y+6+5*i),fill=GOLD,width=2)
    text(d,104,42,'归 潮 公 路',30,BONE,'book')
    text(d,298,42,'画 中 游',24,GOLD,'book')
    text(d,466,44,'T H E   T I D E   R O A D',18,FOG,'time')
    text(d,1762,42,'4K   /   OpenGL      ·      原画放映',22,FOG,'ui','rm')
    return im

def footer(stage):
    im=bar(BARHEIGHT);d=ImageDraw.Draw(im)
    d.line((38,15,BARWIDTH-38,15),LINE,5)
    p=stage
    if p.loading:
        text(d,43,66,'正在构建三维场景',24,GOLD)
        text(d,310,66,p.sub,24,BONE,'book')
        text(d,1758,66,f'{round(100*p.progress)}%',21,JADE,'time','rm');return im
    symbol(d,(61,65),16,'pause' if p.running else 'play',BONE)
    symbol(d,(137,65),15,'advance',BONE)
    stamp=wx(p.frame) if p.running or p.cover else wx(p.frame)+'.'+f'{round(p.frame%60/60*1000):03d}'
    text(d,207,66,stamp,24,BONE,'time')
    text(d,338,66,'/ 04:41',22,FOG,'time')
    d.line([461,51,461,81],LINE,2)
    item=PARTS[index_at(p.frame/60)]
    text(d,503,66,str(item.ordinal).zfill(2) if item.ordinal else '·',22,GOLD,'time')
    text(d,555,66,item.title,23,BONE,'book')
    text(d,875,66,'操作帮助',21,FOG,'ui','mm')
    for j,title in enumerate(['实时','原采样 16×','逐帧审片']):
        cx=1030+191*j
        if p.mode==j:d.rounded_rectangle((cx-83,39,cx+83,91),radius=9,fill='#30484e')
        text(d,cx,65,title,22,GOLD if p.mode==j else FOG,'ui','mm')
    symbol(d,(1604,65),17,'mute' if p.audio.mute or p.mode==2 else 'sound',BONE)
    symbol(d,(1730,65),16,'full',BONE)
    return im

def help_image():
    im=Image.new('RGBA',(1152,598),'#0d191eef')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,1150,596),18,outline='#4b5b5b',width=2)
    text(d,52,61,'原画放映',37,GOLD,'book')
    text(d,1097,62,'H 或单击返回',22,FOG,'ui','rm')
    lines=[
       ('1   实时','按镜头调整采样数，同步原声。暂停时自动用原片的 16 次采样重绘。'),
       ('2   原采样 16×','每个呈现帧都按原片绘制。维持音轨原速，显卡决定显示帧率。'),
       ('3   逐帧审片','按原采样依次算完每一帧。静音，速度取决于当前场景。')]
    for i,(label,value) in enumerate(lines):
        y=140+53*i
        text(d,52,y,label,24,JADE,'bold');text(d,271,y,value,22)
    d.line((50,295,1099,295),fill=LINE,width=2)
    for i,(label,value) in enumerate([('空格','播放或暂停'),('方向键','前后 5 秒'),('Shift + 方向键','上一章或下一章'),
                    ('逗号／句号','单帧前后走查'),('拖动／滚轮','转动视角或推拉'),('0','恢复原镜头'),
                    ('B ／ T','隐藏主角或字幕'),('M ／ F','静音或全屏')]):
        x=57+526*(i//4);y=347+58*(i%4)
        text(d,x,y,label,23,GOLD);text(d,x+210,y,value,23,BONE)
    return im

DISPLAY='''#version 430
in vec2 texcoord;
out vec4 target;
uniform sampler2D artwork;
uniform int mode;
uniform float progress;
uniform float resample;
layout(std430,binding=3) readonly buffer Packed {uint packedWords[];};
vec3 readRGB(ivec2 px) {
    px=clamp(px,ivec2(0),ivec2(3839,1599));
    uint v=packedWords[px.y*1920+(px.x>>1)];
    uint c=packedWords[3072000+(px.y>>1)*1920+(px.x>>1)];
    float y=(float((v>>(6u+16u*uint(px.x&1)))&1023u)-64.)/876.;
    vec2 uv=(vec2(float((c>>6)&1023u),float((c>>22)&1023u))-512.)/896.;
    return vec3(y+1.5748*uv.y,y-.187324*uv.x-.468124*uv.y,y+1.8556*uv.x);
}
vec3 linearPixel(vec2 p){
    vec2 f=fract(p);ivec2 i=ivec2(floor(p));
    vec3 a=mix(readRGB(i),readRGB(i+ivec2(1,0)),f.x);
    vec3 b=mix(readRGB(i+ivec2(0,1)),readRGB(i+ivec2(1,1)),f.x);
    return mix(a,b,f.y);
}
void main(){
    vec2 q=vec2(texcoord.x,1.-texcoord.y);
    if(mode==0){
        vec2 p=q*vec2(3840,1600)-.5;
        vec2 uv=vec2(.25,-.25)*resample;
        vec3 rgb;
        if(resample<=1.075)rgb=linearPixel(p);
        else rgb=(linearPixel(p+uv)+linearPixel(p-uv)+linearPixel(p-uv.xx)+linearPixel(p+uv.xx))*.25;
        target=vec4(rgb,1.);
        return;
    }
    vec4 c=texture(artwork,q);
    if(mode==2) {
        vec2 p=q*vec2(1800.,112.);
        float x=38.+1724.*progress;
        if(p.x>=38.&&p.x<=x&&abs(p.y-15.)<=2.2)c=vec4(.89,.696,.417,1.);
        if(distance(p,vec2(x,15.))<7.1)c=vec4(.973,.811,.561,1.);
    }
    target=c;
}
'''

class Display:
    def __init__(self,context,p):
        c=self.c=context
        self.prog=c.program(vertex_shader=source('quad.vert'),fragment_shader=DISPLAY)
        self.v=c.vertex_array(self.prog,[])
        self.prog['artwork'].value=0
        self.poster=self.art(Image.open((PAYLOAD/'key.jpg') if FROZEN else LIVE.parent/'成片'/'归潮公路·画中游-海报.jpg').convert('RGB'))
        self.logo=self.art(header())
        self.help=self.art(help_image())
        self.foot=None;self.stamp=None
        self.bounds=(0.,0.,1.,1.)
    def art(self,img):
        t=self.c.texture(img.size,len(img.getbands()),img.tobytes())
        t.repeat_x=t.repeat_y=False
        t.build_mipmaps()
        return t
    def draw(self,win,p):
        w,h=glfw.get_framebuffer_size(win)
        if w<1 or h<1:return
        c=self.c;c.screen.use();c.enable_only(0);c.viewport=(0,0,w,h)
        c.clear(.043,.09,.114,1.)
        bars=(not p.full) or p.loading or p.cover or p.help or p.has_bar
        fit=2.4
        if bars and not p.full:fit=BARWIDTH/(BARWIDTH/2.4+86+BARHEIGHT)
        ww=min(w,int(h*fit));hh=round(ww/2.4)
        bh=round(ww*BARHEIGHT/BARWIDTH);th=round(ww*86/BARWIDTH)
        x=(w-ww)//2;y=(h-hh)//2
        if not p.full:y+=(bh-th)//2
        def rect(ax,ay,bx,by,image,mode):
            if image is not None:image.use(0)
            c.viewport=(int(ax),int(ay),max(1,int(bx)),max(1,int(by)))
            self.prog['mode'].value=mode
            self.v.render(vertices=3)
        self.prog['resample'].value=3840./max(ww,1)
        rect(x,y,ww,hh,self.poster if p.cover else None,int(p.cover))
        if bars:
            fkey=(p.loading,p.sub,p.running,p.cover,p.mode,p.frame//60 if p.running else p.frame,
                  False if p.loading else p.audio.mute,index_at(p.frame/60))
            if self.stamp!=fkey:
                if self.foot:self.foot.release()
                self.foot=self.art(footer(p));self.stamp=fkey
            rect(x,min(y+hh,h-th),ww,th,self.logo,1)
            fy=max(0,y-bh)
            self.prog['progress'].value=p.progress if p.loading else p.frame/(FRAMES-1.)
            rect(x,fy,ww,bh,self.foot,2)
            self.bounds=(x,h-fy-bh,ww,bh)
        else:self.bounds=(-2.,-2.,1.,1.)
        if p.help:
            c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            width=min(ww*.84,h*1.49);height=width*598./1152
            rect((w-width)/2,(h-height)/2,width,height,self.help,1)
            c.disable(gl.BLEND)
        glfw.swap_buffers(win)
    def hit(self,win,px,py):
        cw,ch=glfw.get_window_size(win);w,h=glfw.get_framebuffer_size(win)
        x,y,ww,bh=self.bounds
        return ((px*w/max(cw,1)-x)*BARWIDTH/ww,(py*h/max(ch,1)-y)*BARHEIGHT/bh)
