"""Mount one actual rendered still from each art era in the gallery's physical frames."""
from movie import *
from time import perf_counter
from press import PW,PH

def build(width=1728):
    m=Movie(width,4,quiet=True)
    tile=(1152,round(1152*PH/PW))
    atlas=Image.new('RGB',(tile[0]*5,tile[1]*4))
    start=perf_counter()
    for i,p in enumerate(PLATES):
        img=Image.fromarray(m.frame(p.picked)).convert('RGB')
        x=img.width*.5
        if p.id==24:x=img.width*.75
        if p.id==20:x=img.width*.41
        w=img.height*PW/PH
        if p.id==24:w=img.width*.47
        h=w*PH/PW
        if p.id==24:h=img.height*.816
        rect=(round(x-w*.5),round(img.height*.5-h*.5),round(x+w*.5),round(img.height*.5+h*.5))
        atlas.paste(img.crop(rect).resize(tile,Image.Resampling.LANCZOS),(i%5*tile[0],i//5*tile[1]))
        if (i+1)%2==0 or i==0:
            d=perf_counter()-start
            print(f'{i+1}/20 frames | {d:.3f} s | {(i+1)/d:.2f} fps',flush=True)
    atlas.save(TEMP/'plates.png',compress_level=2)
    atlas.resize((1620,round(1620*atlas.height/atlas.width)),Image.Resampling.LANCZOS).save(TEMP/'mount.jpg',quality=96)
    m=Movie(3840,4,quiet=True)
    state=m.state_at(268.8,9)
    table=np.zeros((1600,3840,3),np.float32)
    for j in range(9):
        data=m.gpu.render(state,m.rig.transforms,True,((j%3-1)/3.,(j//3-1)/3.))
        table+=np.square(data[:,:,:3].astype(np.float32))
    Image.fromarray(np.clip(np.sqrt(table/9.)+.5,0.,255.).astype('uint8')).save(TEMP/'last-rock.png',compress_level=2)
    print('Mounted',len(PLATES),'artworks and the closing mural')
if __name__=='__main__':build()
