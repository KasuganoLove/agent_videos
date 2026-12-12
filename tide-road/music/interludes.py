"""Additional movements. The same horn cell in A becomes bells, bowed strings,
plucked silk, reed and the piano line that types the last plate."""
from studio import *
def inks(o,A,B,SUN,H):
    n=o.note
    def line(b,voice,part,level_,octave=0,pan=None):
        for offset,midi,dur in part:
            n(b,offset,voice,midi+12*octave,dur,level_*(1 if dur>=.5 else .74),pan)
    def bed(b,name,amount=.34,length=3.91,choir=False):
        d,e,v,t,s=H[name]
        for instrument,note,level_ in [('bass',d,.64),('vc',e,.8),('vla',v,.6),('vln',t,.65),('vln',s,.53)]:
            n(b,0,instrument,note,length,amount*level_)
        if choir:
            for voice,pan in zip([e,v,t,s],[-.31,.18,-.26,.36]):
                n(b,.0,'voice',voice,length,amount*.49,pan)
    # A procession across stone. Chimes are struck on the downbeat; the lower
    # desks answer in fifths and the cymbal is allowed to die into the line work.
    for j,k in enumerate(['D','Bb','As']):
        b=16+j;low,ten,a,c,d=H[k]
        bed(b,k,.32)
        n(b,.0,'timps',low,1.73,.37,precise=True)
        n(b,.0,'tuba',low,2.74,.27)
        n(b,1.46,'horns',ten,.48,.23)
        for beat in [0.,1.5,2.,3.5]:
            n(b,beat,'chop',ten if beat%1. else low+12,.31,.24 if beat%1==0 else .17)
        if j==0:n(b,0,'gong',62,6.,.24)
    for j,k in enumerate(['D','Gm','As']):
        b=19+j;root,t,a,c,d=H[k]
        bed(b,k,.241)
        n(b,.03,'harp',root+12,3.71,.34)
        for i,mid in enumerate([t,c,d,a+12]):
            n(b,.88+i*.66,'pizz',mid,.693,.135,.12*i-.414)
        if j==2:n(b,3.8,'glock',76,3.,.19)
    # An antiphonal chant in the rock enclosure. Leave the first mark alone.
    for j,key in enumerate(['D','F','Bb','As']):
        b=2+j
        n(b,.12,'voice',H[key][1],3.29,.23,-.28)
        n(b,.79,'voice',H[key][2],2.51,.19,.31)
        for tick in [.0,.732,1.51,2.475,3.052]:
            n(b,tick,'low',67 if tick<.01 else 76,.58,.26 if not tick else .151)
    # Shops and boats on the bridge, punctuated by small tuned gongs.
    for j,k in enumerate(['Gm','D','C','As']):
        b=30+j
        bed(b,k,.319)
        line(b,'flute',B[j],.511)
        line(b,'pizz',B[j],.232,-1)
        for i in range(8):
            n(b,i*.5,'harp',H[k][[2,3,4,3][i%4]]+12,.91,.169)
        n(b,0,'timps',H[k][0],1.51,.27,precise=True)
        if j%2:n(b,2.5,'gong',69,1.76,.094)
    for j,k in enumerate(['D','F','Bb']):
        b=34+j
        bed(b,k,.255)
        n(b,.0,'pizz',H[k][1],1.16,.32)
        for beat in [.0,.75,2.,2.75,3.5]:n(b,beat,'low',69+j,.86,.127)
    for j,k in enumerate(['D','C','Bb','As']):
        b=37+j
        bed(b,k,.351)
        n(b,.0,'bass',38,3.7,.35)
        if j>=2:line(b,'solo',A[j],.31)
        for beat,v in [(.0,.14),(.75,.08),(1.5,.093),(3.,.136)]:n(b,beat,'shaker',65,.35,v)
    # Three blank spaces, one breath per bar.
    for j,k in enumerate(['D','Bb','As']):
        b=41+j
        n(b,0,'vc',H[k][1],3.74,.13)
        n(b,.0,'harp',H[k][1]+12,2.6,.312)
        if j==0:n(b,.0,'gong',60,3.34,.18)
        if j==1:n(b,2.31,'pizz',62,.88,.223)
        if j==2:n(b,1.51,'reed',61,2.,.21)
    for j,k in enumerate(['F','Gm','A']):
        b=44+j
        bed(b,k,.19+.06*j)
        n(b,0,'gong',53+j,4.317,.34 if j==0 else .21)
        n(b,2,'timps',H[k][0],1.722,.28)
        if j==2:n(b,3.223,'low',63,1.41,.333)
    # The scream. Choir, low strings and an expanding whole-tone split.
    for j,k in enumerate(['Gm','Eb','A7']):
        b=66+j
        bed(b,k,.468,choir=j!=1)
        for i in range(8):
            n(b,.5*i,'chop',H[k][1+i%3],.34,.29 if i%2 else .47)
        n(b,0,'trem',H[k][4]+12,3.88,.53)
        n(b,0,'horn',H[k][2],2.82,.52)
        if j==1:
            for i in [0,1,2]:
                n(b,.62+i*.12,'solo',76+i*2,2.12-.07*i,.56,-.46+i*.41,detune=38*i-35)
        if j==2:n(b,.48,'piano',45,3.28,.29)
    # A silent-picture pianist. The left hand climbs against the footsteps.
    for j,k in enumerate(['D','Gm','A7']):
        b=69+j
        low,t,a,c,d=H[k]
        for i in range(4):
            n(b,i,'piano',low+12*(i%2),.84,.45 if not i%2 else .29,-.21)
            for chord in [a,c,d]:n(b,i+.48,'piano',chord,.53,.167,.12)
        line(b,'piano',A[j],.523)
        if j<2:n(b,0,'bass',low,3.86,.26)
    n(71,3.0,'trem',76,.79,.36)
    # The bare signal, arcade and dial-up instruments use their own dry buses.
    for j,k in enumerate(['D','C','Bb','As']):
        b=89+j
        bed(b,k,.19+j*.069)
        line(b,'piano',A[j],.635)
        for i,y in enumerate([1,2,3,4,3,2,4,3]):
            n(b,.5*i,'piano',H[k][y]-12,.86,.23 if i%2 else .28,-.34)
        if j>0:
            n(b,2.,'glock',A[j][0][1]+12,.88,.151)
            for i in range(8):n(b,.5*i,'chop',H[k][i%3],.32,.129+j*.031)
    # A brief orchestral curtain call. It ends before the shutters and the bell.
    for j,k in enumerate(['DM','G','D2']):
        b=112+j
        if j<2:
            bed(b,k,.443-j*.078,choir=True)
            line(b,'horn',SUN[j],.493,-1)
            line(b,'vln',SUN[j],.41)
            line(b,'harp',SUN[j],.256)
            n(b,.0,'timps',H[k][0],1.82,.35)
        else:
            n(b,0.,'piano',50,1.85,.264)
            n(b,.03,'piano',57,1.58,.16)
            n(b,.08,'piano',62,1.78,.225)
    for onset,volume in [(38.4,.074),(52.8,.058),(72.,.054),(88.8,.034),(158.4,.066),(223.2,.101),(268.8,.034)]:
        o.swell(onset,volume,.774,.25)
