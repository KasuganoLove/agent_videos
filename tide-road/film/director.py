"""Camera blocking and light progression; focal lengths use vertical field of view."""
from math import radians
from geometry import *
from render import Sky, Shot, State
from route import *

def palette(era,t):
    if era>=10:
        from gallery import palette_for
        return palette_for(era,t)
    if era in (0,9):
        p=Sky(sun=(.36,.39,.72),skyTop='314961',horizon='fdd6a0',haze='e1ad76',
              shadowColor='544763',rayColor='ffb354',air='9d8a89',cloudLight='ffe0b4',cloudBase='805b51',
              cloudiness=.50,fog=.014,heat=1.32,glow=.56,exposure=-.32,power=1.6,hatch=.52,grain=.89)
    elif era==1:
        p=Sky(sun=(.64,.22,-.77),skyTop='297395',horizon='ffcf84',haze='edbe90',shadowColor='7892a3',
              rayColor='ffcd82',air='cc9b86',cloudBase='bb7460',cloudLight='ffdda4',deepWater='0a4962',shoalWater='26a3ad',
              cloudiness=.371,sunRadius=.079,heat=1.19,fog=.011,glow=.36,wind=.7,power=1.11,flare=.77)
    elif era==2:
        p=Sky(sun=(.53,.63,.573),skyTop='267f97',horizon='ffe0ac',haze='efc08d',shadowColor='8183a2',
              rayColor='ffdaa4',air='c1ac96',cloudBase='b6b6b3',cloudLight='f9e5c9',deepWater='245576',shoalWater='1e979d',
              cloudiness=.28,heat=.9,sunRadius=.051,fog=.018,glow=.24,wind=.35,power=.67,hatch=.43)
    elif era==3:
        p=Sky(sun=(.21,.43,-.91),skyTop='699696',horizon='eedfbd',haze='e2dfc8',
              shadowColor='8caaa9',rayColor='ffebbf',air='c2cfb8',outline='182e33',cloudBase='a6bcaf',cloudLight='f2edd1',
              deepWater='325c63',shoalWater='79998c',cloudiness=.54,sunRadius=.064,heat=.79,fog=.014,
              roughness=.39,glow=.0,wind=.49,power=0.,hatch=.0,ink=1.26,grain=.0,flare=0.)
    elif era==4:
        p=Sky(sun=(.46,.235,-.845),skyTop='274e7a',horizon='ffd2a5',haze='e8b49b',
              shadowColor='8390ab',rayColor='ffd1a0',air='a7acc0',outline='1c293a',cloudBase='b5888c',cloudLight='ffbea2',
              deepWater='143c6d',shoalWater='287892',cloudiness=.5,sunRadius=.071,heat=1.02,fog=.0095,wind=.76,
              roughness=.83,glow=.31,power=.88,hatch=.38,ink=1.18,halfTone=.47,grain=.69)
    elif era==5:
        p=Sky(sun=(.36,.46,-.79),skyTop='1d263e',horizon='8ca3ac',haze='7893a0',
              shadowColor='647c9a',rayColor='9ad4df',air='7991ab',outline='101e31',cloudBase='324b63',cloudLight='7b97a8',
              deepWater='102c44',shoalWater='265768',cloudiness=1.21,sunRadius=.04,heat=.2,fog=.026,
              roughness=1.54,glow=.46,wind=1.91,power=1.6,hatch=.44,exposure=-.36,grain=.79)
        pulse=max(np.exp(-abs(t-q)*18) for q in (73.91,74.063,77.73,77.87,78.0,81.6,84.61,84.76))
        p.lightning=float(pulse)
        p.exposure+=.94*float(pulse);p.flare=0.
        p.power=1.26+curve(t,[(78.4,.2),(79.,.0),(81.6,.76),(84.36,-.67),(84.68,-.16),(85.,-1.24),(86.,-.68),(86.4,-1.23),(88.8,-1.25)])
    elif era==6:
        p=Sky(sun=(.46,.34,-.855),skyTop='0d1d4a',horizon='466782',haze='284066',
              shadowColor='7285b0',rayColor='b1d3ff',air='aeb8cb',outline='131e3d',cloudBase='1c2e57',cloudLight='527e99',
              deepWater='0e2349',shoalWater='22426a',cloudiness=.07,sunRadius=.059,heat=.99,fog=.008,stars=1.32,
              roughness=.46,glow=.46,wind=.39,power=.022+1.42*ease(95.43,95.83,t)+1.14*np.exp(-abs(t-95.71)*7.),hatch=.51,ink=1.04,grain=.71)
    elif era==7:
        p=Sky(sun=(.60,.205,-.775),skyTop='15182c',horizon='df8678',haze='38426c',shadowColor='656d9a',rayColor='ff8764',
              air='989aca',cloudLight='bd7881',cloudBase='3c345d',deepWater='121732',shoalWater='1d4356',cloudiness=.5,
              fog=.013,sunRadius=.163,heat=1.46,roughness=.32,glow=.48,wind=.52,stars=.56,power=1.69,exposure=-.13,flare=.28)
    else:
        dawn=ease(134.4,139.33,t)
        def c(a,b):return mix(color(a),color(b),dawn)
        p=Sky(sun=norm([.73,.049+.146*dawn,-.605]),skyTop=c('293454','398dad'),horizon=c('c98281','fff1be'),haze=c('6c6574','ffdaa1'),
              shadowColor=c('646d91','95adb7'),rayColor=c('ffa569','ffdc96'),air=c('8791b1','e4c49a'),cloudLight=c('da9380','ffda9d'),
              cloudBase=c('5f5374','e69466'),deepWater=c('14243f','174969'),shoalWater=c('46436a','359fa2'),
              cloudiness=.55,sunRadius=.067,heat=.66+.62*dawn,fog=.012-.0047*dawn,roughness=.71,glow=.53-.16*dawn,wind=.84,
              stars=.58*(1-dawn),power=1.44-1.32*ease(132.14,132.71,t),exposure=-.18+.14*dawn)
    return p

from camera import camera_at, shotStarts
