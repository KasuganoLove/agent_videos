"""New close-mic accents tied to the passage of each frame."""
from studio import *

def extras(mech,world,bell,thunk,add):
    # Frame noise pans in the direction of the gold stile. Some paper gates
    # have shorter, higher attacks; the scope glows before the oscillator locks.
    for j,at in enumerate([38.4,45.6,52.8,72.,81.6,88.8,98.4,105.6,112.8,158.4,165.6,
                              182.4,189.6,196.8,206.4,213.6,223.2,268.8]):
        t=seconds(.692);u=t/.692
        sound=noise(.692,628+j,212,1216)+.32*noise(.692,740+j,2131,7162)
        envelope=np.sin(pi*u)**2.45
        add(world,np.stack([sound*envelope*u,sound*envelope*(1.-u)],1),at-.346,.094)
    # The chariot passes from right to left behind the foreground wheel.
    for j in range(23):
        at=38.57+j*.289
        for d,scale in [(0.,.098),(.109,.061)]:
            add(mech,thunk(45+j%3,.134,140.,.042,j*104),at+d,scale,.61*cos(j*.46))
    for i in range(33):
        at=72.14+i*.2685
        x=thunk(49+i%4,.114,235.,.037,i+4424)
        add(mech,x,at,.09 if i%3==0 else .05,.41*sin(i*2.61))
    for i in range(21):
        add(world,bell(690+66*cos(i*.6),.348,i*94),72.18+i*.441,.033,.675*cos(i*.53))
    for j in range(7):
        add(mech,thunk(67,.17,190.,.021,97+j),81.76+.954*j,.123,.41)
    # Three dry taps from the puppet handles.
    for j in range(6):
        add(mech,thunk(71-2*(j%2),.154,210.,.031,376+j),105.6+1.2*j,.172,.31*sin(j))
    # A single relay closes exactly as the cut-out lights up.
    for at,f,g in [(172.8,57,.39),(177.6,69,.32),(178.2,58,.38)]:
        click=.41*noise(.146,812,1176,7100)
        click*=np.exp(-seconds(.146)*112.)
        add(mech,click,at,g,-.14)
        add(mech,thunk(f,.35,319.,.036,316),at,g,.0)
        add(mech,thunk(f-8,.12,66.,.025,319),at+.028,g*.28,.0)
    t=seconds(.414)
    pulse=np.sin(TAU*(104.*t+2.2*(1.-np.exp(-19.*t))))*np.exp(-7.*t)
    add(world,pulse,172.80,.45)
    # Coin and window cues composed for this fictional system.
    for j,k in enumerate([74,83,88]):
        t=seconds(.198)
        note=.29*np.sign(np.sin(TAU*hz(k)*t))*np.exp(-t*13.)
        add(mech,fade(note,.0007,.013),186.+.055*j,.98)
    t=seconds(.359)
    bounce=np.sign(np.sin(TAU*(212*t+412*t*t)))*np.sin(pi*t/.359)**2
    add(mech,bounce,185.126,.119)
    for at in [190.62,193.2,193.36,193.55]:
        add(mech,bell(1307,.22,3751),at,.34,.16)
        add(mech,bell(1961,.185,3767),at+.063,.28,-.152)
    rng=np.random.default_rng(44484)
    for j in range(41):
        at=215.02+j*.156+rng.uniform(-.04,.04)
        t=seconds(.052)
        key=noise(.052,702+j,530,5873)*np.exp(-t*133.)
        add(mech,key,at,.056 if j%4 else .091,.01*j-.42)
        add(mech,thunk(69,.056,139.,.016,713+j),at+.019,.074)
    # Mechanical clicks as the cameras illuminate a completely empty seat.
    for j,at in enumerate([274.2,274.8,275.4]):
        for dt,k in [(.0,.29),(.037,.18),(.114,.39)]:
            t=seconds(.148)
            y=noise(.148,707+j*9+round(dt*60),440,3762)*np.exp(-t*107.)+.57*np.sin(1189*t)*np.exp(-t*48.)
            add(mech,y,at+dt,k,(-1.)**j*.376)
        t=seconds(.52)
        add(world,fade(np.sin(TAU*(1900*t+117*t*t))*np.exp(-5.9*t),.041,.05),at+.079,.028,-.31)
    # The silence around the last ding is intentional.
    add(mech,bell(1471,1.76,893),279.,.755,.133)
