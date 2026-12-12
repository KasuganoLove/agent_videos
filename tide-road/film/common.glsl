uniform vec3 eye;
uniform vec3 sun;
uniform vec3 skyTop;
uniform vec3 horizon;
uniform vec3 haze;
uniform vec3 shadowColor;
uniform vec3 rayColor;
uniform vec3 air;
uniform vec3 lantern;
uniform vec3 hero;
uniform float lightPower;
uniform float time;
uniform float fog;
uniform float gale;
uniform int era;
uniform sampler2D noiseTex;
uniform vec2 resolution;
uniform mat4 iVP;
uniform mat4 solarMatrix;
uniform mat4 nearMatrix;
uniform sampler2DShadow shadowFar;
uniform sampler2DShadow shadowClose;
const float PI=3.14159265359;
const float TAU=6.28318530718;
float sat(float a){ return clamp(a,0.,1.); }
float noise2(vec2 p){return texture(noiseTex,p/256.).r;}
float val(vec2 p){
    vec2 a=floor(p),u=fract(p);
    return noise2(a+.5+u*u*(3.-2.*u));
}
float fbm(vec2 p){
    float v=.51*val(p);
    mat2 r=mat2(1.72,-1.18,1.18,1.72);
    p=r*p+17.23;v+=.27*val(p);
    p=r*p+37.01;v+=.135*val(p);
    p=r*p+1.36;v+=.069*val(p);
    p=r*p+92.2;v+=.032*val(p);
    return v;
}
float hash21(vec2 p){
    vec3 p3=fract(p.xyx*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float fogFactor(float dist,float h){
    float layer=mix(1.48,.68,smoothstep(-3.,28.,h));
    float density=fog*layer;
    return 1.-exp(-max(0.,dist-2.)*density);
}
vec3 mist(vec3 rgb,vec3 w,float d){
    float a=pow(max(0.,dot(normalize(w-eye),sun)),5.);
    vec3 ambient=mix(haze,rayColor*.94,.29*a);
    return mix(rgb,ambient,fogFactor(d,w.y));
}
float shadowTap(sampler2DShadow depthTex, vec3 uv, float kernel){
    float k=kernel/float(textureSize(depthTex,0).x),o=k*.69;
    return .28*texture(depthTex,uv)+.18*(
      texture(depthTex,uv+vec3(k,o,0))+texture(depthTex,uv+vec3(-o,k,0))+
      texture(depthTex,uv+vec3(-k,-o,0))+texture(depthTex,uv+vec3(o,-k,0)));
}
float lightAt(vec3 w, vec3 n, float diffuse){
    float bias=1.-max(0.,diffuse);
    vec3 p=(nearMatrix*vec4(w+n*(.003+.004*bias),1.)).xyz*.5+.5;
    float useClose=1.-smoothstep(.41,.492,max(abs(p.x-.5),abs(p.y-.5)));
    float closeS=1.,farS=1.;
    if(useClose>0.)closeS=shadowTap(shadowClose,p-vec3(0.,0.,.000021+.000012*bias),1.);
    if(useClose<1.){
        p=(solarMatrix*vec4(w+n*(.018+.028*bias),1.)).xyz*.5+.5;
        float wgt=1.-smoothstep(.43,.493,max(abs(p.x-.5),abs(p.y-.5)));
        if(wgt>0.)farS=mix(1.,shadowTap(shadowFar,p-vec3(0.,0.,.00008+.000045*bias),1.),wgt);
    }
    return mix(farS,closeS,useClose);
}
