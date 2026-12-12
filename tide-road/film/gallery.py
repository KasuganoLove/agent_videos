from props import *
from render import Sky

def palette_for(e,t):
    if e==24:
        return Sky(sun=(.56,.73,.39),skyTop='0a1925',horizon='0a1925',haze='0a1925',cloudiness=.0,
                   heat=0.,flare=0.,ink=.0,hatch=.0,grain=.0,fog=.0,glow=.14,power=.0)
    if e in (20,21):
        return Sky(sun=(.4,.86,.51),skyTop='235898' if e==20 else '817ce5',horizon='95f9e9' if e==20 else 'ffe2f1',haze='98dfff',
                   shadowColor='a1a4d3',air='f7ebda',cloudiness=.0,heat=.0,flare=.0,ink=1.,hatch=.0,grain=.0,
                   fog=.0,glow=.0,power=.77)
    if e==22:
        return Sky(sun=(.51,.3,.6),skyTop='491478',horizon='ff68b2',haze='c447a3',shadowColor='6575ed',
                   air='6dd7da',rayColor='ff629c',cloudiness=.0,heat=0.,flare=.0,ink=.79,hatch=.0,grain=.27,
                   fog=.012,glow=.53,power=1.63)
    if e==23:
        return Sky(sun=(.247,.832,.322),skyTop='2c98e8',horizon='ffe1b1',haze='e1d6ca',shadowColor='8184ac',
               deepWater='156d96',shoalWater='3fbabe',cloudiness=.243,heat=1.09,flare=.29,
               ink=.91,hatch=.0,grain=.23,fog=.018,glow=.34,power=1.11)
    if e in (18,19):
        return Sky(sun=(.44,.54,.76),skyTop='131414',horizon='110e0e',haze='251c14',shadowColor='867c6f',
                   cloudiness=.0,heat=0.,flare=0.,ink=.42,hatch=.0,grain=.52,fog=.0,glow=.0,power=.0)
    if e==17:
        return Sky(sun=(-.021,.21,-.86),skyTop='c6281d',horizon='f99c42',haze='704138',shadowColor='6a3b4c',
            deepWater='111e36',shoalWater='1a4c57',roughness=.66,cloudiness=.0,heat=.46,flare=.26,
            rayColor='ff9321',air='b98466',ink=1.39,hatch=.31,grain=.941,fog=.015,glow=.16,power=.86)
    if e==14:
        return Sky(sun=(-.47,.49,.63),skyTop='449788',horizon='edc689',haze='dbb781',shadowColor='857043',
                 cloudiness=.21,heat=.73,flare=.19,ink=.82,hatch=.0,grain=.57,fog=.016,glow=.11,power=.69)
    if e==16:
        return Sky(sun=(.081,.058,.99),skyTop='ce782a',horizon='fec56b',haze='b6580f',shadowColor='45261a',cloudiness=.0,
                   heat=0.,flare=0.,ink=.4,hatch=.0,grain=1.05,fog=.0,glow=.17,power=.0)
    if e==12:
        return Sky(sun=(-.18,.81,.56),skyTop='b9c6b0',horizon='e8dab8',haze='e2d2ac',shadowColor='818976',air='c4ad88',
                 deepWater='4d7664',shoalWater='849572',roughness=.32,cloudiness=.22,heat=.49,flare=.19,ink=1.17,hatch=.14,grain=.77,fog=.023,glow=.13,power=.38)
    if e==13:
        return Sky(sun=(-.67,.42,.41),skyTop='d99568',horizon='e8dab8',haze='e2d2ac',shadowColor='9a6d41',
                 cloudiness=.0,heat=.0,flare=.0,ink=.93,hatch=.0,grain=.92,fog=.0,glow=.05,power=.39)
    if e in (10,11,15):
        return Sky(sun=(.24,.81,-.73),skyTop='f8f8f8',horizon='fafafa',shadowColor='777777',air='bdbdbd',
                  cloudiness=.0,heat=.0,flare=.0,ink=1.,hatch=.0,grain=.0,fog=.0,glow=.0,power=.0)
    return Sky()

def make(world):
    e=world.route.era
    m=world.solids
    if e==24:
        from writing import DIM
        m.bars([-96,.0,-.11],[240,.0,-.11],.007,DIM,59,6,aux=.001)
        return
    if e==25:
        from press import setup
        return setup(world)
    if e==0:
        from desert import sahara
        return sahara(world)
    if e==10:
        from rubbing import parade
        return parade(world)
    if e in (11,15):
        from inkworld import ink_line,sparse
        return (ink_line if e==11 else sparse)(world)
    if e==12:
        import river
        return river.make(world)
    if e==13:
        import codex
        return codex.make(world)
    if e==14:
        import garden
        return garden.make(world)
    if e==16:
        import leather
        return leather.make(world)
    if e==17:
        import fjord
        return fjord.scream(world)
    if e in (18,19):
        import electric
        return electric.make(world)
    if e==20:
        import bitroad
        return bitroad.make(world)
    if e in (21,22):
        from screenage import chat,sunset
        return (chat if e==21 else sunset)(world)
    if e==23:
        import feed
        return feed.street(world)
    roadbed(m,world.route)
