"""A pair of red-crowned cranes passes the messenger in the mountains."""
from geometry import *
from courier import flight_feather

WHITE='f1eed9'
BLACK='243343'

def trunk(m):
    m.loft([[-.62,-.039,0,.014,.031],[-.41,.031,0,.085,.12],[-.13,.035,0,.136,.131],
            [.123,.051,0,.096,.084],[.225,.039,0,.052,.049]],WHITE,FEATHER,'x',22,4)
    m.tube([[.134,.057,0],[.291,.036,0],[.39,.051,0],[.46,.084,0],[.71,.124,0],[.782,.13,0]],
           [.077,.046,.039,.042,.032,.034],BLACK,FEATHER,10,5)
    m.tube([[.078,.127,0],[.277,.082,0],[.395,.089,0],[.62,.143,0],[.781,.17,0]],
           [.025,.019,.012,.008,.005],WHITE,FEATHER,8,5)
    for s in [-1,1]:
        m.tube([[-.19,-.046,s*.05],[-.53,-.066,s*.04],[-.86,-.059,s*.028],[-1.155,-.094,s*.032]],
               [.028,.016,.009,.003],BLACK,FEATHER,7)
        for j in range(2):
            m.bars([-1.05,-.082,s*.032],[-1.166,-.086-.037*j,s*.027],.007,BLACK,FEATHER,5,.002)
        for j in range(3):
            flight_feather(m,[-.281,.054,s*.044],[-.714+.067*j,-.013+.036*j,s*(.034*j+.031)],.054,.018,BLACK,up=Z,bow=.01)
    m.ball([.771,.135,0],[.082,.062,.055],WHITE,FEATHER,seg=15)
    m.ball([.772,.176,0],[.058,.027,.046],'d53419',FEATHER,seg=14)
    m.bars([.823,.139,0],[1.115,.122,0],.023,'986439',FEATHER,9,r2=.002)
    for s in [-1,1]:
        m.ball([.805,.142,s*.049],.012,BLACK,DARK,seg=8)

def pinions(m,s):
    m.tube([[.013,.063,.056*s],[.13,.092,.285*s],[.203,.221,.53*s],[.158,.237,.882*s],[.093,.156,1.034*s]],
           [.113,.084,.06,.037,.01],WHITE,FEATHER,10,4)
    for i in range(16):
        t=i/15
        y=.086+.105*sin(2.71*t)
        a=vec(.08+.08*sin(pi*t),y,.086*s+t*.859*s)
        b=vec(-.58+.374*t*t,.014+.176*sin(pi*t),(.12+1.02*t)*s)
        flight_feather(m,a,b,.084,.023,BLACK if i<11 else 'dcdac5',up=Z,bow=.014,seg=7)
        flight_feather(m,a+UP*.039,mix(a,b,.57)+UP*.035,.079,.022,WHITE,up=Z,seg=6)
    for i in range(6):
        t=i*.2
        flight_feather(m,[.113,.188,.825*s],[.08-.351*t,.108+.022*t,(1.246-.071*t)*s],.072,.016,WHITE,up=X,bow=.009,seg=7)

def companions(world):
    r=world.route
    for j in range(3):
        def fly(t,j=j):
            if j<2:
                a=t-42.6
                p=vec(20.6+7.375*a-j*3.16,5.22+.47*sin(t*.9+j)+j*.83,10.4-.41*a-1.56*j)
                angle=.056
            else:
                lead=5.28+2.14*(t-50.4)
                d=r.distance(t+r.shift)+lead
                p=r.point(d,-3.23-.47*sin(t*1.31),3.76+.29*sin(t*1.1))
                angle=-atan2(*r.axes(d)[0][[2,0]])
            return shift(p)@ry(angle)@rz(.027*sin(t*.9+j))@rx(.21*cos(.76*t+j))@scale(1.04 if j<2 else .851)
        with world.animated(('crane',j),lambda t,_,fn=fly:fn(t)) as m:trunk(m)
        for side in [-1,1]:
            def beat(t,_,fn=fly,s=side,j=j):
                power=.51+.5*cos(t*1.37+j*1.7)
                phase=.06+(.22+.36*power)*sin(t*6.57+j*1.7)
                return fn(t)@pivot([0,.06,.052*s],rx(-s*phase))
            with world.animated(('crane',j,side),beat) as m:pinions(m,side)
