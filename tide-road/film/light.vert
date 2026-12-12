#version 430
layout(location=0) in vec3 ipos;
layout(location=1) in vec3 inor;
layout(location=2) in vec3 tint;
layout(location=3) in vec3 meta;
layout(location=4) in vec2 uv;
layout(std430, binding=1) readonly buffer Matrices { mat4 bone[]; };
uniform mat4 VP;
uniform float time;
uniform float motion;
uniform float gale;
uniform vec3 hero;
uniform int era;
uniform float age;
out vec3 world;
out vec3 normal;
out vec3 pig;
out vec2 local_uv;
out float vaux;
out vec3 rest;
flat out int kind;
flat out int faceted;
vec3 swell(vec2 p,vec2 d,float k,float amplitude,float steep,float offset) {
    float f=dot(p,d)*k-sqrt(9.81*k)*motion+offset;
    vec2 dp=d*cos(f)*amplitude*steep;
    return vec3(dp.x,amplitude*sin(f),dp.y);
}
vec3 waves(vec2 p){
    vec3 v=swell(p,vec2(-.32,.947),.332,1.30,1.31,1.32);
    v+=swell(p,vec2(.64,.77),.55,.67,1.01,3.2);
    v+=swell(p,vec2(-.86,.51),1.03,.31,.72,5.31);
    v+=swell(p,vec2(-.52,.855),1.80,.16,.42,.41);
    v+=swell(p,vec2(.31,.95),3.14,.094,.71,2.31);
    float group=p.y-5.9*(motion-80.49)+4.2-.125*(p.x-57.);
    float envelope=exp(-.013*pow(abs(p.x-57.),2.)-.89*pow(abs(motion-80.49),2.));
    float main=exp(-.37*group*group)*envelope;
    v.y+=main*6.11;
    v.z+=main*(.98+.11*sin(p.x*4.3));
    float farRidge=exp(-.048*pow(abs(p.y+13.-3.7*(motion-79.4)),2.));
    v.y+=farRidge*(2.3+.57*sin(p.x*.43-motion*2.45));
    return v;
}
void main(){
    int id=int(meta.y+.1);
    mat4 m=bone[id];
    kind=int(meta.x<0?-meta.x-1.:meta.x);
    faceted=int(meta.x < 0);
    world=(m*vec4(ipos,1.)).xyz;
    if((era==18||era==19||era==24)&&uv.x>99.)world.z*=.052;
    if(era==19){
        bool tangled=age>=4.8&&age<5.4;
        if((uv.x>99.&&tangled)||(kind==56&&!tangled)){gl_Position=vec4(2.,2.,2.,1.);return;}
        if(kind==56){
            float a=ipos.x, bend=1.27*sin((age-4.8)*9.1);
            vec2 signal=vec2(1.327*sin(a*3.+bend),1.13*sin(4.*a+.3));
            vec2 velocity=vec2(3.981*cos(3.*a+bend),4.52*cos(4.*a+.3));
            signal+=vec2(-velocity.y,velocity.x)*ipos.y*.009/max(.0001,length(velocity));
            world=hero+vec3(signal.x+.061,signal.y+1.203,.0);
        }
    }
    if(kind==47){
        float crease=smoothstep(.0,1.26,-ipos.x);
        vec3 wave=vec3(.036*sin(ipos.x*3.1+motion*3.),.196*sin(3.21*ipos.x+motion*3.48)+.065*sin(ipos.x*7.21+5.87*motion),
           .112*cos(motion*2.61+ipos.x*3.1));
        world+=mat3(m)*wave*crease;
    }
    if(kind==11||kind==10||kind==22){
        float f=dot(world.xz,vec2(.62,.29));
        float wave=sin(f+motion*2.8)+.43*sin(f*1.72+motion*4.76);
        float amp=(kind==11?.12:kind==10?.18:.38)*clamp(meta.z,0.,1.);
        world.xz+=vec2(-1.0,.34)*amp*(.56+gale)*wave;
    }
    if(kind==23||kind==24||kind==25||kind==26) {
        float seed=meta.z;
        float shimmer=motion*(.88+.87*fract(seed*95.62));
        vec3 boxSize=vec3(45.,16.,27.);
        vec3 motion=vec3(-2.51*shimmer,-.71*shimmer+.53*sin(shimmer*.87+seed*500.),1.82*sin(.53*shimmer+seed*211.));
        if(kind==24)motion=vec3(-3.8,-12.6,2.05)*shimmer*.878;
        if(kind==25)motion=vec3(-.54*shimmer,.31*shimmer+.19*sin(shimmer*1.7+seed),.22*cos(2.*seed+shimmer));
        if(kind==26)motion=vec3(.19*shimmer,.095*sin(shimmer*1.4+seed*500.),.18*sin(shimmer+seed));
        vec3 center=mod(ipos+motion-hero+boxSize*.5,boxSize)-boxSize*.5;
        float fade=1.-smoothstep(.73,.999,max(max(abs(center.x)/22.5,abs(center.y)/8.),abs(center.z)/13.5));
        world=center+hero+fade*(inor*cos(shimmer*2.51)+cross(normalize(vec3(.3,.8,.53)),inor)*sin(shimmer*2.51));
        if(kind==24)world=center+hero+fade*inor;
    }
    if(kind==28||kind==29) {
        vec3 offset=waves(ipos.xz);
        world+=offset;
        if(kind==29) {
            float life=fract(motion*(.89+meta.z*.6)+meta.z*77.);
            float crest=smoothstep(1.,2.3,offset.y);
            world+=vec3(-.71*life,3.31*life*(1.-life)+.04,.46*life)*crest;
            world+=inor*crest*4.*life*(1.-life);
        }
    }
    if(kind==33&&meta.z>132.){
        float slip=clamp(time-meta.z,.0,.94)*(1.-smoothstep(132.16,132.87,meta.z));
        world+=vec3(4.38,.075,.0)*slip;
    }
    if(kind==33&&uv.y<3.5){
        float u=(time-meta.z)/(.69+.13*step(122.,time));
        float taper=1.-smoothstep(.02,1.,u);
        if(uv.y>.5)taper*=smoothstep(0.,.21,u);
        if(u<0.)taper=0.;
        world-=inor*uv.x*(1.-taper);
    }
    if(kind==34||kind==35) {
        float age=motion-meta.z;
        float lifetime=(kind==34?.60:1.68);
        if(age<0.||age>lifetime){gl_Position=vec4(2.,2.,2.,1.);return;}
        vec3 velocity=inor-vec3(.63,9.81,0.)*age;
        world=ipos+age*(inor+velocity)*.5;
        vec3 u=normalize(velocity);
        vec3 v=normalize(cross(u,vec3(0.,0.,1.)));
        vec3 w=cross(u,v);
        int i=int(uv.y+.5);
        vec3 vector=i==0?u*(1.8+.32*length(velocity)):i==1?-u:i==2?v:i==3?w:i==4?-v:-w;
        float duration=1.-smoothstep(.23,1.,age/lifetime);
        world+=uv.x*vector*duration;
    }
    if(kind==30){
        float phase=sin(5.8*world.x+world.y*.93+time*7.5);
        world.z+=.025*phase;
    }
    if(era==17){
        float phase=world.y*5.346+world.x*.203-1.87*time;
        float bend=sin(phase)+.348*cos(phase*1.829);
        if(uv.x>99.){
            vec3 own=world-hero;
            float pressure=smoothstep(.52,1.32,min(age,7.2-age));
            world.x+=pressure*smoothstep(.68,1.9,own.y)*(.082*bend);
            world.y+=pressure*smoothstep(.43,1.21,own.x)*smoothstep(.75,1.63,own.y)*.036*sin(own.x*8.+time*3.8);
        }else{
            world.x+=.036*bend;
            world.y+=.067*cos(world.x*.86+time*1.34)*smoothstep(.5,2.8,abs(world.z));
        }
    }
    normal=mat3(m)*(inor/max(vec3(.000000001),vec3(dot(m[0].xyz,m[0].xyz),dot(m[1].xyz,m[1].xyz),dot(m[2].xyz,m[2].xyz))));
    pig=tint; rest=ipos;
    vaux=meta.z;local_uv=uv;
    gl_Position=VP*vec4(world,1);
}
