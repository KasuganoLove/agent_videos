"""Han stone. Horses in low relief pass behind a double register of chipped ink."""
from panel import *

C='e9e9e9'
S='bdbdbd'
I='111111'
def steed(m):
    # The white taper of a trotting horse pressed into the black ground.
    region(m,[(-.79,.169),(-.66,.28),(-.51,.323),(-.12,.229),(.32,.314),(.53,.641),(.673,.835),(.803,.811),
            (.759,.714),(.908,.574),(1.09,.476),(1.09,.371),(.972,.324),(.745,.403),(.662,.397),
            (.646,.191),(.531,-.052),(.34,-.171),(.059,-.211),(-.452,-.17),(-.674,-.106)],C)
    dot(m,(-.536,.066),.287,.246,C,.0)
    region(m,[(.528,.608),(.606,.934),(.691,.794),(.835,.962),(.808,.71)],C)
    for j in range(5):
        h=.024*j
        petal(m,[(.692,.806-h),(.401,.743-h*1.3),(.172,.441-h),(-.18+h,.399-h)],[.011,.018,.032,.001],C,.014)
    for j in range(4):
        petal(m,[(-.679,.217),(-.92,.183-j*.054),(-.999,-.137-.08*j),(-1.32,-.39-.071*j)],
              [.026,.067,.049,.002],S if j==2 else C,.0)
    dot(m,(.794,.645),.027,.024,I,.024)
    for s in [-1.,1.]:
        line(m,[(.68+s*.025,.631),(.726+s*.021,.417),(.955,.351)],.008,I,.023)
        line(m,[(-.453+s*.026,.28),(-.368+s*.025,.023),(-.441+s*.029,-.149)],.011,I,.022)
    for j in range(8):dot(m,(-.251+j*.083,.154),.026,.026,I,.026)
    line(m,[(-.751,.062),(-.122,.048),(.586,.066),(.979,.338)],.011,I,.024)
    line(m,[(.824,.481),(.964,.34),(.974,.484)],.008,I,.027,0)
    line(m,[(.328,.315),(.38,.132),(.238,-.16)],.01,I,.026)
    line(m,[(-.12,.21),(.12,.198),(.141,.276),(.061,.375),(-.143,.345)],.012,I,.022,0)
def official(m):
    dot(m,(.0,1.02),.092,.134,C,.009)
    region(m,[(-.119,1.097),(-.119,1.172),(-.172,1.286),(.094,1.212),(.142,1.099)],C)
    region(m,[(-.065,.937),(.162,.848),(.233,.67),(.336,.38),(.136,.461),(.154,.067),(.313,-.031),(-.27,.008),
              (-.167,.385),(-.27,.34),(-.151,.83)],C)
    region(m,[(.088,1.08),(.139,1.007),(.095,.995)],C,.021)
    dot(m,(.059,1.047),.014,.012,I,.028)
    line(m,[(-.16,.837),(.057,.596),(.089,.84)],.013,I,.033,0)
    line(m,[(-.216,.124),(.167,.084)],.012,I,.031)
    line(m,[(-.135,.452),(-.011,.299),(.136,.422)],.012,I,.031)
    line(m,[(-.139,.664),(.12,.516),(.286,.722),(.462,.743)],[.033,.044,.031,.018],C,.023)
    line(m,[(.428,1.117),(.452,.803),(.475,.034)],.015,C,.009)
    for k in range(4):
        line(m,[(-.14+.06*k,.411),(-.222+.09*k,.023)],.007,I,.035)
def cab(m):
    slab(m,.04,.41,0.,1.261,.148,C)
    slab(m,.04,.408,.028,1.17,.047,I)
    slab(m,-.471,.661,0.,.083,.42,C)
    line(m,[(.034,.42),(.012,1.714)],.033,C,.001)
    region(m,[(-1.09,1.438),(-.635,1.661),(-.062,1.76),(.113,1.779),(.635,1.65),(1.03,1.438)],C)
    line(m,[(-1.098,1.39),(-.43,1.428),(.994,1.405)],.018,C,.0)
    for i in range(-7,8):
        line(m,[(.016,1.73),(i*.138,1.45)],.007,I,.024)
    dot(m,(0.,1.792),.063,.108,C)
    for sign in [-1,1]:
        for k in range(4):
            x=(.963-.043*k)*sign
            line(m,[(x,1.42),(x-.022*sign,1.284),(x-.072*sign,1.164+.027*k)],.011,C)
    with m.group(shift([-.024,.475,.006])@scale(.726)) as a:official(a)
    line(m,[(.374,.922),(1.423,.89),(2.695,1.225)],.01,C,-.023)
    line(m,[(.383,.399),(1.472,.749),(2.49,.898)],.029,C,-.022)
    line(m,[(.615,.416),(.781,.982),(1.239,1.32)],.014,C)
    # Small running attendants.
    for j in [0,1]:
        with m.group(shift([-1.53-.72*j,-.336,.04])@scale([.716,.974,1.])) as a:official(a)

def parade(world):
    m=world.solids
    r=world.rng
    slab(m,19.,1.3,-3.79,132.,20.,I)
    frieze(m,3.66,-3.64,-15.,63.,.357,1,[I,S,C])
    frieze(m,4.11,-3.63,-15.,63.,.394,0,[S,I,C])
    frieze(m,-.048,-3.67,-15.,63.,.18,2,[S,I,C])
    for i in range(-2,16):
        x=i*4.19
        # Seals and animals on a receding register.
        for j in range(3):
            at=vec(x+.77*j,2.83+.092*cos(j+i*.81),-3.679)
            with m.group(shift(at)@scale(.381)) as bird:
                petal(bird,[(-.63,.12),(.0,.04),(.54,.25),(.89,.214)],[.0,.147,.075,.002],S)
                for k in range(3):
                    petal(bird,[(0.,.069),(-.18,.31+k*.121),(-.59,.51+k*.21)],[.09,.089,.0],C)
                line(bird,[(-.12,.016),(-.431,-.38)],.019,C)
        for j in range(9):dot(m,(x+j*.061,3.32),.014,.014,S,-3.65)
    for j,x in enumerate([-12.,-4.,4.2,12.7,21.1,29.65,38.3,46.77]):
        # Carriages and outriders move at their own speeds, with actual rocking
        # axles and a separate two-beat trot. The pelican overtakes each group.
        def driver(t,_,x=x):
            phase=t-world.route.start
            return shift([x+2.52*phase,.496+.016*sin(phase*9.96),-1.84])
        with world.animated(('coach',j),driver) as body:cab(body)
        def axle(t,_,fn=driver):
            return fn(t,0)@rz(-2.52*(t-world.route.start)/.443)
        with world.animated(('axle',j),axle) as rim:
            dot(rim,(0.,0.),.461,.461,I,.033)
            for size in [.457,.415,.098]:ring(rim,0.,0.,size,.012,C,.057)
            for i in range(24):
                a=i*TAU/24
                line(rim,[(.047*cos(a),.047*sin(a)),(.412*cos(a),.412*sin(a))],.0091,C,.058)
            dot(rim,(0.,.0),.078,.078,C,.071)
        def animal(t,_,fn=driver):
            a=(t-world.route.start)*9.96
            return fn(t,0)@shift([1.972,.412+.038*sin(a),.045])@scale(.826)@rz(.061*cos(a))
        with world.animated(('horse',j),animal) as b:steed(b)
        for leg in range(4):
            f=1 if leg<2 else -1;sign=1 if leg%2 else -1
            def gallop(t,local,fn=animal,k=f,s=sign):
                phase=sin(4.98*local)*k*s
                return fn(t,0)@shift([k*.451-.03,.103,.041*s])@rz(phase*.55)
            with world.animated(('leg',j,leg),gallop) as limb:
                col=C if sign>0 else S
                line(limb,[(0.,.0),(.087*f,-.43),(.017*f,-.69),(-.101*f,-1.044),(.007*f,-1.083)],
                           [.116,.067,.037,.026,.056],col)
    classic_road(m,world.route,I,'edede0',S)
    for j in range(520):
        s=r.uniform(-9,53);z=r.choice([-1,1])*r.uniform(.32,1.56)
        m.bars([s,.007,z],[s+r.uniform(.023,.121),.007,z],.0038,S,CUT,5)
