#version 430
#include common
// In-scattering along the camera ray. The light shaft cuts off at the first
// opaque object. Projecting the ray once keeps the step cost independent of
// the number of buildings, trees and bridge piers casting a shadow.
in vec2 texcoord;
uniform sampler2D normalZ;
uniform vec3 beaconPoint;
uniform float lightning;
layout(location=0) out vec4 scattering;
void main(){
    vec4 far=iVP*vec4(texcoord*2.-1.,.995,1.);
    vec3 ray=normalize(far.xyz/far.w-eye);
    float distance=texture(normalZ,texcoord).a;
    float bound=era==3?63.:era==2?42.:era==0||era==9?23.:51.;
    float stop=min(bound,distance);
    float along=dot(ray,sun);
    float forward=.09+.12*max(.0,along)+.81*pow(max(.0,along),5.);
    float scatter=era==0||era==9?.017:era==2?.012:era==3?.007:era==1?.005:
                  era==4?.007:era==5?.009:era==6?.002:era==7?.004:.006;
    float noise=texture(noiseTex,(gl_FragCoord.xy+.54)/256.).r;
    vec3 w0=(solarMatrix*vec4(eye,1.)).xyz*.5+.5;
    vec3 dw=(solarMatrix*vec4(ray,0.)).xyz*.5;
    float cone=0.;
    float energy=0.;
    const int samples=52;
    float dt=stop/float(samples);
    vec3 lightDir=normalize(vec3(cos((time-136.53)*1.72),-.028,sin((time-136.53)*1.72)));
    float fogGate=1.-smoothstep(5.,28.,eye.y);
    for(int i=0;i<samples;i++){
        float dist=(noise+float(i))*dt;
        vec3 p=eye+ray*dist;
        vec3 uv=w0+dw*dist;
        float shadow=texture(shadowFar,uv-vec3(0.,0.,.00012));
        float layer=1.-smoothstep(3.,20.,p.y);
        float att=exp(-dist*scatter*1.12);
        energy+=(shadow-.276)*att*(.36+.64*layer);
        if(era==8&&time>136.27){
            vec3 a=p-beaconPoint;
            float u=dot(a,lightDir);
            float r=length(a-lightDir*u);
            float width=.41+.124*abs(u);
            float beam=(1.-smoothstep(.0,width,r))*exp(-abs(u)*.052);
            cone+=beam;
        }
    }
    float illuminated=energy*dt*scatter*forward;
    if(era==2)illuminated*=2.1;
    if(era==5)illuminated*=.77;
    vec3 ls=rayColor*(illuminated+.014*lightning);
    ls+=vec3(1.,.61,.21)*cone*dt*.182*smoothstep(136.29,136.88,time);
    scattering=vec4(ls,min(87.,distance));
}
