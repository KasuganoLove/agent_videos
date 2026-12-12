"""The poster is a single action drawn from a common 3-D camera in different media."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
import sys
from movie import Movie,TEMP
from geometry import *
from render import Shot
from bicycle import GEAR,LAMP
from livery import articulate
from story import BY_ID
from release import RELEASE
from titles import page,track,font

LAYERS={11:50.0,3:64.71,2:30.13,4:117.3,6:149.35,7:229.37,14:95.18,0:11.85,17:162.15,19:176.5}
def layer(film,era,time,reps=1):
    st=film.state_at(time,era)
    route=film.route
    at=route.distance(time)
    body=route.place(at)
    crank=5.33
    foot,fork=film.bike.pose(body,crank*GEAR,crank,-.053)
    film.bird.pose(body,foot,fork,46.6,crank,0.,0.,-.049,.103,.26,0.,46.6,(.61,.24,0.))
    articulate(film.rig,era,body,time)
    st.hero=body[:3,3];st.lamp=local(LAMP,body@fork)
    # Reconstruct the camera roll in the moving road basis. The star road
    # descends, the scroll slopes upward. All wheel anchors must still agree.
    a=vec(.14,1.052,4.482);b=vec(-1.316,1.208,-.067)
    eye=local(a,body);aim=local(b,body)
    right=body[:3,:3]@look(a,b,-.053)[0,:3]
    flat=look(eye,aim)
    roll=atan2(flat[1,:3]@right,flat[0,:3]@right)
    st.camera=Shot(eye,aim,39.74,roll,lens=.37)
    m=film.gpu
    if era==6:
        st.brilliance=0.
        st.sky.power=2.2
    if era==3:st.sky.glow=0.
    if era==19:m.lag(film,time,[.0,.0,.0],(.0,.0))
    result=np.zeros((film.h,film.w,3),np.float32)
    for y in range(reps):
        for x in range(reps):
            sample=m.render(st,film.rig.transforms,True,((x+.5)/reps-.5,(y+.5)/reps-.5))
            result+=np.square(sample[:,:,:3].astype(np.float32))
    img=Image.fromarray(np.clip(np.sqrt(result/(reps*reps))+.5,0.,255.).astype('uint8'))
    return img

def artwork(plates,sections):
    # The small variation of each inlaid edge is fixed in the printed paper.
    img=plates[sections[0][0]].convert('RGB')
    w,h=img.size
    y,x=np.ogrid[-.5:.5:complex(h),0:1:complex(w)]
    rng=np.random.default_rng(4122)
    tarnish=rng.normal(0.,.00042,(h,1))
    for index,(e,x0,slant) in enumerate(sections[1:]):
        sweep=.018*np.exp(-((y+.316)/.145)**2) if e==2 else .0
        u=x-x0+slant*y+sweep+.0038*np.sin(y*15.7+index*4.47)+.00105*np.sin(49*y+index)+tarnish
        weight=np.clip(u*2444.+.5,0.,1.)
        img=Image.composite(plates[e],img,Image.fromarray(np.uint8(255*weight)))
        for line,col,width,amt in [(0,'#5b3926',.00194,.891),(.00009,'#ffd991',.00119,.918),
                                   (.0029,'#fce7bc',.00029,.896),(-.0029,'#ffcf73',.00031,.861)]:
            a=np.clip((width-np.abs(u-line))*2050.+.61,0.,1.)*amt
            img.paste(col,(0,0,w,h),Image.fromarray(np.uint8(255*a)))
    # A wash of unsized white paper gives the title air.
    q=((x-.179)/.38)**2+((y+.143)/.553)**2
    fog=.912*np.exp(-1.72*q*q)
    img.paste('#fff5dd',(0,0,w,h),Image.fromarray(np.uint8(255*fog)))
    img=img.convert('RGBA')
    title=Image.fromarray(page(w,h,2))
    img.alpha_composite(title,(int(w*.019),int(h*.014)))
    return img.convert('RGB')

options=[
 [(3,0,0),(2,.589,.079),(6,.733,.137)],
 [(11,0,0),(3,.382,.171),(4,.554,.126),(6,.709,.144)],
 [(3,0,0),(14,.552,.104),(6,.726,.129)],
 [(11,0,0),(4,.406,.174),(6,.632,.175)],
 [(3,0,0),(4,.536,.142),(6,.723,.123)],
 [(11,0,0),(0,.419,.134),(2,.571,.135),(6,.711,.141)],
 [(3,0,0),(0,.41,.142),(4,.535,.142),(6,.718,.142)],
 [(11,0,0),(3,.414,.153),(2,.568,.148),(6,.735,.121)]]
def study():
    film=Movie(1248,4,quiet=True)
    plates={}
    for e in LAYERS:
        if not any(any(a[0]==e for a in row) for row in options):continue
        plates[e]=layer(film,e,LAYERS[e])
        plates[e].save(TEMP/f'study-{e}.png')
    sheet=Image.new('RGB',(1536,4*329),'#15232d')
    for i,opt in enumerate(options):
        img=artwork(plates,opt)
        img.save(TEMP/f'study-cover-{i}.jpg',quality=97)
        sheet.paste(img.resize((768,320),Image.Resampling.LANCZOS),((i%2)*768,(i//2)*329))
    sheet.save(TEMP/'key-study.jpg',quality=94)

def cover(which=0):
    film=Movie(3840,4,quiet=True)
    option=options[which]
    plates={}
    for e,_,_ in option:
        plates[e]=layer(film,e,LAYERS[e],4)
        plates[e].save(TEMP/f'cover-4k-{e}.png',compress_level=1)
    scene=artwork(plates,option)
    RELEASE.mkdir(exist_ok=True,parents=True)
    scene.save(RELEASE/'归潮公路·画中游-海报.jpg',quality=97,subsampling=0,optimize=True)
    scene.resize((1536,640),Image.Resampling.LANCZOS).save(TEMP/'poster-small.jpg',quality=95,subsampling=0)
    print('Finished poster',scene.size)
if __name__=='__main__':
    if '--study' in sys.argv:study()
    else:cover()
