from vestments import *
def attire(m,rig,e):
    if e==25:
        with m.group(bone=rig.get('head')) as a:
            a.ball([.09,2.207,0],[.372,.033,.273],'132533',CLOTH,rz(-.057),seg=29)
            a.loft([[.081,2.189,0,.238,.186],[.069,2.276,0,.206,.184],
                 [.073,2.391,0,.168,.157],[.051,2.403,0,.092,.12]],'172e36',CLOTH,'y',24,3)
            a.ring([.076,2.261,0],.201,.025,'a23519',CLOTH,'y',26,7)
            for s in [-1,1]:
                a.ball([.267,2.056,.212*s],[.132,.086,.041],'12202d',DARK,seg=19)
                a.tube([[-.07,2.078,.135*s],[.098,2.083,.213*s],[.258,2.08,.223*s]],.016,'15222b',DARK,7,3)
                a.bars([.21,2.09,.25*s],[.25,2.128,.251*s],.007,'97c7bf',ENAMEL,7)
        with m.group(bone=rig.get('body')) as a:
            a.loft([[-.656,1.334,0,.123,.206],[-.423,1.313,0,.276,.284],[-.218,1.325,0,.324,.286],
                   [.024,1.392,0,.221,.284],[.095,1.413,0,.131,.246]],'103343',CLOTH,'x',29,4)
        return
    if e==23:
        from feed import courier
        return courier(m,rig)
    if e in (21,22):
        from screenage import messenger,vapor
        return (messenger if e==21 else vapor)(m,rig)
    if e in (18,19):
        from electric import silhouette
        return silhouette(m,rig)
    if e==17:
        from fjord import costume
        return costume(m,rig)
    if e==16:
        from leather import puppet
        return puppet(m,rig)
    if e==14:
        from garden import costume
        return costume(m,rig)
    if e==13:
        from codex import rider
        return rider(m,rig)
    if e==12:
        from river import costume
        return costume(m,rig)
    if e==0:
        with m.group(bone=rig.get('head')) as a:
            for k in range(4):
                taper(a,[[.18,2.19,0],[-.03,2.273+.01*k,.052],[-.29+.068*k,2.20+.117*k,.18]],.034,'592517')
        with m.group(bone=rig.get(('wing',1))) as a:
            for k in range(9):
                j=k/9
                taper(a,[[-.02-.02*k,1.49,.312],[-.27-.056*k,1.43,.343],[-.38-.059*k,1.223+j*.212,.32]],.014,'e3a565')
