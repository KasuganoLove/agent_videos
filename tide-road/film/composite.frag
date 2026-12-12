#version 430
in vec2 texcoord;
layout(location=0) out vec4 final;
uniform sampler2D beauty;
uniform sampler2D normalZ;
uniform sampler2D glow;
uniform sampler2D shafts;
uniform sampler2D grain;
uniform sampler2D type;
uniform vec2 resolution;
uniform vec3 outline;
uniform vec3 sunScreen;
uniform vec3 lampScreen;
uniform vec3 beacon;
uniform vec3 emberScreen;
uniform float brilliance;
uniform float motion;
uniform vec3 grade;
uniform float exposure;
uniform float lens;
uniform float focus;
uniform float focalPixels;
uniform float time;
uniform float grainAmt;
uniform float ink;
uniform float fade;
uniform float flare;
uniform float lampPower;
uniform float overlay;
uniform float hatch;
uniform float halfTone;
uniform float dust;
uniform float lightning;
uniform int era;
uniform float age,filmTime;
float sat(float v){return clamp(v,0.,1.);}
float lum(vec3 a){return dot(a,vec3(.232,.667,.101));}
float lumaAt(vec2 uv){return lum(texture(beauty,uv).rgb);}
float grainAt(vec2 px){return texture(grain,px/256.).g;}
float rainStreak(vec2 pos,float factor,float speed,float shift){
    vec2 st=vec2(pos.x-.24*pos.y+motion*speed*.037,pos.y+motion*speed)*vec2(99.,7.)*factor;
    vec2 id=floor(st+shift);
    float fall=grainAt(id+vec2(59.3,27.1));
    float sweep=grainAt(id);
    vec2 f=fract(st+shift);
    float distance=abs(f.x-.85*fall-.06);
    float needle=1.-smoothstep(.003,.052,distance);
    return sweep*smoothstep(.56,.86,sweep)*needle*max(0.,sin(f.y*3.14))*.44;
}
const vec2 compass[8]=vec2[](vec2(1,0),vec2(.7071,.7071),vec2(0.,1.),vec2(-.7071,.7071),vec2(-1.,0.),vec2(-.7071,-.7071),vec2(0,-1),vec2(.7071,-.7071));
vec3 blurFocus(vec3 base, vec2 uv, float d, float size, vec2 px) {
    if(size<.55)return base;
    vec3 sum=base;float w=1.;
    for(int j=0;j<12;j++) {
        float t=float(j)*2.39996;
        vec2 q=uv+vec2(cos(t)*1.07,sin(t))*sqrt((float(j)+.5)/12.)*size*px;
        float other=texture(normalZ,q).a;
        float a=other<d*.965?.07:1.;
        sum+=texture(beauty,q).rgb*a;w+=a;
    }
    return mix(base,sum/w,smoothstep(.55,1.7,size));
}
#include rice
#include phosphor
#include screens
#include patina
void main(){
    vec2 uv=texcoord;
    if(era==20)uv=(floor(uv*vec2(504.,210.))+.5)/vec2(504.,210.);
    if(era==21)uv=(floor((uv-nudge(age))*vec2(1032.,430.))+.5)/vec2(1032.,430.);
    vec2 texel=1./resolution;
    float reference=resolution.x/1920.;
    vec2 px=uv*resolution;
    float grit=grainAt(px);
    float paper=grainAt(px*.18)+.42*grainAt(px*.025)-.71;
    vec4 base=texture(beauty,uv);
    vec4 nz=texture(normalZ,uv);
    float d=max(.02,nz.a);
    float blur=min(6.5,lens*abs(1./focus-1./d))*reference;
    vec3 c=blurFocus(base.rgb,uv,d,blur,texel);
    bool rider=base.a>1.5;
    float amount=clamp(rider?base.a-2.:base.a,0.,1.);
    float edge=0.,crease=0.,occlude=0.;
    float pen=mix(.78,1.35,amount)*max(.92,reference)*(.95+.15*grit);
    if(d<1400.&&amount>.005){
        for(int i=0;i<8;i++){
            vec2 v=compass[i];
            vec4 z=texture(normalZ,uv+v*texel*pen);
            float dz=(z.a-d)/max(d,.55);
            edge=max(edge,smoothstep(.006,.034,dz));
            float dn=dot(nz.rgb-z.rgb,nz.rgb-z.rgb);
            crease=max(crease,smoothstep(.1,.34,dn)*(1.-smoothstep(.002,.018,abs(dz))));
            float za=texture(normalZ,uv+v*texel*max(1.,reference)*mix(3.,9.,float(i%2))).a;
            float gap=d-za;
            occlude+=smoothstep(.002,.016,gap/max(.60,d))*(1.-smoothstep(.06,.56,gap));
        }
        float ao=occlude*.125;
        c*=1.-.25*ao;
        float edgeInk=max(edge,.7*crease);
        float strength=sat(ink*edgeInk*(.39+.59*amount)*(1.-.85*smoothstep(.65,3.,blur))*(1.-smoothstep(14.,96.,d)));
        c=mix(c,min(c*.62,outline+c*.13),strength);
    }
    if(hatch>.01&&d<80.&&amount>.01){
        float m=1.-smoothstep(.14,.49,lum(c));
        float tt=px.x/reference*.58+px.y/reference*.86;
        float h=sin(tt*1.71+paper*.68);
        c*=1.-m*smoothstep(.82,.995,h)*hatch*.21;
    }
    if(halfTone>.01){
        vec2 a=px/reference*.26;
        float pattern=length(fract(mat2(.84,.55,-.55,.84)*a)-.5);
        c*=1.-.11*halfTone*(1.-smoothstep(.07,.28,pattern))*(1.-lum(c));
    }
    vec3 light=texture(glow,uv).rgb;
    c+=light;
    vec4 beam=texture(shafts,uv);
    c+=beam.rgb*mix(.28,1.,smoothstep(.28,.95,d/max(beam.a,.03)));
    vec2 aspect=vec2(resolution.x/resolution.y,1.);
    if(era==5||era==7){
        vec2 q=uv*aspect;
        float rain=rainStreak(q,1.,1.27,2.)+rainStreak(q,.63,1.69,31.);
        c+=vec3(.65,.84,1.)*rain*(era==5?.91:.31);
    }
    if(brilliance>.0&&emberScreen.z>0.) {
        vec2 v=(uv-emberScreen.xy)*aspect;
        float depth=texture(normalZ,clamp(emberScreen.xy,vec2(0.),vec2(1.))).a;
        float visibility=smoothstep(-.84,-.35,depth-emberScreen.z);
        float att=clamp(16./emberScreen.z,.56,1.53);
        v/=att;
        float halo=.48*exp(-length(v)*24.)+.15*exp(-length(v)*6.);
        float rays=.66*exp(-abs(v.y)*527.-abs(v.x)*16.)+.53*exp(-abs(v.x)*494.-abs(v.y)*38.);
        c+=vec3(1.,.56,.16)*(halo+rays)*brilliance*visibility;
    }
    if(era==8 && beacon.z>0. && time>136.27) {
        float on=smoothstep(136.27,136.76,time);
        vec2 v=(uv-beacon.xy)*aspect;
        float phase=time-136.67;
        float dist=length(v);
        float aim=cos(phase*1.87-.24), side=sign(aim);
        float x=v.x*side;
        float intensity=smoothstep(.01,.12,x)*exp(-x*.47)*abs(aim);
        float angle=(v.y-.038*x)/(max(.01,x)*.197+.017);
        float bloom=exp(-dist*14.)*.78+exp(-dist*4.)*.27;
        float beam=exp(-abs(angle)*1.54)*intensity*.68;
        float strike=.27*exp(-abs(v.y)*185.-abs(v.x)*3.);
        float surge=exp(-abs(time-136.85)*5.6)*(.47+bloom*.91);
        c+=vec3(1.,.72,.35)*on*(bloom+beam+strike+surge);
    }
    if(era==8&&time>=136.8&&time<139.2) {
        float passed=time-136.8;
        float flash=.606*exp(-passed*7.5)+.073*exp(-abs(passed-1.16)*3.);
        float veil=length((uv-vec2(1.17,1.1))*aspect);
        float sweep=exp(-abs(uv.y-(1.67-passed*.94)+uv.x*.12)*12.);
        c+=vec3(1.,.66,.24)*(flash+.19*exp(-veil*1.25)+.17*sweep);
    }
    vec2 su=(uv-sunScreen.xy)*aspect;
    if(sunScreen.z>0.&&flare>0.){
        float visible=smoothstep(.63,1.15,lumaAt(clamp(sunScreen.xy,vec2(.001),vec2(.999))));
        float a=length(su);
        c+=vec3(1.,.64,.28)*flare*visible*(.13*exp(-a*3.8)+.18*exp(-abs(su.y)*190.-abs(su.x)*3.));
        vec2 q=(uv-.5+(sunScreen.xy-.5)*.59)*aspect;
        c+=vec3(.82,.52,.23)*visible*.043*flare*(1.-smoothstep(.082,.093,length(q)));
    }
    vec2 l=(uv-lampScreen.xy)*aspect;
    if(lampScreen.z>0.&&lampPower>.0){
        float amt=smoothstep(.7,1.32,lumaAt(clamp(lampScreen.xy,vec2(.001),vec2(.999))));
        c+=amt*lampPower*vec3(1.,.49,.15)*(.26*exp(-length(l)*18.)+.21*exp(-abs(l.y)*310.-abs(l.x)*14.));
    }
    c*=exp2(exposure)*grade;
    c=mix(vec3(lum(c)),c,1.095);
    c=(c-.47)*1.045+.47;
    vec2 centered=2.*(uv-.5);
    float vignette=smoothstep(.27,1.88,dot(centered,centered));
    c*=1.-.115*vignette;
    c+=vec3(.014,.017,.025)*(1.-sat(lum(c)));
    c+=grainAmt*((grit-.5)*.055+paper*.024);
    vec3 headroom=max(c-.835,vec3(0.));
    c=min(c,vec3(.835))+.165*(1.-exp(-headroom/.165));
    if(era==3||era==10||era==11||era==15)c=ricePaper(uv,base.rgb,d,rider,edge,crease);
    if(era==2){
        vec2 sheet=uv*vec2(2400.,1000.);
        float stop=smoothstep(28.53,29.83,filmTime)*(1.-smoothstep(30.8,32.12,filmTime));
        float salt=grainNoise(sheet*.412);
        float rough=grainNoise(sheet*.083);
        float scuff=grainNoise(sheet*vec2(.029,.054)+rough*1.071);
        float cracks=grainNoise(sheet*.0083+rough*.13);
        float dust=.26*salt+.34*rough+.26*scuff+.14*grit;
        float flake=smoothstep(.693,.795,dust)+.32*(1.-smoothstep(.0003,.012,abs(cracks-.531)));
        vec3 ochre=vec3(.935,.751,.489);
        float pen=max(edge,.37*crease);
        vec3 ink=mix(base.rgb,vec3(.102,.119,.133),pen*(rider?.918:.35));
        c=mix(c,ink,min(1.,.477+.491*stop));
        c=mix(c,ochre,.093+.137*stop+(.441+.277*stop)*flake);
        c+=vec3(.114,.123,.139)*(dust-.5)+.049*(grit-.5);
    }
    if(era==4){
        // Keep the sumi key-block sharp. A tiny slip between the cold and
        // warm impressions is visible at the outline of the gate and cape.
        vec2 registration=vec2(.841,-.373)/vec2(1920.,800.);
        vec3 plate=base.rgb;
        plate.r=mix(plate.r,texture(beauty,uv+registration).r,.582);
        plate.b=mix(plate.b,texture(beauty,uv-registration*1.74).b,.536);
        float band=grainNoise(uv*vec2(176.,841.));
        float tooth=grainNoise(uv*vec2(39.,561.)+1.46*band);
        float grain=.47*grit+.23*tooth+.3*band;
        float outline=max(edge,crease*(rider?.53:.36))*(rider?.94:.823);
        vec3 jet=vec3(.059,.137,.166);
        vec3 sheet=vec3(.975,.908,.754);
        plate=mix(plate,jet,sat(outline)*(.837+.156*band));
        plate=mix(plate,sheet,.052+.04*tooth+.181*smoothstep(.711,.812,grain));
        c=plate+.081*(grain-.5);
    }
    if(era==5){
        float scratches=grainNoise(vec2(uv.x*3104.-uv.y*651.,uv.y*49.));
        c+=vec3(.026,.071,.091)*smoothstep(.65,.78,scratches)*(.81-.46*lum(c));
        c*=vec3(.964,1.,1.054);
    }
    if(era==6){
        vec2 cloud=uv*vec2(2.4,1.)*74.;
        float field=grainNoise(cloud*.13+time*.082);
        float stroke=grainNoise(vec2(cloud.x,cloud.y*5.14+field*7.32));
        c+=vec3(.102,.142,.141)*(stroke-.5)*(.67+.46*paper);
    }
    if(era==12) {
        c=mix(c,vec3(.95,.846,.65),.184);
        c*=.97+.056*grainNoise(uv*vec2(356.,197.));
        c=mix(c,c*vec3(.31,.26,.23),.37*edge);
    }
    if(era==13) {
        float wear=grainNoise(uv*vec2(192.,73.));
        float dust=grainNoise(uv*vec2(792.,236.));
        c=mix(c,vec3(.82,.56,.29),.25*smoothstep(.64,.82,.43*wear+.37*dust+.2*grit));
        c=mix(c,vec3(.099,.116,.092),.51*edge);
        if(!rider&&d>7.81){
            float area=1.-smoothstep(.131,.576,length((uv-vec2(.493,.56))*vec2(1.571,.738)));
            c=mix(c,vec3(.976,.79,.527),.095+area*.334);
        }
    }
    if(era==7&&!rider){
        float screen=1.-smoothstep(.213,.737,length((uv-vec2(.49,.53))*aspect));
        c=mix(c,vec3(.032,.095,.156),screen*.223);
    }
    if(era==16){
        float silk=grainNoise(uv*vec2(87.,104.))*.039+.012*sin(uv.x*3693.)+.009*cos(uv.y*2451.);
        c*=.953+silk+.017*sin(time*2.1)+.014*sin(time*12.);
    }
    if(era==14){
        vec2 rim=vec2(.5-abs(uv.x-.5),.5-abs(uv.y-.5))*aspect;
        float p=min(rim.x,rim.y);
        float s=rim.x<rim.y?uv.y:uv.x*aspect.x;
        vec3 gold=vec3(.984,.753,.282);
        vec3 green=vec3(.055,.224,.196);
        if(p<.045){
            c=green;
            float a=sin(114.*s);
            vec2 z=vec2(fract(s*19.)-.5,p*19.-.436);
            float dist=length(z);
            float petal=abs(sin(4.*atan(z.y,z.x)));
            if(abs(a*.01+.021-p)<.0012)c=gold;
            if(dist<.301*(.36+.64*petal))c=mix(vec3(.87,.345,.184),gold,petal);
            if(dist<.056)c=vec3(1.,.89,.53);
            if(p>.041||p<.003||abs(p-.006)<.0015||abs(p-.037)<.001)c=gold;
            c+=.049*(grit-.5);
        }
    }
    if(era==18){
        float k=lum(base.rgb);
        vec2 stepPx=1./vec2(2304.,960.);
        k=.60*k+.1*(lumaAt(uv+stepPx)+lumaAt(uv-stepPx)+lumaAt(uv+vec2(stepPx.x,-stepPx.y))+lumaAt(uv+vec2(-stepPx.x,stepPx.y)));
        float grain=grainNoise(floor(uv*vec2(1972.,769.))+floor(time*19.)*17.);
        float wear=grainNoise(vec2(floor(uv.x*1606.),time*.3));
        k*=.99-.61*vignette+.027*sin(81.*time);
        c=vec3(.018,.015,.026)+k*vec3(1.24,1.146,.907)+.076*(grain-.5)+.123*smoothstep(.991,1.,wear);
    }
    if(era==19)c=screen(uv,base.a,d,c);
    if(era==20)c=base.rgb;
    if(era==21){
        vec2 frag=floor(uv*vec2(1032.,430.));
        float dither=fract(frag.x*.5+frag.y*.75+mod(frag.y,4.)*.08)-.5;
        vec3 bits=vec3(7.,7.,3.);
        c=clamp(floor(c*bits+.51+.87*dither)/bits,0.,1.);
    }
    if(era==20||era==21){
        vec2 p=texcoord-(era==21?nudge(age):vec2(0.));
        vec4 panel=texture(bezel,vec2(p.x,1.-p.y));
        float settled=era==21?smoothstep(.94,1.55,age)*(1.-smoothstep(5.41,6.21,age)):
            smoothstep(.016,.83,age)*(1.-smoothstep(6.13,7.14,age));
        c=mix(c,panel.rgb,panel.a*settled);
    }
    if(era==23)c=feed(texcoord,c);
    if(era==24)c=drawEditor(texcoord,base.rgb,d,light);
    if(era==8&&time>143.11)c=stoneReturn(c,uv,d,edge,rider);
    if(era==25){
        float ramp=smoothstep(.0,2.61,age);
        c=mix(base.rgb,c,ramp);
        if(base.a<.012)c=base.rgb;
        float flash=exp(-abs(age-5.4)*24.)+.84*exp(-abs(age-6.)*28.)+.71*exp(-abs(age-6.6)*24.);
        c+=vec3(.71,.804,.938)*flash*(.19+.69*c);
    }
    if(era==22)c*=.97+.03*cos(uv.y*1751.);
    c*=fade;
    if(overlay>0.) {
        vec4 art=texture(type,vec2(texcoord.x,1.-texcoord.y));
        c=mix(c,art.rgb,art.a*overlay);
    }
    final=vec4(c,1.);
}
