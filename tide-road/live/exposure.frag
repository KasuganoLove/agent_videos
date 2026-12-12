#version 430
in vec2 texcoord;
layout(location=0) out vec4 result;
uniform sampler2D src;
uniform sampler2D driftTex;
uniform vec2 resolution;
uniform int era;
uniform float age;
uniform float interval;
uniform sampler2D bezel;
vec2 nudge(float q){
    q-=3.6;
    return (1.-smoothstep(.11,.68,abs(q)))*vec2(.016*sin(q*72.),.023*cos(q*57.));
}
void main(){
    vec2 uv=texcoord;
    vec2 coord=era==21?uv-nudge(age):uv;
    vec4 center=texture(src,uv);
    if(era==14&&min((.5-abs(uv.x-.5))*2.4,.5-abs(uv.y-.5))<.046){
        result=vec4(center.rgb,1.);return;
    }
    vec2 v=texture(driftTex,coord).xy;
    if(era==21){
        float panel=texture(bezel,vec2(coord.x,1.-coord.y)).a;
        v=v*(1.-panel)+nudge(age+.5*interval)-nudge(age-.5*interval);
    }
    v*=center.a;
    float px=length(v*resolution);
    vec3 base=max(center.rgb,vec3(.0));
    if(px<.52){
        result=vec4(base,1.);
        return;
    }
    // Symmetric exposure. Reject colours moving independently across an
    // occlusion boundary, especially the lampposts behind the white feathers.
    v*=min(1.,110./px);
    vec3 sum=base*base*.35;
    float weight=.35;
    const int N=16;
    float cutoff=1./(1.86+.17*px);
    for(int k=0;k<N;k++){
        float f=(float(k)+.5)/float(N)-.5;
        vec2 q=uv+v*f;
        vec4 cur=texture(src,q);
        vec2 own=texture(driftTex,coord+v*f).xy;
        float diff=length((own-v)*resolution)*cutoff;
        float w=era==21?1.:1.-.931*smoothstep(.13,1.,diff);
        w*=cur.a;
        vec3 color=max(vec3(.0),cur.rgb);
        sum+=color*color*w;
        weight+=w;
    }
    vec3 exposed=sqrt(sum/weight);
    result=vec4(mix(base,exposed,smoothstep(.52,1.52,px)),1.);
}
