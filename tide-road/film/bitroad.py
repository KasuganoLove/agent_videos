"""A new side scroller built on a 3-D lattice. Each moving part is a stack of voxels."""
from panel import *
from bicycle import R,BB,LAMP
from PIL import Image,ImageDraw
D='251c46';S='59376f';W='fff4d4';K='9eced5';O='ffaf32';Y='ffe767';A='df552d'
N='e3395c';P='ee8bc4';M='60ebd1';G='197b8e'
pal={'#':D,'w':W,'g':K,'A':A,'o':O,'y':Y,'N':N,'m':M,'S':S,'p':P,'b':G}

def pixels(m,lines,p,u=.049,depth=1.,colors=pal):
    trans=[];tones=[]
    for j,row in enumerate(lines):
        for i,key in enumerate(row):
            if key not in colors:continue
            trans.append(shift(p+vec(i*u,-u*j,0.))@scale([u*1.014,u*1.015,u*depth]))
            tones.append(rgb(colors[key]))
    if trans:
        one=Mesh();one.box([0.,0.,0.],[1.,1.,1.],'ffffff',PRINT)
        m.add_batch(*one.pack(),[m.matrix@tr for tr in trans],tones,[m.bone]*len(trans))

def field(m,pixels_,step,corner,z,depth,colors=pal):
    lines=[''.join(([' ']+list(colors))[k] for k in row) for row in pixels_]
    pixels(m,lines,vec(*corner,z),step,depth,colors)

def rider(m,rig):
    with m.group(bone=rig.get('head')) as a:
        head=['     ###   ###','  ###mmm###m#','##mmmmmwwmmm##',' #mmmwwwwwwmm###','  #wwwwwwwwwwwm#',
          '  #wwwwwwwwwwww#',' #wwwwwwwwwwwwww#',' #wwwwwwwwwwwwww#','  #ggwwwwwwwwwww#',' #gggwwwwwwwwww#',
          ' #gggggwwwwwww#',' ##gggggwwww##','   ###gggg##','      ####']
        pixels(a,head,vec(-.231,2.355,0.),.043,6.)
        pixels(a,['  ####################',' #yyyyyyyyyyyooooooooy##',' #ooooooooooooooooooooo#',
          '#######################','#AooooooooooooooAA### #',' #AoooooooooAAA###',' #AAooooooAA###',
          '  #AAAAAAA###','    ######'],vec(.296,2.124,.071),.044,5.)
        for sign in [-1,1]:
            pixels(a,['pp',' pp'],vec(.079,2.025,.164*sign),.044,.8)
    for side in [-1,1]:
        with m.group(bone=rig.get(('eye',side))) as q:
            pixels(q,['###','##w','###','###'],vec(-.064,.086,.015),.041,1.37)
    with m.group(bone=rig.get('body')) as a:
        a.box([.034,1.853,.0],[.274,.245,.187],D,PRINT)
        a.box([.034,1.853,.0],[.231,.214,.219],W,PRINT)
        pixels(a,['                  ######','                 #ggwww#','               ##ggwwwww#','                #ggwwwww#',
          '           ##  ##ggwwwww#','  ##    ###ww##wwggwwwww#',' ##g####wwwwwwgwwwwwwwww#','#gwwwwwwwwwwwwwwwwwwwwww#',
          '###ggwwwwwwwwwwwwwwwwwwww#','  ##ggggwwwwwwwwwwwwwwww#','    ##gggwwwwwwwwwwwwwww#','     ##gggggggggggggggg#',
          '       ##ggggggggggggg#','         ###gggggggg##','           #########'],vec(-1.045,1.827,0.),.052,6.)
        pixels(a,['    ###       #    #########','   #NNN##    #N####NNNNNNNNN#','  #NNNNNN####NNNNNNNNNNNNNNN#',
                  ' #N###NNNNNNNNN######NNNNNNN#',' ##   #########      #######'],vec(-1.047,1.745,.191),.044,1.81)
    with m.group(bone=rig.get(('wing',1))) as b:
        pixels(b,['  #####','##ggwww#######','##gwwwwwwwwwww#','  #gwwwwwwwwww#',' ##ggggwwwwww#','  ##bbggggg##','    #######'],vec(-.844,1.546,.237),.046,1.7)
        pixels(b,['  y ',' yyyy','  y  '],vec(-.48,1.504,.294),.031,.63)
    for s in [-1,1]:
        with m.group(bone=rig.get(('reach',s))) as b:
            pixels(b,['###',' #w##',' #ww##','  #gwww##','   #gwwww#','    ###gw#','       ##'],vec(.014,1.432,.258*s),.049,1.74)
        for name in ['upper','lower']:
            with m.group(bone=rig.get((name,s))) as b:
                b.box([.0,.0,.0],[.069,1.06,.065],D,41)
                b.box([.0,.0,.028*s],[.044,1.,.045],O,41)
        with m.group(bone=rig.get(('toe',s))) as b:
            pixels(b,['##','#oooo#',' ######'],vec(-.059,.085,0.),.043,1.84)
    for name,x in [('fw',.649),('rw',-.649)]:
        with m.group(bone=rig.get(name)) as b:
            for t in np.linspace(0,TAU,52,endpoint=False):
                b.box([x+.336*cos(t),R+.336*sin(t),0],[.052,.052,.048],D,41)
                b.box([x+.282*cos(t),R+.282*sin(t),.014],[.031,.031,.044],K,41)
            for t in np.arange(6)*TAU/6:
                v=vec(cos(t),sin(t),.0)
                b.bars([x,R,0],[x,R,0]+.282*v,.013,D,41,5)
            b.box([x,R,.0],[.097,.097,.121],D,41)
    def metal(b,p,q):
        b.bars(p,q,.047,D,41,7)
        b.bars(np.array(p)+Z*.032,np.array(q)+Z*.032,.026,N,41,7)
    with m.group(bone=rig.get('frame')) as b:
        top=[-.308,.859,.0];rear=[-.649,R,.0];front=[.413,.822,0.]
        for p,q in [(BB,top),(top,rear),(rear,BB),(front,BB),(top,front),(top,[-.344,.981,.0])]:metal(b,p,q)
        b.box([-.345,1.,0],[.277,.071,.159],D,41)
        b.bars([-.65,R,.04],[-.864,.774,.072],.024,D,CUT,6)
        b.bars([-.937,.739,.073],[-.319,.738,.067],.021,D,CUT,6)
        pixels(b,['########','#NNyNNN#','#yyoyyy#','#NNyNNN#','########'],vec(-.93,.909,.081),.046,4.)
    with m.group(bone=rig.get('steer')) as b:
        b.bars([.448,.942,.0],[.704,.906,.03],.022,D,CUT,6)
        for p,q in [([.649,R,.0],[.374,.968,.0]),([.374,.968,.0],[.44,1.15,.0]),([.44,1.15,-.33],[.44,1.15,.33])]:
            metal(b,p,q)
    with m.group(bone=rig.get('crank')) as b:
        b.bars(BB-X*.184,BB+X*.184,.027,D,41,7)
        b.box(BB,[.151,.151,.116],D,41)
        b.box(BB+Z*.061,[.096,.096,.017],Y,41)
    with m.group(bone=rig.get('lamp')) as b:
        pixels(b,[' ### ','#yyy#','#ywy#','#yyy#',' ### '],vec(.617,1.07,.061),.044,3.)
    for s in [-1,1]:
        with m.group(bone=rig.get(('pedal',s))) as b:b.box([0,0,0],[.17,.029,.106],D,41)

def banner(m,text,p,size,col):
    letters={'1':['010','110','010','010','111'],'U':['1001','1001','1001','1001','0110'],
             'P':['1110','1001','1110','1000','1000'],'X':['1001','1001','0110','1001','1001'],
             '0':['0110','1001','1001','1001','0110'],'2':['1110','0001','0110','1000','1111'],
             '3':['1110','0001','0110','0001','1110'],'4':['1001','1001','1111','0001','0001']}
    rows=['0'.join(letters[k][j] for k in text) for j in range(5)]
    for i in range(2):
        pixels(m,rows,p+vec(.235,-.3,0)*size*(1-i)+Z*size*i,size,.9,{'1':D if i==0 else col})
def coin(m):
    pixels(m,['  ###  ',' #yyy# ','#ywooo#','#ywoyo#','#ywoyo#','#ywoyo#','#ywooo#',' #ooo# ','  ###  '],vec(-.174,.232,0),.058,1.8)
def hill(m,size,c):
    grid=np.arange(-8,9)
    for j in grid:
        h=round(1+(1-(j/9)**2)*13)*size
        m.box([j*size,h*.5,0],[size*1.01,h,size*.9],c,PRINT)
        m.box([j*size,h,0],[size,size,.93*size],'537fbb',PRINT)
def make(world):
    m=world.solids;far=world.far;r=world.rng;rail=world.route
    gap=rail.distance(186.11)
    for j in range(-18,103):
        x=.671*j
        if abs(x-gap)<3.35:continue
        # Actual void in the 3-D tile grid.
        m.box([x,-.962,.0],[.67,1.924,.254],D,PRINT)
        pixels(m,['mmmmmmmmmm','bbmmmbbmmb','SbbSbbSbbS','SSSSSSSSSS','SS#SSSSSSS','SSSSSS##SS','###SSSSSSS'],
               vec(x-.296,-.038,.142),.066,1.33)
        if j%2 and abs(x-gap)>4.8:
            pixels(m,[' gg    ','gwg  g ',' gg gg ','  bgbgg','  gggb '],
                vec(x-.16,.21,-.184),.049,1.2,{'g':'37af71','w':Y,'b':'206f64'})
    for j in range(12):
        x=-25+j*9.1+r.uniform(-1,1)
        with far.group(shift([x,-1.82,-7.39])) as a:hill(a,r.uniform(.27,.49),'548cc4')
        with far.group(shift([x+3,-1.76,-4.725])) as a:hill(a,r.uniform(.172,.244),'62b7b9')
    for i in range(23):
        x=r.uniform(-7.,63.)
        pixels(far,['     www  ','    wwwww    www','  wwwwwwww  wwwww',' wwwwwwwwwwwwwwwww','gggggggggggggggggg'],
               vec(x,r.uniform(2.45,6.9),r.uniform(-8,-3)),.172,1.2)
    for i in range(6):
        x=r.uniform(-8,58)
        if abs(x-gap)<6:continue
        pixels(far,['   yy ','   yo ']+['    # ']*14,
               vec(x,1.31,-1.384),.107,1.3)
    def fly(t,age):
        until=1.-ease(3.553,3.666,age)
        return shift([gap+.51,3.29,.21])@ry(1.26*sin(10.6*age))@scale(max(until,.0001))
    with world.animated('coin',fly) as money:coin(money)
    def up(t,age):
        f=ease(3.516,3.676,age)*(1.-ease(4.478,4.81,age))
        return shift([rail.distance(t)+1.57,3.71+.224*ease(3.58,4.51,age),.241])@scale(.00001+f)
    with world.animated('one up',up) as word:
        banner(word,'1UP',vec(0.,.0,.0),.071,Y)
        for j in range(7):
            k=j*TAU/7
            pixels(word,[' y ','yyy',' y '],vec(.41+.78*cos(k),-.14+.39*sin(k),.0),.037,.81)
    for i in range(3):
        p=gap-10.93+i*1.074
        with m.group(shift([p,2.91,.0])) as coins:coin(coins)
