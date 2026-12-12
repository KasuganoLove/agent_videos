"""A painted wall for the breath between two strokes of the harp.
The cartouches are original visual rebuses. Bird, wheel, measure and approval.
"""
from panel import *
from procession import bearer

P='efcc8b';LIGHT='f8dea0';INDIGO='1f4958';NILE='318585';K='2d2729';G='e8a738';R='a84328'
def cartouche(m,x,y,sign):
    with m.group(shift([x,y,.05])@scale([sign,1.,1.])) as g:
        for off,size,c in [(0,.32,INDIGO),(.007,.29,G),(.016,.257,LIGHT)]:
            slab(g,0.,0.,off,.001+size*2,1.74,c)
            for dy in [-.865,.865]:dot(g,(.0,dy),size,size,c,off+.012,depth=.017)
        slab(g,.0,-1.196,.029,.77,.053,INDIGO)
        for y in [-.517,-.018,.523]:slab(g,0,y,.054,.49,.013,R)
        z=.094
        # A hook and a full pouch in profile
        petal(g,[(-.144,.591),(-.181,.713),(-.153,.908),(-.069,.91)],
              [.044,.068,.049,.043],INDIGO,z)
        dot(g,(-.106,.89),.092,.077,INDIGO,z+.007)
        dot(g,(-.099,.913),.027,.026,LIGHT,z+.028)
        dot(g,(-.091,.916),.013,.013,K,z+.033)
        region(g,[(-.055,.91),(.218,.873),(.214,.847),(.12,.744),(.047,.734),(-.026,.767)],R,z+.019,K,.009)
        line(g,[(-.064,.887),(.198,.87),(.221,.845)],.014,G,z+.04)
        ring(g,.0,.246,.182,.023,INDIGO,z)
        for a in np.arange(6)*TAU/6:
            line(g,[(.0,.246),(.164*cos(a),.246+.164*sin(a))],.011,INDIGO,z+.02)
        dot(g,(0,.246),.041,.041,R,z+.036)
        # The inspector's measuring rod
        line(g,[(-.17,-.39),(-.17,-.159),(.18,-.159),(.18,-.408)],.022,INDIGO,z,0)
        for j in range(4):
            xx=-.109+.071*j
            line(g,[(xx,-.168),(xx,-.27-.041*(j%2))],.013,R,z+.018)
        line(g,[(-.132,-.394),(.138,-.394)],.017,R,z+.012)
        # Feather made of individual cuts
        for j in range(7):
            line(g,[(-.118+.031*j,-.901+.043*j),(-.063+.03*j,-.96+.054*j)],.022,NILE,z)
        line(g,[(-.169,-.981),(.161,-.555)],.014,INDIGO,z+.02)
        dot(g,(-.119,-.631),.069,.068,R,z+.013)

def drawing(world):
    rail=world.route
    p=rail.sample(rail.distance(30.12))+vec(.156,.0,-1.84)
    with world.solids.group(shift(p)) as g:
        slab(g,.0,1.26,-.105,12.26,5.59,P)
        # Red square underdrawing is visible behind the gold regalia.
        for j in range(-20,21):slab(g,.301*j,1.5,-.07,.006,3.26,'d49a60')
        for j in range(11):slab(g,0.,j*.301,-.061,12.26,.006,'d99f5d')
        for y in [.085,2.956]:
            frieze(g,y,-.012,-6.,6.,.246,2,(INDIGO,G,NILE))
            slab(g,0.,y-.171,-.017,12.22,.022,R)
            slab(g,0.,y+.169,-.017,12.22,.027,R)
        for j in [-1,1]:
            cartouche(g,j*2.226,1.548,-j)
            with g.group(shift([j*3.734,-.747,.117])@scale([.917,.884,1])) as s:
                bearer(s,0,-j,1 if j==1 else 2,R)
            with g.group(shift([j*5.28,-.747,.117])@scale([.917,.884,1])) as s:
                bearer(s,0,-j,2 if j==1 else 1,INDIGO)
            for k in range(7):
                dot(g,(j*(.735+.162*k),2.707),.047,.045,INDIGO,.06)
                dot(g,(j*(.735+.162*k),2.707),.024,.024,G,.084)
                yy=.33+.046*sin(k*2.)
                line(g,[(j*(.735+.162*k),yy),(j*(.81+.162*k),yy+.156),(j*(.884+.162*k),yy)],
                     .014,INDIGO,.053,0)
        for y in [1.47,2.16]:
            for j in [-1,1]:
                x=j*1.615
                line(g,[(x-.093,y),(x+.093,y)],.007,R,.003)
                line(g,[(x,y-.093),(x,y+.093)],.007,R,.003)
