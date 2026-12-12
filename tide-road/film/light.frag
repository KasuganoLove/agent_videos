#version 430
#include common
in vec3 world;
in vec3 rest;
in vec3 normal;
in vec3 pig;
in vec2 local_uv;
in float vaux;
flat in int kind;
flat in int faceted;
uniform float clipHeight;
uniform float lightning;
uniform float motion;
uniform vec3 ember;
uniform float brilliance;
uniform float age;
uniform sampler2D plates,returnWall,nameCard;
#include oil
#include pigment
layout(location=0) out vec4 paint;
layout(location=1) out vec4 shape;
void main(){
    if(world.y<clipHeight)discard;
    vec3 view=eye-world;
    float d=length(view);view/=d;
    vec3 face=normalize(cross(dFdx(world),dFdy(world)));
    vec3 n=faceted==1||dot(normal,normal)<.00001?face:normalize(normal);
    if(dot(n,view)<0.)n=-n;
    float nl=dot(n,sun), nv=clamp(dot(n,view),0.,1.);
    float shade=lightAt(world,n,nl);
    vec3 color=pig;
    float lineWeight=.43;
    bool mainPiece=kind>=1&&kind<=7||kind==18;
    if(mainPiece)lineWeight=.92;
    float grain=0.;
    vec3 w=world;
    if(kind==8||kind==9||kind==14||kind==15||kind==0){
        vec2 planeUV=w.xz+vec2(.26,-.59)*w.y;
        vec2 s=abs(n.y)>.65?planeUV:vec2(w.z+w.x*.71,w.y*2.83+.2*w.x);
        float large=fbm(s*.95);
        float vein=val(s*vec2(5.,53.)+large*5.);
        grain=(large-.52)*.15+(vein-.5)*.033;
        if(kind==8) {
            grain*=1.45;
            grain+=.035*smoothstep(.52,.56,fbm(s*vec2(1.7,4.4)+large*2.));
            if(era==3){
                vec2 uv=vec2(.73*w.x+.91*w.z,w.y);
                float wet=fbm(uv*vec2(.41,.074));
                float chisel=fbm(uv*vec2(3.13,.41)+wet*1.9);
                float wash=smoothstep(.27,.68,wet*.82+chisel*.33-.06);
                color*=.61+.54*wash;
                grain-=.12*smoothstep(.54,.69,chisel);
            }
        }
        if(kind==9)grain+=.036*sin(vein*18.);
        if(kind==15){
            float grit=val(planeUV*56.);
            grain+=(grit-.5)*.07;
            if(vaux>0.)grain-=.055*(1.-smoothstep(.06,.14,abs(abs(world.z)-.64)));
        }
        color=clamp(color*(1.+grain),0.,1.3);
    }
    if(kind==5||kind==4) {
        float h=val(vec2(rest.x*79.+rest.z*61.,rest.y*117.));
        color*=.978+.044*h;
    }
    if(kind==10||kind==11||kind==22){
        lineWeight=.27;nl=nl*.55+.30;
    }
    float lit=smoothstep(-.07,.12,nl)*(.35+.65*smoothstep(.25,.88,nl))*shade;
    float ramp=.31*smoothstep(.035,.092,lit)+.36*smoothstep(.28,.36,lit)
              +.20*smoothstep(.61,.71,lit)+.13*smoothstep(.85,.94,lit);
    float ao=clamp(.83+.17*n.y,.58,1.);
    vec3 skyFill=shadowColor*(.81+.19*max(n.y,0.));
    vec3 bounce=.105*horizon*(.55-.46*n.y)*color;
    vec3 result=color*(skyFill*ao+air*.12)+bounce+
                (color*(.56+(mainPiece?.22:0.))*rayColor+.055*rayColor)*ramp;
    if(kind==4)result+=color*(.11+.075*max(n.y,0.));
    if(kind==10||kind==11)result+=.09*color*rayColor;
    if(kind==3)result*=.81;
    if(kind==6||kind==19||kind==20){
        result=color*(.68+max(vaux,0.));
        lineWeight=kind==6?.18:0.;
    }
    float edge=pow(1.-nv,3.);
    vec3 h=normalize(sun+view);
    float nh=max(0.,dot(n,h));
    float gloss=kind==2||kind==18?1.:kind==1||kind==7?.52:kind==4?.075:.032;
    float shine=smoothstep(.81,.91,nh)*.15+.62*smoothstep(.958,.984,nh);
    if(kind==2||kind==18){
        vec3 r=reflect(-view,n);
        float band=smoothstep(.20,.32,r.y);
        result+=mix(haze*.085,horizon*.28,band)*mix(color,vec3(1.),.45);
        result+=.15*color*smoothstep(-.16,-.07,r.y)*(1.-smoothstep(.12,.17,r.y));
    }
    result+=gloss*shine*shade*rayColor;
    result+=rayColor*edge*(.14+.35*shade)*smoothstep(-.28,.55,nl)*(mainPiece?1.:.33);
    if(kind==7)result=mix(result,mix(haze,skyTop,.64),.26)+.23*edge;
    if(kind==17){result=color;lineWeight=.05;}
    if(kind==12){result=mix(horizon,vec3(1.),.57)*(.82+.16*shade);lineWeight=.03;}
    if(kind==23||kind==24||kind==25||kind==26){
        result=color*(kind==25?1.68:kind==23?1.06:.84);
        lineWeight=.0;
        if(kind==24)result=color*(.57+.32*fract(vaux*53.));
    }
    if(kind==27){
        float intensity=lightPower*(.964+.083*sin(time*14.)+.057*cos(time*23.));
        vec3 shell=vec3(.105,.158,.178)+.046*rayColor*(1.-nv);
        result=shell+color*intensity*mix(1.11,2.56,nv);
        lineWeight=.24;
    }
    if(kind==28||kind==29) {
        vec2 waveUV=rest.xz+.17*vec2(rest.z,-rest.x)+motion*vec2(.171,-.64);
        float spray=fbm(waveUV*vec2(.74,2.19));
        float foam=fbm(waveUV*vec2(1.8,6.8)+spray*3.);
        float ridge=world.y+6.7;
        float crests=smoothstep(1.43,1.92,ridge+2.8*(spray-.47)+.3*n.z);
        float spume=smoothstep(.62,.71,foam+.11*crests);
        float rim=pow(1.-nv,2.);
        vec3 water=mix(vec3(.017,.086,.181),vec3(.145,.431,.52),smoothstep(-1.73,2.11,ridge));
        water+=vec3(.17,.28,.34)*rim+.14*vec3(.46,.79,.76)*smoothstep(.31,.37,n.y);
        result=mix(water,vec3(.69,.88,.91),.64*crests+.41*spume);
        result+=.24*smoothstep(.85,.97,nh);
        if(kind==29)result=vec3(.66,.89,.91)*(.89+.39*spray);
        result+=lightning*.43*vec3(.75,.83,1.);
        lineWeight=.035;
    }
    if(kind==30){
        float ripple=val(w.xy*vec2(8.5,.43)+vec2(0.,time*3.2));
        result=mix(vec3(.44,.75,.76),vec3(.94,.92,.79),ripple);
        lineWeight=.07;
    }
    if(kind==31) {
        result=color*(.84+vaux*(.72+.28*sin(time*1.23+rest.z)));
        lineWeight=0.;
    }
    if(era==6&&kind==6){
        float head=36.15+(time-95.68)*13.11;
        float pulse=smoothstep(95.48,95.78,time)*exp(-.31*abs(w.x-head));
        float on=smoothstep(95.56,95.81,time)*(1.-smoothstep(-.67,2.,w.x-head));
        result+=vec3(1.14,.63,.15)*pulse+vec3(.32,.17,.081)*on;
    }
    if(kind==32) {
        float rise=smoothstep(136.27,136.76,time);
        float strobe=exp(-1.72*abs(time-136.8));
        result=mix(vec3(.18,.23,.245),color*(2.70+3.1*strobe),rise);
        lineWeight=.21;
    }
    if(kind==33){
        float age=time-vaux;
        float lifetime=local_uv.y>3.5?1.12:(era==8?.82:.69);
        float fade=(1.-smoothstep(.0,lifetime,age))*smoothstep(-.07,.016,age);
        if(age<0.||age>lifetime||fade<.003)discard;
        if(local_uv.y>3.5) {
            if(age<.0||age<.17*fract(vaux*173.3))discard;
            result=color*3.1*fade;
        } else {
            float v=1.-abs(dot(n,view));
            result=mix(vec3(.92,.54,.19),color*2.41,fade);
            result+=vec3(.51,.23,.067)*fade*(1.-v);
        }
        lineWeight=.0;
    }
    if(kind==34||kind==35) {
        float gleam=smoothstep(.42,.57,nh)*.41;
        result=color*(.60+gloss*nh+gleam+.40*nv+lightning*.45);
        lineWeight=.0;
    }
    if(kind==36){
        float shadow=smoothstep(.32,.42,nl);
        result=mix(color*vec3(.82,.83,.98),color*vec3(1.29,1.21,1.13),shadow);
        result+=.027*val(w.xy*2.);
        lineWeight=.57;
    }
    if(era==7&&(kind==15||kind==9)){
        float drizzle=fbm(w.xz*vec2(3.1,4.2));
        float hue=.5+.5*sin(w.x*.89+w.z*.063);
        float beam=smoothstep(.27,.83,drizzle)*pow(1.-abs(n.y*view.y),1.9);
        result+=mix(vec3(.06,.52,.65),vec3(.62,.13,.20),hue)*beam*.78;
    }
    if(era==7){
        if(kind==6||kind==19){
            result*=1.08+.48*smoothstep(6.,21.,d);
        }else if(mainPiece){
            float pulse=.45+.28*sin(w.x*.79+time*.8)+.19*sin(w.x*1.79);
            result+=vec3(.11,.24,.28)*edge*(.46+pulse)+vec3(.19,.068,.15)*color*(.26+.74*pulse);
            float warm=smoothstep(59.,72.,w.x)*(1.-smoothstep(91.,107.,w.x));
            result+=warm*vec3(.33,.183,.102)*color;
        }
    }
    if(era==5&&kind==9&&n.y>.35){
        float slick=smoothstep(.34,.67,fbm(w.xz*vec2(.61,1.33)));
        vec3 sky=vec3(.31,.46,.58)*(.68+.38*lightning);
        result=mix(result,sky,slick*(.18+.53*edge));
        result+=slick*.31*vec3(.58,.86,1.)*pow(nh,14.);
    }
    if(era==5){
        if(kind==8) {
            vec2 p=vec2(w.x*.96+w.z*.64,w.y);
            float relief=fbm(p*.53);
            float ledge=fbm((p+vec2(p.y*.246,p.x*.088))*vec2(1.84,.24)+2.3*relief);
            float band=smoothstep(.51,.63,ledge+.17*relief);
            result*=.44+.63*band+.36*relief;
            result+=vec3(.08,.15,.174)*smoothstep(.42,.75,n.y)*ledge;
            lineWeight=.27;
        }
        if(mainPiece)result+=vec3(.12,.14,.145)*color*(.67+.3*n.y);
        float drift=fbm(vec2(w.x*.07+w.z*.093+motion*.37,w.y*.318));
        float fog=smoothstep(.37,.68,drift)*smoothstep(9.,31.,d)*exp(-abs(w.y+1.)*.21);
        result=mix(result,vec3(.64,.78,.82),.51*fog);
    }
    vec3 ld=lantern-w;
    float r2=dot(ld,ld);
    result+=lightPower*vec3(1.,.47,.14)*(.32+.68*max(0.,dot(n,normalize(ld))))*(.28+color)*.074/(r2+.075);
    if(brilliance>.0){
        vec3 fire=ember-w;
        float value=.26+.74*max(0.,dot(n,normalize(fire)));
        result+=vec3(1.,.53,.13)*brilliance*value*(.33+color)*.94/(dot(fire,fire)+.41);
    }
    if((era==0||era==9) && world.z < -2.1 && kind!=6){
        float flicker=.93+.04*sin(17.6*time)+.04*sin(21.7*time);
        float beam=length((w.xy-vec2(hero.x+1.03*sin(time)-1.71*exp(-time),1.42))*vec2(.46,.84));
        float torch=flicker*exp(-.47*beam*beam);
        result=mix(result,color*vec3(1.11,.9,.64),torch*.90);
        result+=vec3(.104,.045,.008)*torch;
        // The mural shares its matrix of pigment losses with the stone below it.
        vec2 s=w.xy*vec2(1.06,1.74);
        s.y+=.17*sin(s.x*2.07)+.18*w.x;
        float cut=fbm(s*2.23+1.58);
        float stone=fbm(s*6.1+cut*2.79);
        float patina=fbm(s*24.2+stone*1.74);
        float oxide=val(s*86.+patina*5.);
        float splits=abs(fbm(s*.79+vec2(stone,cut)*.171)-.512);
        float veins=(1.-smoothstep(.001,.0065,splits))*smoothstep(.37,.55,cut);
        float gesso=smoothstep(.71,.78,oxide*.34+patina*.42+stone*.21);
        float grit=(stone-.5)*.25+(patina-.5)*.28+(oxide-.5)*.097;
        if(kind==0){
            if(patina*.63+oxide*.275+cut*.095>.756)discard;
            result+=vec3(.32,.14,.055)*(gesso+max(0.,grit));
            lineWeight=.19;
        }
        if(kind==8){
            float chalk=.12*smoothstep(.58,.61,cut)+.066*smoothstep(.60,.64,stone);
            result+=vec3(.71,.36,.17)*(grit+chalk-.057);
            result+=vec3(.14,.092,.051)*(gesso-.28);
        }
        result*=.88+.22*cut-.41*veins;
    }
    if(era==9) {
        float pulse=exp(-abs(time-146.40)*6.);
        float lamp=exp(-length(world.xy-vec2(7.545,1.65))*8.5);
        float lens=exp(-length(world.xy-vec2(8.24,1.88))*6.1);
        result+=vec3(1.,.61,.19)*(.24+.82*pulse)*(lamp+lens*.73);
    }
    if(kind==8&&(era==1||era==4||era==8)&&d>7.) {
        vec2 l=vec2(w.x*.61-w.z*.51,w.y);
        float sediment=fbm(l*.56);
        float strata=fbm(l*vec2(1.78,.16)+vec2(w.y*.17,sediment)*1.81);
        float ribs=val(l*vec2(7.8,.41)+sediment*1.03);
        float grass=smoothstep(.48,.62,n.y+.43*(strata-.51));
        float ledge=smoothstep(.43,.57,sediment-.06*ribs+.13*strata);
        vec3 crag=result*(.69+.36*ledge+.24*strata);
        crag=mix(crag,vec3(.27,.39,.24)*(.67+.56*sediment),grass*.52);
        result=mix(result,crag,smoothstep(7.,15.,d));
    }
    if(era==0 && mainPiece){
        result+=color*.079+vec3(.10,.043,.012)*smoothstep(-.9,.1,n.y)*exp(-r2);
    }
    if(era==8&&time>136.37&&mainPiece){
        float light=smoothstep(136.31,136.92,time);
        float pass=exp(-pow(abs(time-137.96)*2.93,2.));
        vec3 toward=normalize(vec3(9.47,11.4,-5.22));
        float power=smoothstep(-.28,.52,dot(toward,n));
        float outline=pow(1.-nv,1.77)*power;
        result+=vec3(1.,.56,.21)*light*(color*(.16+.41*pass)*(.31+power)+outline*(.57+.63*pass));
        if(kind==6)result+=vec3(.79,.62,.39)*light;
    }
    if(kind==15||kind==9||kind==8){
        vec3 dd=w-hero;
        float contact=exp(-dd.z*dd.z*6.7-dd.x*dd.x*.93-dd.y*dd.y*3.6);
        result*=1.-contact*.185;
        float track=(abs(dd.x)-.65)*6.;
        result*=1.-.42*exp(-track*track-dd.z*dd.z*95.-dd.y*dd.y*9.);
    }
    if(kind!=31&&kind!=33)result=mist(result,w,kind==36?d*.331:d);
    if(era==3){
        float fade=smoothstep(4.,52.,d);
        float lum=dot(result,vec3(.23,.63,.14));
        result=mix(result,lum*vec3(1.04,1.03,.94),.40*fade);
        if(d>4.) {
            float wisp=fbm(vec2(world.x*.053+.036*time+world.z*.045,world.y*.294+.26*sin(world.x*.127)));
            float mask=smoothstep(.37,.69,wisp)*.68*smoothstep(4.,27.,d)*exp(-.025*abs(world.y));
            mask=max(mask,smoothstep(4.,13.7,-world.y)*.94);
            result=mix(result,vec3(.96,.947,.836),mask);
        }
    }
    bool courier=local_uv.x>=100.;
    if(courier||era>=10||era==2||era==3||era==4||era==6)periodLight(result,lineWeight,w,n,view,lit,ramp,d,courier);
    if(era==25){
        if(kind==60) {
            if(vaux<.5)result=texture(plates,local_uv).rgb;
            else if(vaux<1.5)result=texture(returnWall,local_uv).rgb;
            else result=texture(nameCard,local_uv).rgb;
            lineWeight=0.;
        }else if(!courier){
            float brass=kind==18?.22:0.;
            result=result*.69+pig*(.26+.157*max(0.,n.y)+brass);
            if(w.z< -1.52)result+=vec3(.048,.111,.135)*(.6+.54*cos(2.*(w.x-7.22)));
        }
    }
    paint=vec4(max(vec3(.0),result),lineWeight+(courier?2.:0.));
    shape=vec4(n*.5+.5,d);
}
