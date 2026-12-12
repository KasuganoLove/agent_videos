from render import *
from bicycle import Bicycle,Armature,R,GEAR,BB,AX,LAMP
import argparse

def study(args):
    renderer=Renderer(args.width,round(args.width/2.4),4,quality=1)
    rig=Armature();model=Mesh()
    bike=Bicycle(model,rig)
    bird=None
    if not args.bike:
        from courier import Courier
        bird=Courier(model,rig)
    renderer.add('bike',model)
    print('geometry',model.count,renderer.groups['bike'][0].count,'transforms',len(rig.transforms))
    ground=Mesh()
    ground.box([0,-.131,0],[12,.262,2.8],'be9269',ROAD)
    for x in np.arange(-6,6,.52):
        ground.box([x,-.036,0],[.503,.08,2.80],'c0976d',TIMBER)
    for z in [-1.3,1.3]:
        ground.box([0,0,z],[11.95,.055,.09],'534738',TIMBER)
    renderer.add('ground',ground)
    sea=Mesh();sea.box([0,-.85,0],[1500,.02,1500],'037',WATER)
    renderer.add('sea',sea,False,False,'sea')
    if args.bike:shots=[([-.42,.68,2.1],[0,.603,0],36),([1.48,.61,1.66],[.26,.61,0],36)]
    else:shots=[([.13,1.14,3.52],[.01,1.16,0],40),
                ([2.32,1.31,2.67],[.23,1.17,0],43),
                ([-2.1,.68,2.1],[.07,1.26,0],50),
                ([1.64,2.08,1.12],[.42,1.86,0],28),
                ([1.63,.28,.52],[.30,.86,0],53)]
    for j,(cam,target,fov) in enumerate(shots):
        t=2.1+j*.18
        phase=t*TAU*.83
        feet,front=bike.pose(I,phase*GEAR,phase,.016)
        if bird:bird.pose(I,feet,front,t,phase,0.,args.glide,0.,0.,.0)
        state=State(t,Shot(vec(*cam),vec(*target),fov),Sky(sun=(.52,.78,.28),power=.68),vec(0,0,0),LAMP,2,sea=-.84)
        renderer.render(state,rig.transforms)
        renderer.save(TEMP/(args.prefix+str(j)+'.jpg'))
        print(j,renderer.ctx.error,flush=True)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--bike',action='store_true')
    arg.add_argument('--prefix',default='turn')
    arg.add_argument('--width',type=int,default=1440)
    arg.add_argument('--glide',type=float,default=0)
    study(arg.parse_args())
