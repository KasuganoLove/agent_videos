"""The Tide Road – the gallery edition, 117 bars for a travelling lantern.

Written in concert pitch. The rolled fourth and the three-note falling answer
are heard in the cave, the mountain pass, the flight and the final arrival.
"""
from studio import *
from time import perf_counter

# Root, two inner voices and a top note. Common notes stay in place while the
# bass turns through the cycle. The last cadence exchanges F natural for F#.
H={
 'D':(38,45,53,57,64), 'F':(41,48,53,57,60), 'Bb':(34,46,53,57,62),
 'B':(35,47,54,59,62), 'G':(31,43,50,55,59), 'Gm':(31,46,50,55,62),
 'C':(36,43,52,55,62),'A':(33,45,52,57,61),'As':(33,45,52,57,62),
 'Eb':(39,46,51,55,62),'Ds':(38,45,50,55,62),'DmC':(36,45,50,53,62),
 'Fa':(33,45,53,57,60),'AM':(33,45,52,56,61),'GM':(31,43,50,59,62),
 'DM':(38,45,54,57,62),'Em':(40,47,52,55,62),'D2':(26,45,50,54,64),
 'A7':(33,43,52,57,61),'E':(40,47,52,56,62),'Fsh':(30,45,50,54,62)
}

# Phrase A: two pickups above the note that the bass holds.
A=[
 [(0,62,1.42),(1.5,69,.49),(2,74,1.42),(3.5,72,.50)],
 [(0,69,1.79),(2,65,.86),(3,67,.48),(3.5,69,.48)],
 [(0,70,1.36),(1.5,69,.48),(2,65,.73),(2.75,62,.20),(3,65,.95)],
 [(0,64,1.39),(1.5,62,.47),(2,60,1.28),(3.5,57,.46)]
]
B=[
 [(0,62,.82),(1,65,.47),(1.5,69,1.31),(3,72,.96)],
 [(0,74,1.28),(1.5,77,.45),(2,76,.96),(3,72,.96)],
 [(0,70,1.9),(2,74,.89),(3,72,.48),(3.5,70,.49)],
 [(0,69,2.28),(2.5,65,.47),(3,64,.39),(3.5,61,.46)]
]
SUN=[
 [(0,62,1.34),(1.5,69,.47),(2,74,1.37),(3.5,76,.43)],
 [(0,78,1.86),(2,76,.77),(3,74,.42),(3.5,71,.42)],
 [(0,69,1.48),(1.5,71,.47),(2,74,.69),(2.75,76,.22),(3,78,.88)],
 [(0,76,1.32),(1.5,74,.42),(2,69,1.25),(3.5,66,.46)]
]

def compose():
    o=Orchestra()
    # Retain the original cue numbers for the coastal suite. New material is
    # scored in absolute bar numbers in interludes.py.
    def advance(bar):
        return bar+(0 if bar<16 else 6 if bar<24 else 23 if bar<43 else 50)
    def n(bar,*args,**kwargs):o.note(advance(bar),*args,**kwargs)
    t0=perf_counter()
    def status(bar):
        print(f'Coastal suite {bar}/62 bars · {len(o.events)} notes · {perf_counter()-t0:.1f} s',flush=True)
    def chord(bar,name,amount,texture='strings',span=4.,at=0.,up=0):
        base,tenor,a,b,c=H[name]
        if texture=='strings':
            for inst,note,amp,pan in [('bass',base,.66,.27),('vc',tenor,.75,.17),('vla',a,.63,-.10),
                                      ('vln',b,.61,-.41),('vln',c,.56,-.05)]:
                n(bar,at,inst,note+up,span-.07,amount*amp,pan)
        if texture=='brass':
            for inst,note,amp,pan in [('tuba',base,.71,-.05),('bones',tenor,.75,.16),
                                      ('horn',a,.67,.29),('horn',b,.67,.47)]:
                n(bar,at,inst,note+up,span-.18,amount*amp,pan)
        if texture=='choir':
            for note,amp,pan in [(a,.69,-.31),(b,.64,.38),(c,.69,-.49),(tenor,.52,.16)]:
                n(bar,at,'voice',note+up,span+.12,amount*amp,pan)
    def melody(bar,part,voice,touch,octave=0,pan=None,scale=1.0,start=0.,extra=0.):
        for beat,note,duration in part:
            a=(.65 if duration<.34 else .84 if duration<.6 else 1.)*(1.08 if beat==0 else 1.)
            n(bar,start+beat,voice,note+12*octave,duration*scale+extra,a*touch,pan)
    def arp(b,name,voice,amp,fast=False,reverse=False):
        root,ten,a,fifth,top=H[name]
        v=[ten,a,fifth,top,a+12,top,fifth,a]
        if reverse:v=[ten,top,fifth,a,ten+12,top,a+12,top]
        if fast:v=[ten,a,top,fifth,top,a+12,fifth,top+12,ten+12,top,fifth,a,top,a+12,top,fifth]
        for j,note in enumerate(v):
            gain=amp*(1.1 if j%4==0 else .80 if j%2 else .94)
            n(b,j*4/len(v),voice,note+12*(voice=='harp'),.91 if not fast else .52,gain)
    def ostinato(b,name,touch=1.,lift=0,high=True,double=False):
        root,ten,a,fifth,top=H[name]
        group=[root,ten,ten,a,root,ten,fifth,ten]
        if double:group=[root,ten,ten,a,root+12,ten,a,ten,root,ten,fifth,ten,root+12,a,ten,fifth]
        for j,note in enumerate(group):
            amplitude=touch*(1. if j%4==0 else .49 if j%2 else .79)
            n(b,4*j/len(group),'chop',note+lift,.31 if not double else .235,amplitude*.44,.35)
            if high and j%2==1:
                n(b,4*j/len(group),'bow',[a+12,fifth+12,top+12,fifth+12][(j//2)%4],.30,amplitude*.43,-.45)
    def low(b,h,v):
        for beat,amp in [(0,1.),(1.50,.39),(2.50,.65),(3.50,.29)]:
            n(b,beat,'timps',H[h][0],1.63,v*amp,precise=True)
        n(b,0,'boom',57,2.13,v*.75,-.05,precise=True)
    def pickup(b,weight=1.):
        for i in range(6):
            n(b,2.5+i*.25,'snap',59+i%2,.41,(.083+.038*i)*weight,pan=-.28)
        n(b,3.5,'low',61,1.2,.44*weight)
    def accent(b,amp=1.):
        n(b,0,'clang',58,5.1,.43*amp,-.18,precise=True)
        n(b,0,'low',57,4.1,.76*amp,.0,precise=True)

    # 00:00 · A mark on the wall. Low instruments breathe in the cave.
    n(0,.16,'bass',38,7.28,.30,.24)
    n(0,.36,'vc',45,4.63,.25,.13)
    n(0,.78,'harp',74,3.44,.36,-.35)
    n(0,2.32,'harp',69,2.62,.24,.30)
    n(1,.38,'reed',62,2.8,.38)
    n(1,1.54,'piano',50,4.,.24)
    n(1,2.16,'piano',57,2.,.29)
    n(1,2.77,'piano',62,2.,.31)
    status(2)
    for i,name in enumerate(['D','F','Bb','As']):
        b=2+i
        chord(b,name,.28+i*.036)
        n(b,0,'piano',H[name][0]+12,3.8,.28)
        n(b,2,'harp',H[name][4]+12,2,.32)
        if i<2:melody(b,A[i],'vc',.44,-1)
        else:melody(b,A[i],'horn',.36,-1)
        for k in range(2+i):
            n(b,.50+k*.5,'pizz',H[name][1]+(k%2)*7,.58,.14+.034*i)
    n(5,2.05,'horn',57,1.94,.40)
    n(5,2.48,'trem',64,1.52,.26)
    for k in range(10):n(5,2.7+k*.12,'timps',45,.63,.025+.025*k)
    status(6)

    # 00:14.4 · The first sun. Horns present the full theme while the
    # violins articulate the fifth above the low string motor.
    accent(6,.79)
    for i,name in enumerate(['D','F','Bb','C']):
        b=6+i
        chord(b,name,.56)
        chord(b,name,.39,'brass',2.80)
        melody(b,A[i],'horn',.76,-1)
        melody(b,A[i],'vln',.64)
        ostinato(b,name,.84)
        arp(b,name,'harp',.139,reverse=i%2)
        low(b,name,.54 if i%2==0 else .36)
    status(10)
    # 00:24 · Ornamental low reeds over double-tongued brass and skin drums.
    for i,name in enumerate(['D','Eb','D','Bb','Gm','A']):
        b=10+i
        chord(b,name,.299)
        low(b,name,.54 if i!=2 else .22)
        ostinato(b,name,.79 if i!=2 else .29,high=False)
        fragment=[[(0,62,.95),(1,65,.46),(1.5,69,.87),(2.5,70,.18),(2.74,69,.21),(3,65,.95)],
                  [(0,63,1.30),(1.5,67,.48),(2,70,.88),(3,67,.42),(3.5,63,.49)],
                  [(0,62,1.54),(1.5,61,.16),(1.68,62,.28),(2,57,1.68)],
                  [(0,65,.85),(1,70,1.42),(2.5,69,.47),(3,65,1.)],
                  [(0,67,.79),(1,62,1.38),(2.5,58,.42),(3,62,.95)],
                  [(0,64,.9),(1,69,1.23),(2.5,67,.47),(3,61,.77)]][i]
        melody(b,fragment,'oboe',.418 if i!=2 else .215,0,.08)
        melody(b,fragment,'vc',.41,-1,.3)
        melody(b,fragment,'harp',.40 if i!=2 else .56,1,-.27,1.55)
        for j in [0,1.5,3]:
            n(b,j,'horns',H[name][1],.68,.301 if i!=2 else .121)
            n(b,j,'tamb',61,.86,.039 if i!=2 else .007)
        for j in range(8):n(b,.25+.5*j,'shaker',58+j%2,.23,.048 if j%2==0 else .027)
        if i in [2,5]:n(b,3.,'metal',55,1.73,.144)
    status(16)

    # 00:52.8 · Long mountain spans. The wheel pulse drops out to leave
    # the air in a solo flute, followed by an independent violin answer.
    n(16,0,'gong',63,6.,.29,-.23)
    stream=[
        [(0,69,1.49),(1.5,74,.48),(2,76,1.32),(3.5,74,.32)],
        [(0,69,2.28),(2.6,67,.29),(3,65,1.2)],
        [(.12,62,2.65),(3.33,60,.54)],
        [(0,62,2.6),(3,65,.5),(3.5,67,.46)],
        [(0,69,1.81),(2,74,.23),(2.25,76,.71),(3,77,.91)],
        [(0,76,1.43),(1.5,74,.41),(2.12,69,1.77)],
        [(0,67,.87),(1,65,.40),(1.5,62,1.36),(3,60,.81)],
        [(0,62,2.64),(3,69,.86)]]
    for i,name in enumerate(['D','Fa','Bb','Gm','D','C','Bb','As']):
        b=i+16
        chord(b,name,.22+.025*i)
        melody(b,stream[i],'flute' if i<4 else 'solo',.62 if i<4 else .52)
        if i>=4:melody(b,stream[i],'flute',.29)
        tones=H[name]
        for j in range(4):
            n(b,j+.07*(j%2),'harp',[tones[0]+12,tones[1]+12,tones[4]+12,tones[3]+12][j],1.99,.31 if j==0 else .22)
        if i in [0,4,6]:n(b,2,'glock',stream[i][0][1]+12,2.38,.155)
        if i>=5:ostinato(b,name,.58)
        if i in (1,2,3):
            reply=[[(.55,62,1.96),(3.,57,.87)],[(2.67,58,1.15)],[(0.,55,1.9),(2.65,58,.56),(3.35,62,.68)]][i-1]
            melody(b,reply,'reed',.23,pan=.39)
    status(24)

    # 00:57.6 · Indigo. Dance set against the three-part pattern in the bass.
    for i,name in enumerate(['F','C','Bb','As','D','A7']):
        b=i+24
        chord(b,name,.36)
        mel=B[i%4] if i!=5 else [(0,76,1.4),(1.5,73,.47),(2,69,.86),(3,67,.47),(3.5,61,.48)]
        melody(b,mel,'vln',.64)
        melody(b,mel,'horn',.37,-1)
        for j in range(8):
            note=H[name][[1,2,3,2][j%4]]
            n(b,j*.50,'pizz',note,.56,.36 if j in (0,3,6) else .17,-.14)
            if j%2:n(b,j*.50,'harp',note+12,.61,.27,.38)
        if i in (0,3,5):accent(b,.50)
        low(b,name,.48)
    pickup(29)
    status(30)

    # 01:12 · The storm arrives. Harmonic rhythm doubles, then opens into
    # four seconds of airborne space. No repeated drum loop under the jump.
    for i,name in enumerate(['D','Eb','A7']):
        b=i+30
        ostinato(b,name,1.21,double=True)
        chord(b,name,.58,'brass',1.31)
        chord(b,name,.62,'brass',1.12,2.5)
        n(b,0,'trem',H[name][-1]+12,3.85,.49)
        n(b,0,'trem',H[name][-2]+12,3.85,.39,.18)
        for j in (0,.75,1.5,2.5,3.):n(b,j,'boom',59+i%2,1.54,.60 if j in (0,2.5) else .27)
        if i==1:
            n(b,.0,'bones',46,1.41,.35)
            n(b,1.5,'bones',51,1.33,.29)
        if i==2:
            pickup(b,1.4)
            for j,p in enumerate([45,49,52,57,61,64]):
                n(b,.5+.50*j,'horns',p,.47,.17+j*.043)
    for i,name in enumerate(['Bb','F']):
        b=33+i
        chord(b,name,.58,'choir')
        chord(b,name,.65,'strings')
        n(b,.0,'horn',[58,60][i],3.88,.68)
        n(b,.0,'vln',[77,81][i],3.96,.53,-.22)
        if i==0:
            n(b,0,'harp',46,3.12,.72)
            for k,midi in enumerate([53,58,62,65,69,74,77,81]):n(b,.033+.076*k,'harp',midi,2.18,.175)
        else:n(b,.04,'glock',81,3.7,.31)
    accent(35,1.)
    chord(35,'D',.67,'brass',1.34)
    n(35,0,'bass',38,3.22,.47)
    n(35,0,'trem',64,2.48,.317)
    n(35,1.49,'piano',38,2.84,.41)
    n(36,.44,'harp',57,.81,.14)
    status(37)

    # 01:28.8 · A point of light. The lead returns as a tiny bell and growing
    # ripples in the piano, with the first B natural from the far shore.
    for i,name in enumerate(['D','C','G','Bb','G','As']):
        b=i+37
        chord(b,name,.158+.054*i)
        arp(b,name,'piano',.18+.022*i,reverse=i%2)
        if i<3:melody(b,A[i],'glock',.36,1)
        if i>=2:chord(b,name,.19+.025*i,'choir')
        if i>=2:melody(b,A[(i+1)%4],'flute',.48)
        if i>=3:arp(b,name,'harp',.144,fast=True)
        if i==3:n(b,0,'low',54,4.8,.38)
    status(43)
    # 01:43.2 · Clock harbour. An interlocking 3-3-2 machine, increasingly
    # overtaken by the real brass. Keep the woodwinds out of the clock.
    for i,name in enumerate(['D','Bb','F','C','Gm','A7']):
        b=43+i
        chord(b,name,.42)
        ostinato(b,name,1.06,double=True)
        if i>1:melody(b,B[i-2],'horn',.54,-1)
        if i>=3:
            n(b,0,'trem',[72,74,76][i-3],3.67,.16+i*.038,-.29)
            n(b,2,'piano',H[name][-1],1.7,.25,.36)
        for beat in (0.,1.5,3.):
            n(b,beat,'horns',H[name][1],.57,.41)
            n(b,beat,'chop',H[name][0]+12,.39,.37,-.06)
            n(b,beat,'timps',H[name][0]+12,1.12,.39)
        for beat in (.5,2.,3.5):n(b,beat,'snap',55,.36,.16)
        if i%2==0:n(b,0,'boom',57,1.7,.63)
    pickup(48,1.14)
    status(49)
    # 01:57.6 · The final ascent. A Picardy third lights the top line.
    for i,name in enumerate(['DM','B','G','As','DM','G']):
        b=49+i
        melody(b,SUN[i%4],'vln',.69)
        melody(b,SUN[i%4],'horn',.66,-1)
        if i in (0,1,3,4):melody(b,SUN[i%4],'trumpet',.38,0,pan=-.34)
        chord(b,name,.63)
        chord(b,name,.38,'brass',3.54)
        chord(b,name,.31,'choir')
        ostinato(b,name,1.08)
        low(b,name,.61)
        arp(b,name,'harp',.18,reverse=i%2)
        if i in (0,4):accent(b,.86)
    # 02:12 · Hand the light upward; leave the high reed and the bell alone.
    for i,name in enumerate(['Em','As']):
        b=55+i
        chord(b,name,.344,'strings',3.82 if not i else 2.48)
        for j,p in enumerate([[52,55,59,62,64,67,71,74],[76,78,81,86]][i]):
            n(b,j*(.5 if i==0 else .55),'harp',p,2,.34)
            if j%2==0:n(b,j*(.5 if i==0 else .55),'glock',p+12,1.9,.21)
        n(b,0,'solo',71 if not i else 76,3.51 if not i else 2.24,.49)
    status(57)
    accent(57,1.21)
    for i,name in enumerate(['DM','G','D2']):
        b=57+i
        length=3.98 if i<2 else 5.19
        chord(b,name,.76-.136*i,span=length)
        chord(b,name,.54-.12*i,'brass',length)
        chord(b,name,.58-.123*i,'choir',length)
        n(b,0,'horn',[62,59,57][i],length-.12,.65-i*.1)
        n(b,0,'vln',[78,79,78][i],length-.07,.68-i*.14)
        if i==0:
            n(b,0,'glock',86,4.8,.34)
            n(b,0,'timps',38,2.65,.64)
        if i<2:arp(b,name,'harp',.20,reverse=i%2)
        if i==2:
            n(b,.0,'piano',62,2.85,.43)
            n(b,.0,'piano',50,3.06,.37)
    status(60)
    n(60,.12,'piano',50,4.20,.174)
    n(60,.35,'harp',57,3.65,.14)
    n(60,1.58,'piano',62,3.61,.21)
    n(60,2.03,'harp',69,3.1,.12)
    n(60,2.6,'harp',74,3.1,.13)
    for time,amp,stretch,pan in [(14.4,.089,.83,-.27),(57.6,.061,.87,-.29),(72.,.087,.74,.29),
                                   (79.2,.092,.71,-.29),(96.,.071,.89,.09),(117.60,.134,1.,-.29),
                                   (136.8,.053,.89,.18)]:
        o.swell(advance(round(time/BAR))*BAR,amp,stretch,pan)
    status(62)
    from interludes import inks
    inks(o,A,B,SUN,H)
    o.events.sort(key=lambda note:note[0])
    return o

if __name__=='__main__':
    start=perf_counter()
    o=compose()
    a=o.render()
    print('orchestra stem',a.shape,'peak',round(float(abs(a).max()),3),'time',round(perf_counter()-start,2),flush=True)
