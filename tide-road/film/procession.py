"""Painted bas-reliefs, draped charioteers and the pavement of the solar court."""
from props import *

LAPIS='17485e'
OCHRE='a94723'
GOLDLEAF='ecac45'
TUNIC='f4d59b'
BLACK='283140'

def bearer(m,x,sign,ind,matte):
    with m.group(shift([x,1.167,.052])@scale([sign*2.61,2.61,.46])) as f:
        def fill(shape,c,d=.0):
            f.poly([(x,y,d) for x,y in shape],c)
        def line(shape,c,w,d=.012):
            f.tube([(x,y,d) for x,y in shape],w,c,MATTE,6)
        shade=matte
        for n,dx in enumerate([-.191,.164]):
            z=.022*n
            fill([(-.061,.518),(.037,.49),(.598*dx+.024,.237),(dx+.01,.032),(dx+.084,.016),
                  (dx+.087,.001),(dx-.021,.001),(.48*dx-.039,.234),(-.051,.413)],shade,z)
            line([(dx-.023,.052),(dx+.018,.052)],GOLDLEAF,.007,z+.062)
        fill([(-.049,.783),(-.109,.743),(-.069,.639),(-.051,.537),(.071,.536),
              (.067,.632),(.101,.694),(.091,.744),(.025,.78),(.022,.832),(-.048,.839)],shade,.033)
        fill([(-.079,.535),(-.118,.367),(-.073,.346),(.153,.367),(.049,.536)],TUNIC,.081)
        for j in range(6):
            line([(-.069+j*.022,.529),(-.098+j*.044,.36)],'b47c42',.0021,.093)
        fill([(-.077,.538),(.067,.538),(.069,.51),(-.082,.51)],LAPIS,.113)
        for j in range(6):
            f.ball([j*.024-.066,.525,.124],[.007,.006,.007],GOLDLEAF,seg=8)
        # A turned head, wig, rim of kohl, ear ornament and striped collar.
        fill([(-.079,.876),(-.042,.935),(.041,.942),(.078,.901),(.072,.876),(.102,.854),
                (.082,.85),(.071,.803),(.011,.799),(-.022,.78),(-.069,.823)],shade,.078)
        fill([(.081,.89),(.076,.948),(.017,.975),(-.059,.97),(-.106,.931),(-.121,.863),
              (-.149,.762),(-.034,.747),(-.031,.898)],BLACK,.102)
        line([(-.106,.924),(.081,.931)],GOLDLEAF,.0065,.14)
        for u in range(4):
            line([(-.059-.012*u,.907),(-.066-.023*u,.769)],LAPIS,.003,.134)
        fill([(.013,.872),(.045,.884),(.069,.873),(.039,.861)],TUNIC,.133)
        f.ball([.045,.873,.151],[.008,.011,.009],BLACK,seg=8)
        f.ball([-.034,.836,.141],[.015,.021,.007],GOLDLEAF,seg=10)
        for j,shade2 in enumerate([LAPIS,GOLDLEAF,OCHRE,GOLDLEAF,LAPIS]):
            t=.099-j*.008
            line([(-.096,.757),(-.029,.767-t),(.038,.762-.98*t),(.094,.745)],shade2,.007,.14+j*.005)
        line([(-.092,.723),(-.17,.558),(-.184,.429)],matte,.018,.123)
        line([(-.181,.466),(-.182,.451)],GOLDLEAF,.021,.14)
        line([(.059,.728),(.137,.588),(.241,.668)],matte,.018,.138)
        line([(.181,.626),(.189,.634)],GOLDLEAF,.021,.147)
        if ind%2:
            line([(.24,.036),(.24,.822)],LAPIS,.006,.153)
            fill([(.182,.833),(.242,.929),(.304,.833),(.242,.788)],LAPIS,.178)
            line([(.216,.839),(.242,.901),(.268,.839)],GOLDLEAF,.006,.19)
        else:
            line([(.163,.679),(.307,.679)],GOLDLEAF,.009,.144)
            fill([(.186,.766),(.199,.701),(.221,.684),(.262,.69),(.281,.752),(.239,.783)],OCHRE,.169)
            for j in range(4):
                line([(.239,.767),(.194+.029*j,.816+.024*sin(j))],LAPIS,.007,.176)
            line([(.19,.737),(.279,.737)],GOLDLEAF,.005,.19)

def ornaments(m):
    # A procession of painted reeds, water and the sun at its meridian.
    for i in range(24):
        p=vec((i-11.5)*.576,5.953,.063)
        for j in range(3):
            u=.176*(j-1)
            m.poly([p-UP*.174,p+X*(u-.056)+UP*.124,p+X*u+UP*.2,p+X*(u+.056)+UP*.124],
                   LAPIS if j==1 else OCHRE)
    for n in range(2):
        p=[]
        for j in range(63):
            p.append([-7.12+j*.229,.223+.062*n+.051*(-1)**j,.048])
        m.tube(p,.018,LAPIS,MATTE,5)
    for i in range(2):
        sign=1 if i else -1
        for n in range(3):
            x=sign*(2.039+n*.24)
            y=1.18
            top=2.01+.58*abs(n-1)
            m.bars([x,y,.076],[x+sign*.088,top,.076],.021,LAPIS,MATTE,6)
            p=vec(x+sign*.088,top,.078)
            for dx in [-.16,.0,.16]:
                m.poly([p,p+vec(dx-.075,.231,.0),p+vec(dx,.345,.0),p+vec(dx+.075,.231,.0)],OCHRE if dx==0 else LAPIS)

def pavement(m,rail,distance):
    s=rail.distance(distance)
    with m.group(rail.place(s,.023)) as tile:
        for radius,size,col in [(1.07,.02,OCHRE),(1.22,.02,LAPIS),(2.1,.032,LAPIS),
                (2.2,.023,GOLDLEAF),(2.35,.011,OCHRE),(2.45,.018,LAPIS)]:
            a=np.linspace(0,TAU,129)
            v=np.stack([np.cos(a),0*a,np.sin(a)],-1)
            tile.grid(np.stack([v*(radius-size),v*(radius+size)],1),col,MATTE)
        for j in range(32):
            a=j*TAU/32
            v=vec(cos(a),0,sin(a))
            w=np.cross(v,UP)
            tile.poly([v*1.98,v*1.55+w*.125,v*1.26,v*1.55-w*.125],
                      LAPIS if j%2 else OCHRE)
            tile.poly([v*.34,v*.98-.084*w,v*.98+.084*w],OCHRE)
            tile.bars([v[0]*2.27,.0,v[2]*2.27],[v[0]*2.27,.003,v[2]*2.27],.044,OCHRE,MATTE,8)

def lintels(m,rail):
    # Shallow copper arc wings under the crossbeams of the gateway.
    for s in [1.2,22.,49.,74.]:
        for margin in [-1,1]:
            with m.group(shift(rail.point(s)+vec(1.76*margin,11.42,0.))) as a:
                for sign in [-1,1]:
                    for j in range(11):
                        base=sign*(1.05+j*.274)
                        upper=.45-.038*j
                        lower=-.65+.102*j
                        a.poly([[margin*.083,upper,base],[margin*.083,upper-.03,base+.29*sign],
                                [margin*.083,lower,base+.48*sign],[margin*.083,lower,base+.28*sign]],
                               [LAPIS,OCHRE,'477f7c'][j%3])
                a.bars([0,0,0],[.122*margin,0,0],.74,'dc8c35',GOLD,28)
                a.bars([.12*margin,0,0],[.16*margin,0,0],.51,'b43d25',MATTE,28)
                a.ring([.16*margin,0,0],.64,.045,'efbc5f',GOLD,'x',32,6)
    pavement(m,rail,37.32)
    pavement(m,rail,26.04)
