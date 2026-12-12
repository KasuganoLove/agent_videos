#version 430
#include common
in vec2 texcoord;
uniform float cloudiness;
uniform float sunRadius;
uniform float heat;
uniform float lightning;
uniform float stars;
uniform float motion;
uniform vec3 cloudBase;
uniform vec3 cloudLight;
uniform float nightGlow;
layout(location=0) out vec4 paint;
layout(location=1) out vec4 shape;
vec3 clouds(vec3 ray,vec3 bg,float sigma) {
    float y=max(.017,ray.y+.055);
    vec2 uv=ray.xz/(y+.25)*vec2(3.,3.9)+eye.xz*.003+vec2(time*.019,0.);
    float bank=fbm(uv*.46+5.7);
    float flank=fbm(uv*1.13+bank*.67);
    float scroll=fbm(uv*5.+bank*4.7);
    float field=.55*bank+.37*flank+.08*scroll-.092*y+cloudiness*.20;
    float h=.553-.069*cloudiness;
    float cov=smoothstep(h-.012,h+.011,field);
    float shade=.2+.53*smoothstep(h+.02,h+.04,field)+.27*smoothstep(h+.08,h+.095,field);
    float gleam=max(0.,.56*sigma+.3*ray.y-.028);
    float wisps=smoothstep(h-.049,h+.004,field);
    vec3 l=mix(cloudLight,cloudBase,shade*.98);
    l+=gleam*rayColor*(1.-shade)*.97;
    l+=.023*(scroll-.5);
    float edge=smoothstep(-.04,.042,ray.y);
    bg=mix(bg,cloudLight,wisps*.32*edge);
    bg=mix(bg,l,cov*edge*.94);
    return bg;
}
vec3 weather(vec3 ray) {
    vec2 u=ray.xz/(max(-.035,ray.y)+.29)*vec2(3.6,4.03);
    u+=vec2(motion*.144,-motion*.049)+eye.xz*.009;
    float bank=fbm(u*.79+1.2);
    float body=fbm(u*1.31+bank*vec2(2.5,1.2)+vec2(motion*.054,0.));
    float edge=fbm(u*4.+body*3.91);
    float cover=bank*.52+body*.39+edge*.09+.115*ray.y;
    float shade=.41*smoothstep(.37,.392,cover)+.34*smoothstep(.454,.51,cover)+.25*smoothstep(.531,.59,cover);
    float leak=pow(max(.0,dot(ray,normalize(vec3(-.74,.23,-.42)))),6.);
    float shaft=fbm(vec2((ray.x+ray.z*.73+ray.y*.44)*6.+motion*.13,1.36*ray.y));
    vec3 steel=mix(vec3(.36,.57,.70),vec3(.051,.096,.184),shade);
    steel+=vec3(.19,.24,.28)*leak*(1.-smoothstep(.44,.59,cover));
    steel+=vec3(.04,.061,.1)*shaft;
    float seam=.095*(bank-.54)+.05*edge;
    float depth=smoothstep(-.012,.256,ray.y+seam);
    vec3 fog=mix(haze,vec3(.44,.592,.676),shaft*.73);
    return mix(fog,steel,depth);
}
vec3 galaxy(vec3 ray,vec3 c) {
    vec2 p=vec2(atan(ray.x,-ray.z)/TAU+.5,asin(clamp(ray.y,-1.,1.))/PI+.5);
    for(int i=0;i<3;i++){
        float grid=160.+float(i)*170.;
        vec2 u=p*vec2(grid,grid*.5);
        vec2 id=floor(u);
        float key=hash21(id+41.2*i);
        float amp=step(.952,key)*(.72+.28*cos(key*346.2+time*1.7));
        vec2 d=fract(u)-vec2(hash21(id+3.3),hash21(id+29.7))*.64-.18;
        float m=length(d);
        float size=.012+.036*hash21(id*2.62);
        float star=(1.-smoothstep(.0,size,m))+.12*(1.-smoothstep(0.,.23,m));
        c+=mix(vec3(.61,.9,1.),vec3(1.0,.83,.46),hash21(id+12.))*star*amp*1.8*stars;
    }
    return c;
}
vec3 swirl(vec3 ray,vec3 c) {
    vec2 q=vec2(atan(ray.x,-ray.z),asin(clamp(ray.y,-1.,1.)));
    vec2 p=q-vec2(.0,.32);
    float a=length(p);
    float t=atan(p.y,p.x)+2.4*log(a+.052)-time*.16;
    float s=sin(3.*t);
    float cloud=fbm(p*3.);
    float e=(.2+.8*smoothstep(-.2,.9,s+cloud*.22))*exp(-a*.77);
    vec2 rot=vec2(cos(t),sin(t));
    float brush=fbm(rot*vec2(8.,19.)+a*62.);
    c+=vec3(.085,.37,.45)*e*(.58+brush);
    c+=vec3(.27,.30,.17)*smoothstep(.67,.72,brush)*e;
    c+=vec3(.01,.2,.27)*exp(-a*3.7);
    return c;
}
void main() {
    vec4 far=iVP*vec4(texcoord*2.-1.,.999,1.);
    vec3 ray=normalize(far.xyz/far.w-eye);
    float a=dot(ray,sun);
    float sigma=pow(max(a,0.),7.);
    float h=sat(ray.y*1.32+.018);
    vec3 sky=mix(horizon,skyTop,pow(h,.61));
    sky+=.15*rayColor*sigma*heat;
    if(stars>.001){
        if(era==6)sky=swirl(ray,sky);
        sky=galaxy(ray,sky);
    }
    if(era==5)sky=weather(ray);
    else if(cloudiness>0.)sky=clouds(ray,sky,sigma);
    float disc=length(ray-sun)/max(.0001,sunRadius);
    float sunCore=1.-smoothstep(.986,1.018,disc);
    vec3 shine=rayColor*(.22*exp(-.49*disc)+.14*exp(-1.12*disc)+1.04*sunCore)*heat;
    if(era==7)shine=rayColor*(.17*exp(-.5*disc)+1.5*exp(-42.*abs(disc-.96)))*heat;
    if(era==7)sky*=1.-sunCore*.67;
    sky+=shine;
    sky+=lightning*vec3(.66,.8,.95)*(.4+.6*h);
    sky=mix(haze,sky,smoothstep(era==5?.0:-.13,era==5?.174:.032,ray.y));
    if(era==17){
        float az=atan(ray.x,-ray.z);
        float w=ray.y*6.97+.214*sin(3.76*az+time*.74)+.117*sin(az*10.+time*.91);
        float t=w+.023*fbm(vec2(w,az*4.93))*5.;
        float stroke=val(vec2(az*11.+.41*time,t*18.));
        float flame=.5+.41*sin(4.31*t)+.11*stroke+.18*cos(7.83*t);
        vec3 band=mix(vec3(.61,.077,.023),vec3(1.,.531,.142),smoothstep(.05,.86,flame));
        band=mix(band,vec3(.98,.807,.442),smoothstep(.71,.97,stroke*.37+.76*flame));
        band=mix(band,vec3(.128,.267,.339),smoothstep(.88,1.13,.803*cos(t*3.55+az)+.34*stroke));
        sky=mix(vec3(.47,.177,.121),band,.17+.83*smoothstep(-.11,.03,ray.y));
        sky*=.82+.31*stroke;
    }
    if(era==3)sky=vec3(.965-.061*fbm(ray.xz*3.+ray.y*5.));
    if(era==4){
        // Separate bokashi washes and two masks for the cloud bands.
        float a=atan(ray.x,-ray.z);
        float y=ray.y+.047;
        float fibre=val(vec2(a*23.,y*198.));
        float dye=smoothstep(.108,.333,y+.003*fibre);
        float low=smoothstep(.004,.126,y);
        vec3 paper=vec3(.963,.871,.669);
        sky=mix(vec3(.92,.452,.32),paper,low);
        sky=mix(sky,vec3(.304,.649,.736),dye);
        sky=mix(sky,vec3(.061,.226,.407),smoothstep(.28,.515,y));
        float n=fbm(vec2(a*4.1-.028*time,y*42.));
        float mist=smoothstep(.57,.583,n)*smoothstep(.01,.15,y);
        sky=mix(sky,vec3(.986,.931,.777),mist*.79);
        sky=mix(sky,vec3(.853,.197,.14),1.-smoothstep(.99,1.003,disc));
        float thin=val(vec2(a*1.88-.033*time,y*74.31));
        sky=mix(sky,paper,.91*smoothstep(.68,.694,thin)*smoothstep(.36,.72,n));
        sky+=(fibre-.5)*.023;
    }
    if(era==10)sky=vec3(.047);
    if(era==11||era==15)sky=vec3(.986);
    if(era==20)sky=mix(vec3(.611,.91,.86),vec3(.195,.427,.828),floor(clamp(.26+ray.y*1.09,0.,1.)*7.)/7.);
    if(era==22) {
        float f=smoothstep(-.16,.56,ray.y);
        sky=mix(vec3(1.11,.483,.361),vec3(.256,.063,.515),f);
        sky+=vec3(.13,.042,.275)*smoothstep(.11,.41,f);
        float orbit=length((ray.xy-vec2(.13,.194))*vec2(.94,1.));
        if(orbit<.184&&ray.z<0.&&(ray.y>.246||fract(ray.y*51.)<clamp(.297+ray.y*2.57,.11,.98))){
            sky=mix(vec3(1.47,.143,.51),vec3(1.38,1.012,.42),smoothstep(.0,.41,ray.y));}
        sky+=vec3(.394,.104,.132)*exp(-9.*abs(orbit-.184));
    }
    paint=vec4(sky,0.);
    shape=vec4(.5,.75,.5,2000.);
}
