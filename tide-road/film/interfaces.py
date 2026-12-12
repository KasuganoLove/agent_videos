"""Typography and bezels drawn at the print resolution, independent of sprite resolution."""
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from titles import font
import numpy as np
import math
W=3840;H=1600
def gradient(im,box,top,bottom):
    x,y,b,r=box
    m=np.linspace(0,1,r-y)[:,None,None]
    a=np.array(tuple(bytes.fromhex(top))+ (255,))
    c=np.array(tuple(bytes.fromhex(bottom))+(255,))
    data=Image.fromarray(np.uint8(a*(1-m)+c*m)).resize((b-x,r-y))
    im.paste(data,(x,y))
def label(d,xy,txt,size,ink,face='msyh.ttc',anchor='lm',width=0,edge='#192838'):
    d.text(xy,txt,font=font(face,size),fill=ink,anchor=anchor,stroke_width=width,stroke_fill=edge)
def coin(d,x,y,r):
    for a,c in [(1.02,'#2b163c'),(.887,'#e87834'),(.68,'#ffe98c'),(.4,'#fbc02a')]:
        d.ellipse((x-r*a,y-r*a,x+r*a,y+r*a),fill=c)
    d.line([(x-r*.184,y-r*.34),(x-r*.184,y+r*.34)],fill='#fffbcf',width=7)
def envelope(d,x,y,r,c):
    d.rounded_rectangle((x-r,y-r*.64,x+r,y+r*.64),radius=r*.16,fill=c)
    d.line([(x-r,y-r*.57),(x,y+r*.13),(x+r,y-r*.57)],fill='#38609a',width=max(3,int(.11*r)))
def arcade(im):
    d=ImageDraw.Draw(im)
    for j in range(3):
        x=3366+j*109
        d.polygon([(x-43,144),(x-43,92),(x-19,92),(x-19,107),(x,107),(x,96),(x+29,96),(x+29,144),
            (x+13,144),(x+13,158),(x-21,158),(x-21,144)],fill='#ff5172',outline='#311543',width=8)
    coin(d,2913,132,37)
    label(d,(2978,138),'× 03',65,'#fffedf','consolab.ttf',width=6,edge='#381f50')
    label(d,(1923,133),'T I D E   R U N',58,'#fffedf','consolab.ttf','mm',5,'#321d4e')

def messenger(im):
    gradient(im,(0,0,W,H),'324c87','8d7bca')
    d=ImageDraw.Draw(im)
    for j in range(13):
        y=987+42*j
        pts=[(x,y+202*math.sin(.00172*x+j*.14)) for x in range(-6,W+16,9)]
        d.line(pts,fill=['#5474ad','#7197cd','#739dd6','#6986bc'][j%4],width=15+3*j)
    for j in range(18):
        x=194+int((j*.3791%1)*3526);y=101+int((j*.14609%1)*1261)
        d.ellipse((x-5,y-5,x+5,y+5),'#afcbe8')
        if j%5==0:
            d.line((x-23,y,x+23,y),fill='#dfd7fb',width=4)
            d.line((x,y-23,x,y+23),fill='#dfd7fb',width=4)
    x,y,x2,y2=806,57,3027,1538
    d.rounded_rectangle((x+16,y+23,x2+28,y2+22),31,fill='#233968')
    d.rounded_rectangle((x,y,x2,y2),29,fill='#e8e9ed',outline='#2f436e',width=6)
    d.rounded_rectangle((x+7,y+8,x2-9,y+125),24,fill='#80b6ea',outline='#e7f0ff',width=5)
    gradient(im,(x+9,y+25,x2-10,y+111),'77b0ea','2e568f')
    envelope(d,x+81,y+64,39,'#faf3b6')
    label(d,(x+149,y+64),'潮汐信笺    ·    对方正在输入…',48,'#f3fcff','msyhbd.ttc')
    for j in range(3):
        bx=x2-94-87*j;by=y+62
        d.rounded_rectangle((bx-33,by-28,bx+33,by+28),8,fill=['#db7a66','#739aca','#739aca'][j],outline='white',width=3)
        if j==0:
            d.line((bx-11,by-11,bx+11,by+11),fill='white',width=5)
            d.line((bx-11,by+11,bx+11,by-11),fill='white',width=5)
        elif j==1:d.rectangle((bx-14,by-13,bx+14,by+12),outline='white',width=4)
        else:d.line((bx-11,by+11,bx+11,by+11),fill='white',width=6)
    gradient(im,(x+15,179,x2-15,269),'ffffff','c4d2e6')
    for j,txt in enumerate(['会话','动态表情','传送文件','历史记录']):
        dx=x+48+244*j
        label(d,(dx,222),txt,41,'#23436c')
        d.line((dx+201,191,dx+201,248),fill='#94a5bf',width=3)
    d.rectangle((x+31,277,x2-30,1265),fill='#fcfdff',outline='#a6acc0',width=4)
    d.ellipse((x+68,308,x+167,408),fill='#315b9b',outline='#89afe8',width=4)
    envelope(d,x+117,359,30,'#fceabc')
    label(d,(x+214,343),'海角邮差',46,'#4662af','msyhbd.ttc')
    label(d,(x+469,342),'20:06:03',40,'#78899e','consola.ttf')
    label(d,(x+913,343),'发来一张动图',41,'#516484')
    # The inset is a true alpha cutout. The live 3D rig passes below the chrome.
    d.rounded_rectangle((x+188,397,x2-213,1224),17,fill='#a1b5c7',outline='#879dbf',width=4)
    d.rectangle((x+197,404,x2-222,1216),fill=(0,0,0,0))
    label(d,(x2-189,1174),'GIF',39,'#8b93a6','consolab.ttf')
    d.rounded_rectangle((x+32,1291,x2-31,1417),8,fill='#ffffff',outline='#9cabc0',width=3)
    label(d,(x+62,1355),'已经骑了几千年了，还没到吗？',47,'#2b3754')
    label(d,(x+64,1475),'旅途频道  /  在线',37,'#637ba1')
    d.rounded_rectangle((x2-324,1438,x2-39,1516),9,fill='#c2dbf2',outline='#5777a1',width=4)
    label(d,(x2-180,1476),'发 送',40,'#1d466b','msyhbd.ttc','mm')

def heart(d,x,y,s,c):
    v=[]
    for i in range(90):
        t=i*math.tau/90
        v.append((x+s*math.sin(t)**3,y-s*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16))
    d.polygon(v,fill=c)
def vertical(im):
    # The left area stores a strip of comments read by the shader.
    d=ImageDraw.Draw(im)
    white='#ffffff'
    d.rounded_rectangle((1533,73,1817,155),38,fill='#13212799')
    d.ellipse((1554,96,1587,129),fill='#ff7553')
    label(d,(1613,114),'风向集',46,white,'msyhbd.ttc')
    label(d,(2194,117),'沿途',49,white,'msyhbd.ttc','mm',2,'#264043')
    d.line((2149,162,2237,162),fill='white',width=6)
    d.ellipse((2202,702,2323,823),fill='#215067',outline=white,width=6)
    d.polygon([(2220,794),(2260,733),(2307,794),(2260,779)],fill='#ffd66b')
    d.ellipse((2238,792,2290,844),fill='#fd725c')
    label(d,(2263,813),'+',41,white,'msyhbd.ttc','mm')
    heart(d,2262,932,49,'#ff586e')
    label(d,(2262,1027),'6.2万',39,white,'msyhbd.ttc','mm',2,'#34283b')
    d.rounded_rectangle((2216,1091,2310,1161),31,fill=white)
    d.polygon([(2241,1152),(2233,1179),(2275,1151)],fill=white)
    for i in [-1,0,1]:d.ellipse((2257+20*i,1121,2267+20*i,1131),fill='#663946')
    label(d,(2261,1227),'2037',39,white,'msyhbd.ttc','mm',2,'#34283b')
    d.polygon([(2215,1383),(2228,1341),(2271,1327),(2271,1305),(2323,1347),(2271,1384),(2271,1362)],fill=white)
    label(d,(1534,1383),'@ 送灯的鹈鹕',55,white,'msyhbd.ttc',width=3,edge='#2a3646')
    label(d,(1534,1462),'今天出发，天亮之前到港。',42,white,width=2,edge='#2a3646')
    for j,txt in enumerate(['车灯真的又亮了','那一跳我看了八遍','后面是海吗','这条路我骑过','它在看我们！']):
        y=125+j*267
        w=47*len(txt)+58
        d.rounded_rectangle((21,y-45,w+21,y+40),33,fill='#100b1e91')
        label(d,(54,y),txt,43,white)

@lru_cache(3)
def art(w,h,era):
    im=Image.new('RGBA',(W,H))
    if era==20:arcade(im)
    if era==21:messenger(im)
    if era==23:vertical(im)
    if era==24:
        import writing
        writing.editor(im)
    if (W,H)!=(w,h):im=im.resize((w,h),Image.Resampling.LANCZOS)
    return np.asarray(im)
