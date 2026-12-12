#version 430
#include common
in vec3 world;
in vec3 pig;
in vec3 normal;
in vec3 rest;
in vec2 local_uv;
in float vaux;
flat in int kind;
flat in int faceted;
uniform sampler2D mirrored;
uniform mat4 reflectionVP;
uniform vec3 deepWater;
uniform vec3 shoalWater;
uniform float roughness;
uniform float seaLevel;
uniform float motion;
uniform float hasReflection;
layout(location=0) out vec4 paint;
layout(location=1) out vec4 shape;
void main(){
    if(era==5&&world.x> -146.&&world.x<220.&&world.z>-140.&&world.z<115.)discard;
    vec3 v=eye-world;
    float d=length(v);v/=d;
    vec2 w=world.xz;
    vec2 p=w*vec2(.88,2.)+vec2(motion*.39,-motion*.47);
    float nf=fbm(p*.64);
    float f=val(p*vec2(1.9,4.5)+nf*5.);
    float s=val(p*vec2(.61,2.9)+motion*.55);
    vec2 slant=vec2(.34*nf+.5*f,.45*s+.36*nf)-.415;
    vec3 n=normalize(vec3(slant.x*roughness,1.,slant.y*roughness));
    vec3 r=reflect(-v,n);
    float fresnel=.1+.84*pow(1.-sat(dot(v,n)),4.);
    vec3 body=mix(deepWater,shoalWater,smoothstep(.18,.77,nf)*.67);
    vec4 reflected=reflectionVP*vec4(world,1.);
    vec2 coord=reflected.xy/reflected.w*.5+.5;
    vec3 glass=mix(horizon,skyTop,sat(r.y*1.6));
    if(hasReflection>.5){
        vec2 wobble=slant*min(.35,.1+1./(d+1.))*roughness;
        glass=texture(mirrored,clamp(coord+wobble,vec2(.002),vec2(.998))).rgb;
    }
    float bright=pow(sat(dot(r,sun)),90.);
    float stripes=val(p*vec2(1.45,7.6)+nf);
    float spark=smoothstep(.48,.69,stripes+bright*.48+f*.20);
    float shadow=lightAt(world,vec3(0,1,0),sun.y);
    vec3 outC=mix(body*(.67+.33*shadow),glass,.13+fresnel*.66);
    if(era==3)outC=mix(outC,vec3(.96,.947,.836),.98);
    outC+=rayColor*(smoothstep(.45,.89,bright)*.8+bright*.31)*spark*shadow;
    float glint=smoothstep(.74,.81,stripes*.8+nf*.25);
    outC+=mix(vec3(.77,.85,.89),rayColor,.45)*glint*.20*shadow;
    if(roughness>1.1)outC=mix(outC,vec3(.7,.89,.87),.58*smoothstep(.68,.72,nf+stripes*.094));
    paint=vec4(mist(outC,world,d),.0);
    if(era==4){
        float q=pow(sat(1.-dot(v,vec3(0.,1.,0.))),2.);
        vec3 indigo=mix(vec3(.048,.211,.351),vec3(.223,.512,.624),smoothstep(.23,.8,q));
        indigo=mix(indigo,vec3(.742,.815,.735),smoothstep(.79,.99,q));
        float wisp=fbm(vec2(w.x*.48-.139*motion,w.y*5.44+.31*f));
        indigo=mix(indigo,vec3(.931,.887,.718),.79*smoothstep(.678,.726,wisp));
        indigo=mix(indigo,vec3(.062,.186,.287),.625*(1.-smoothstep(.283,.32,wisp)));
        paint=vec4(indigo,0.);
    }
    shape=vec4(.5,1.,.5,d);
}
