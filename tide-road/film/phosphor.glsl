uniform sampler2D trail0,trail1,trail2;
float traceEdge(sampler2D s,vec2 p,vec2 px){
    float a=texture(s,p).r;
    float accum=0.;
    for(int i=0;i<8;i+=2){
        vec2 xy=p+compass[i]*px*1.94;
        accum=max(accum,abs(texture(s,xy).r-a));
    }
    return accum;
}
float sdfBand(float d,float width){return 1.-smoothstep(width,width+1./resolution.y,abs(d));}
vec3 screen(vec2 loc,float layer,float distance,vec3 primary){
    vec2 a=vec2(2.4,1.);
    vec2 p=(loc-.5)*a;
    vec2 px=1./resolution;
    float chamber=smoothstep(.14,1.01,age)*(1.-smoothstep(8.23,9.38,age));
    float traceTime=age*6.283;
    float radius=length(p);
    float within=1.-smoothstep(.438,.442,radius);
    float v=grainNoise((loc+floor(age*60.)) * vec2(3.,177.));
    float jump=(v-.5)*.0011;
    vec2 u=loc+vec2(jump,jump*.32);
    float after=0.;
    if(age>-.19){
        after=(.446*traceEdge(trail0,u,px)+.261*traceEdge(trail1,u,px)+.125*traceEdge(trail2,u,px))*smoothstep(.0,.61,age);
    }
    vec4 ink=texture(beauty,u);
    float live=step(1.53,ink.a);
    float sharp=0.;
    float soft=0.;
    float scatter=0.;
    for(int i=0;i<8;i++){
        vec2 stepOne=compass[i]/vec2(2856.,1190.);
        vec4 near=texture(beauty,u+stepOne*1.61);
        vec4 far=texture(beauty,u+stepOne*4.91);
        float a=step(1.53,near.a),b=step(1.53,far.a);
        float zone=step(.016,abs(ink.r-near.r))*live*a;
        sharp=max(sharp,max(abs(live-a),zone*.676));
        soft+=abs(live-b);
        scatter+=abs(live-step(1.53,texture(beauty,u+stepOne*13.27).a));
    }
    float fluct=.945+.054*cos(age*134.)+.086*sin(traceTime*12.9);
    float photons=sharp*1.11+soft*.052+scatter*.016+.063*live;
    float bloom=.0;
    if(ink.a>3.36)photons+=.85;
    float warp=exp(-abs(age-4.80)*16.)+exp(-abs(age-5.4)*16.);
    float kick=exp(-abs(age)*7.4)+warp;
    float beamY=fract(age*2.56);
    float band=exp(-abs(u.y-beamY)*31.42);
    float emission=fluct*(photons+.57*after)*(1.+.29*band)+kick*.318*after;
    float lin=sdfBand(fract(p.x/.086+.5)-.5,.0036)+sdfBand(fract(p.y/.086+.5)-.5,.0036);
    float plus=sdfBand(p.x,.0006)+sdfBand(p.y,.0006);
    float grid=(lin*.031+.063*plus);
    if(abs(p.y)<.0066)grid+=.094*sdfBand(fract(p.x/.0172+.5)-.5,.026);
    if(abs(p.x)<.0066)grid+=.094*sdfBand(fract(p.y/.0172+.5)-.5,.026);
    float ticks=sdfBand(radius-.414,.00058);
    float falloff=exp(-3.54*radius*radius);
    vec3 col=vec3(.004,.042,.031)+vec3(.012,.107,.081)*falloff;
    col+=vec3(.192,.951,.564)*(grid+.033*ticks+.086*band+.137*kick);
    col+=vec3(.31,1.19,.563)*emission+vec3(.43,.56,.46)*max(.0,emission-.85);
    col*=.969+.031*sin(loc.y*resolution.y*3.142);
    float skim=smoothstep(.11,.36,-p.x+.36*p.y)*smoothstep(.29,.42,radius);
    col+=vec3(.026,.066,.073)*skim;
    vec3 housing=mix(vec3(.044,.069,.084),vec3(.226,.27,.243),smoothstep(-.66,.72,p.y*.94-.17*p.x));
    housing+=.027*grainNoise(vec2(loc.x*28.,loc.y*1309.));
    if(radius<.5){
        housing=vec3(.041,.069,.069)+vec3(.174,.212,.19)*smoothstep(.45,.49,radius)*(.74+.43*p.y);
        housing+=.222*sdfBand(radius-.484,.0013)+.08*sdfBand(radius-.46,.003);
        housing*=1.-.87*sdfBand(radius-.452,.004);
    }
    if(abs(p.x)>.481){
        float x=abs(p.x);
        float groove=sdfBand(x-.714,.002);
        housing+=.064*groove-.151*sdfBand(x-.708,.003);
        if(x>.764&&x<1.12&&abs(p.y)<.39){
            float trough=sdfBand(abs(fract(p.y*27.)-.5),.21);
            housing*=1.-.72*trough;
        }
        if(x>.504&&x<.695){
            float dial=length(vec2(x-.606,p.y));
            float t=atan(p.y,x-.606);
            if(abs(t)<2.7&&dial>.109&&dial<.133)housing+=vec3(.51,.527,.408)*step(.78,sin(38.*t));
            if(p.x<0.){
                housing+=vec3(.159,.194,.152)*sdfBand(dial-.118,.0026);
                if(dial<.068)housing=mix(vec3(.061,.07,.066),vec3(.38,.43,.375),dial/.068);
                if(dial<.055)housing=mix(vec3(.135,.154,.153),vec3(.234,.242,.207),p.y*7.+.56);
                if(abs(p.x+.618)<.022&&abs(p.y+.25)<.013)housing=vec3(.93,.474,.082);
                if(abs(p.x+.618)<.026&&abs(p.y-.257)<.018)housing=vec3(.049,.097,.077);
            }
        }
    }
    col=mix(col,housing,chamber*(1.-within));
    if(layer<1.43&&layer>.013)col=mix(col,primary,chamber);
    col+=vec3(.18,.416,.27)*kick*exp(-abs(p.y-.17*sin(age*37.))*16.);
    return col;
}
