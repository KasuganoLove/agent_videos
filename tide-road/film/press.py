"""The camera backs off the return mural, revealing a real recessed 7 × 3 wall.
The final bay is open; the last travelling move goes through the frame."""
from geometry import *
from panel import *
from render import Shot,TEMP,bind
from PIL import Image,ImageDraw
from titles import font
from bicycle import R,GEAR

DX=2.408; DY=1.367; PW=2.245;PH=1.192
SEAT=vec(3.*DX,-DY,0.)
BANNER=vec(0.,3.064,.0)
PEARL='f6e3bd';BRASS='ce9544';INK='12212a';STEEL='758181';VARNISH='6c3824'
def picture(m,p,w,h,box=(0.,0.,1.,1.),layer=0.):
    x,y,z=p
    p=np.array([[x-w*.5,y+h*.5,z],[x-w*.5,y-h*.5,z],[x+w*.5,y-h*.5,z],[x+w*.5,y+h*.5,z]])
    a,b,c,d=box
    m.add(p,[[0,1,2],[2,3,0]],'ffffff',60,n=np.broadcast_to(Z,(4,3)),aux=layer,uv=[[a,b],[a,d],[c,d],[c,b]])
def rail_frame(m,p,w,h,major=False):
    with m.group(shift(p)) as rim:
        for s in [-1.,1.]:
            for t,b,col,z in [(.0,.045,'583a2b',.002),(.036,.029,'203039',-.009),(.056,.012,'a06434',.021),
                              (.019,.009,'f3ba63',.036),(-.005,.006,'ce9241',.026),(.052,.009,'cb9b56',.037)]:
                rim.box([0,s*(h*.5+t),z],[w+.12,b,.042],col,ENAMEL if col=='203039' else GOLD)
                rim.box([s*(w*.5+t),0,z],[b,h+.101,.042],col,ENAMEL if col=='203039' else GOLD)
            for u in [-1.,1.]:
                pos=vec(s*(w*.5+.032),u*(h*.5+.034),.067)
                rim.box(pos,[.058,.058,.013],BRASS,GOLD,rz(.7854))
                rim.ball(pos+Z*.013,.013,'f4d496',GLOW,seg=9,aux=.35)
def wall(m):
    for i in range(21):
        x=(i%7-3)*DX;y=(1-i//7)*DY
        p=vec(x,y,.0)
        if i<20:
            m.box(p-Z*.1,[PW+.176,PH+.183,.164],INK,ROOF)
            x0=i%5;y0=i//5
            picture(m,p,PW,PH,[(x0+.002)/5,(y0+.004)/4,(x0+.998)/5,(y0+.996)/4])
        rail_frame(m,p,PW,PH)
    m.box([0,3.527,-.18],[28.,2.98,.237],'14313a',ROOF)
    m.box([0,-4.478,-.164],[28.,4.92,.236],'101922',ROOF)
    m.box([0,-DY-.651,-.314],[28.,.136,.622],VARNISH,TIMBER)
    for y in (-2.147,2.105,3.935,-2.258,-3.429):
        m.box([0,y,.0],[19.,.013,.02],BRASS,GOLD)
    for s in [-1.,1.]:
        m.box([8.788*s,0.,-.271],[.721,4.12,.32],INK,ROOF)
        for j in range(5):m.box([s*(8.655+j*.069),.73,-.039],[.013,6.86,.042],BRASS,GOLD)
        m.box([s*9.48,.0,-.318],[1.12,9.2,.91],INK,TIMBER)
        for j in range(9):
            x=s*(2.266+j*.744);q=vec(x,3.071,.0)
            m.ring(q,.251,.009,'957544',GOLD,seg=30,sides=6)
            m.ring(q,.17,.005,'c68135',GOLD,seg=20,sides=6)
            for k in range(8):
                a=k*TAU/8
                u=vec(cos(a),sin(a),0.)
                m.bars(q+u*.034,q+u*.209,.006,'b5864e',GOLD,6)
                m.box(q+u*.282,[.106,.018,.008],'cf963e',GOLD,rz(a))
    picture(m,BANNER,3.84,1.6,layer=1.)
    rail_frame(m,BANNER,3.84,1.6,True)
def microphone(m,p,angle,hue,index):
    # A weighted foot, an adjustable neck and the visible head basket.
    with m.group(shift(p)@ry(angle)) as a:
        a.bars([0,0,0],[0,.013,0],.049,'17232a',METAL,19,.044)
        a.ring([0,.012,0],.041,.002,'9ca4a5',GOLD,'y',23,6)
        height=.129+.014*(index%3)
        p0=vec(.0,.012,0);p1=vec(0.,height,.0);p2=vec(.0,height+.043,-.066)
        a.tube([p0,p1*.51,p1,p2],[.008,.005,.004,.005],'141b26',METAL,10,5)
        a.ball(p1,.009,'86795e',GOLD,seg=9)
        direction=norm([0.,-.12,-1.])
        a.bars(p2-direction*.061,p2+direction*.073,.013,'12151e',METAL,14,.024)
        a.bars(p2+direction*.066,p2+direction*.081,.024,'ad9b7c',METAL,16)
        head=p2+direction*.113
        a.ball(head,[.036,.038,.053],hue,CLOTH,rx(-.134),seg=23)
        for j in range(-3,4):
            a.ring(head+direction*.009*j,.037*np.sqrt(1.-(.177*j)**2),.00091,'1a242c',METAL,seg=20,sides=4)
        if index in [0,3,5]:
            a.box(p2+[0,.0,-.019],[.071,.064,.073],hue,CLOTH)
            a.box(p2+[0,-.018,.018],[.068,.006,.002],BRASS,ENAMEL)
        a.tube([p0,[.052,.002,-.022],[.084,.001,-.124],[.043,-.02,-.225]],.002,'141822',CLOTH,6,4)
def conference(m):
    with m.group(shift(SEAT)) as hall:
        # Deep curtain folds avoid a plain empty studio behind the empty chair.
        u=np.linspace(-4.,4.,381)
        z=-1.963+.067*np.sin(u*33)+.008*np.sin(u*87)
        p0=np.stack([u,u*0.-2.,z],1)
        p1=p0+UP*4.
        shades=rgb('173748')*(.73+.28*np.cos(u*33.))[:,None]
        hall.grid(np.stack([p0,p1]),np.stack([shades,shades*1.32]),ROOF)
        for s in [-1,1]:
            for j in range(3):
                x=(1.733+j*.066)*s
                hall.bars([x,-1.84,-1.78],[x,2.23,-1.78],.015,'d59956',GOLD,8)
            x=1.411*s
            hall.bars([x,-.941,-1.594],[x,.972,-1.594],.012,BRASS,GOLD,8)
            hall.ball([x,1.011,-1.594],.044,BRASS,GOLD,seg=12)
            for k in range(10):
                t=k/9
                px=x+t*.281*s
                hall.box([px,.366,-1.594+.022*sin(11*t)],[.037,1.21-.13*sin(3.*t),.024],['b72c2b','c4432e','a52e2a'][k%3],CLOTH)
            hall.box([x+.154*s,-.147,-1.555],[.277,.021,.011],'ffc062',GOLD)
        hall.box([0.,-.37,-.292],[3.38,.538,.377],VARNISH,TIMBER)
        hall.box([0.,-.119,-.283],[3.48,.048,.46],'965434',TIMBER)
        hall.box([0.,-.137,-.046],[3.49,.012,.012],'d0a05c',GOLD)
        for s in [-1,1]:
            for j in range(10):
                hall.box([s*(.347+.072*j),-.381,-.091],[.056,.411,.04],'683625',TIMBER)
        # Empty chair with piping and tufted leather.
        with hall.group(shift([0.,-.071,-.527])) as seat:
            seat.loft([[0,-.236,0,.18,.046],[0,.022,0,.222,.052],[0,.387,0,.235,.043],
                [0,.477,0,.181,.036],[0,.497,0,.066,.022]],'673926',TIMBER,'y',32,4)
            seat.loft([[0,-.19,.039,.188,.054],[0,.026,.039,.203,.062],[0,.376,.039,.209,.057],
                       [0,.461,.039,.16,.046],[0,.477,.039,.029,.032]],'153740',CLOTH,'y',29,4)
            seat.tube([[-.213,-.011,.06],[-.218,.354,.06],[-.167,.457,.06],[0,.486,.06],
                 [.167,.457,.06],[.218,.354,.06],[.213,-.011,.06]],.006,'c5965e',GOLD,7,6)
            for side in [-1.,1.]:
                for i in range(13):
                    seat.ball([.199*side,.046+.029*i,.069],.006,'ccae76',GOLD,seg=9)
                seat.box([.255*side,-.011,.144],[.051,.055,.189],'6e3b21',TIMBER)
            for j in range(3):
                for k in range(3):
                    seat.ball([.109*(k-1),.113+.12*j,.094-.004*abs(k-1)],[.013,.012,.006],
                              '0c242c',ENAMEL,seg=11)
        for i,x in enumerate([-.634,-.47,-.318,.296,.467,.611]):
            microphone(hall,vec(x,-.092,-.196-.039*(i%3)),.433*float(np.sign(x))+.086*cos(i*13),
                       ['213c4f','782d2a','283342','286476','292531','813931'][i],i)
        # Folded name card, typeset independently of any media brand.
        hall.box([0.,-.031,-.142],[.42,.122,.026],'b17940',GOLD)
        hall.box([0.,-.031,-.124],[.397,.104,.013],'f0d69d',MATTE)
        picture(hall,[0.,-.031,-.113],.388,.094,layer=2.)
        for s in [-1.,1.]:
            hall.ball([s*.201,-.032,-.12],.005,BRASS,GOLD,seg=8)
        hall.bars([.784,-.094,-.217],[.784,.083,-.217],.043,PEARL,MATTE,17,.052)
        hall.ring([.784,.084,-.217],.052,.004,BRASS,GOLD,'y',25,7)
        hall.box([-.816,-.085,-.223],[.238,.012,.136],PEARL,MATTE,ry(.16))

def setup(world):
    wall(world.solids)
    conference(world.solids)
    world.sea=None
def camera(t):
    age=t-268.8
    reveal=smooth(age/2.68)
    approach=smooth((age-4.35)/2.93)
    fov=mix(32.,44.,approach)
    h0=1.6
    h1=18.63/2.4
    h2=.701
    height=float(np.exp((1.-approach)*mix(np.log(h0),np.log(h1),reveal)+np.log(h2)*approach))
    center=mix(BANNER,vec(.0,.362,.0),reveal)
    center=mix(center,SEAT+UP*.013,approach)
    eye=center+Z*(height*.5/np.tan(np.deg2rad(fov)*.5))
    return Shot(eye,center,fov,lens=.026)
def pass_by(t,bike,bird):
    # The rider crosses the centre on 278.4. Even the trailing scarf is
    # beyond the right crop several frames before the off-screen bell.
    q=t-278.4
    speed=5.36
    pos=SEAT+vec(q*speed,-.324,-1.127)
    scale_= .393
    if abs(q)>1.18:pos[1]-=16.
    root=shift(pos)@scale(scale_)
    turn=q*speed/(scale_*R)
    feet,fork=bike.pose(root,turn,turn/GEAR,0.,.02)
    bird.pose(root,feet,fork,t,turn/GEAR,0,0.,0.,.103,.42,0.,t)
    # The stage, and therefore the centre of its high-resolution shadow map,
    # stays put even after the messenger and the camera flashes have gone.
    return SEAT+vec(.0,-.324,-1.127)
def draw_prints(gpu):
    if hasattr(gpu,'displayPrints'):return
    label=Image.new('RGB',(1248,302),'#ffecca')
    d=ImageDraw.Draw(label)
    d.rectangle((11,10,1236,290),outline='#9e7741',width=7)
    d.text((624,145),'鹈鹕（本人）',font=font('STZHONGS.TTF',171),fill='#211a17',anchor='mm',stroke_width=3)
    collection=[]
    for source in [TEMP/'plates.png',TEMP/'last-rock.png',label]:
        img=Image.open(source).convert('RGB') if not isinstance(source,Image.Image) else source
        texture=gpu.ctx.texture(img.size,3,img.tobytes())
        texture.repeat_x=False;texture.repeat_y=False
        texture.build_mipmaps()
        collection.append(texture)
    gpu.displayPrints=collection
def bind_prints(gpu):
    draw_prints(gpu)
    for i,uniform in enumerate(['plates','returnWall','nameCard']):
        gpu.displayPrints[i].use(14+i)
        bind(gpu.programs['light'],uniform,14+i)
