// The colour is evaluated on the actual moving surface in bind coordinates.
// Decorative parts carry a distinct mark, so enamel, cloth, brush and brass
// retain their individual response even when the palette collapses to two tones.
float lumaP(vec3 c){return dot(c,vec3(.24,.63,.13));}
// A group of tapered, broken rain strokes with a bare paper gap on their
// leading side. Position and inclination are derived from the cliff itself.
float rainDots(vec2 p,float slope) {
    p.x+=.31*sin(p.y*1.08)+.123*sin(1.82*p.y);
    vec2 tile=floor(p);
    float seed=hash21(tile);
    vec2 f=fract(p)-(.22+.56*vec2(hash21(tile+43.),hash21(tile+7.1)));
    f.x+=f.y*(slope+.43*seed);
    f.x*=3.9+5.2*seed;
    f.y*=3.18+1.34*hash21(tile+18.);
    return (1.-smoothstep(.34,.99,length(f)))*(.4+.6*seed);
}
float rockInk(vec3 w,vec3 n,float height,float d,float ink) {
    vec2 g=vec2(w.x+.513*w.z,w.y);
    float pool=fbm(g*vec2(.247,.12)+w.z*.013);
    float drift=fbm(g*vec2(.331,.455)+pool*2.9);
    vec2 fold=g+vec2(.98*pool+.53*drift,1.14*drift);
    float ledge=fbm(fold*vec2(.532,.91));
    float stroke=fbm(fold*vec2(7.33,1.26)+.94*ledge);
    float broad=smoothstep(.34,.64,pool+.38*drift-.185-.132*n.x);
    float cliff=(1.-smoothstep(.015,.089,abs(ledge-.485)))*smoothstep(.44,.701,stroke);
    vec2 panel=fold*vec2(5.27,2.91);
    float dots=rainDots(panel,(drift-.56)*1.74)+.54*rainDots(panel*1.86+12.4,.21*n.x);
    float ridge=smoothstep(.625,.71,ledge*.75+.25*drift)+.64*(1.-smoothstep(0.,2.3,height));
    float marks=.5*cliff+.79*dots+.226*(stroke-.28);
    float wash=.053+.31*broad+.39*ink+.139*(.5-n.x*.5)+.15*(drift-.5);
    wash+=marks*(.11+.281*broad)+ridge*(.19+.28*marks);
    // Intermittent, unpainted drift banks cross the families of mountains.
    float breath=fbm(vec2(g.x*.104+time*.016,.51+g.y*.389+.43*pool));
    float wisps=smoothstep(.44,.67,breath+.11*drift)*.793;
    float valley=1.-smoothstep(-7.,8.7,g.y+6.6*(pool-.5));
    float density=1.-.56*smoothstep(11.,91.,abs(w.z))-.13*smoothstep(83.,149.,d);
    float mist=clamp(.81*valley+wisps*(.39+.63*valley),0.,1.);
    return mix(wash*density,.02, mist);
}
void periodLight(inout vec3 c,inout float weight,vec3 w,vec3 n,vec3 view,float lit,float ramp,float d,bool actor) {
    int tag=int(local_uv.x+.5)-100;
    vec3 ochre=vec3(.73,.34,.13),rice=vec3(.925,.901,.784),soot=vec3(.086,.129,.141);
    bool custom=tag>=21;
    bool bike=tag>=14&&tag<=18;
    bool eye=tag>=10&&tag<=12;
    bool mantle=tag==13||(tag==1&&kind==5);
    bool bill=tag==2&&rest.x>.306&&pig.r>pig.b*1.36;
    bool body=tag==1||tag==2||tag==3||tag==4||tag==5||tag==6;
    bool outline=kind==3||tag==12;
    bool luminous=kind==6||kind==27||kind==19;
    float light=lumaP(pig);
    float f=clamp(abs(dot(n,view)),0.,1.);
    float rim=pow(1.-f,2.1);
    vec2 st=actor?rest.xy+rest.z*vec2(.277,-.164):w.xy+w.z*vec2(.351,.069);
    if(actor)weight=.91;
    if(era==5&&actor){
        vec3 navy=vec3(.047,.124,.193);
        vec3 white=vec3(.758,.907,.908);
        if(!custom&&!luminous&&!eye) {
            vec3 shell=mix(navy,white,smoothstep(.58,.94,light));
            if(mantle||bill)shell=mix(vec3(.72,.258,.037),vec3(1.,.719,.237),light);
            if(bike)shell=mix(navy,vec3(.42,.624,.681),step(.63,light));
            c=mix(c,shell*(.739+.385*step(.2,ramp)),.79);
            c+=vec3(.31,.572,.639)*rim*(.49+.55*step(.28,n.y));
        }
        if(!luminous)c+=lightning*vec3(.21,.37,.59)*(rim+.18);
        if(tag==1&&kind==4&&rest.y<1.58)c=mix(navy,white,.17+.23*rim);
    }
    if(era==6){
        if(actor||d<51.)c=strokes(pig,c,n,w,st,actor,tag,bill,mantle,luminous);
        weight=actor?.66:.26;
    }
    if(era==7&&actor&&!custom&&!luminous){
        float shine=smoothstep(.46,.61,reflect(-view,n).y);
        vec3 brass=mix(vec3(.51,.231,.097),vec3(1.,.728,.323),ramp*.49+.51*shine);
        vec3 steel=mix(vec3(.044,.091,.168),vec3(.255,.652,.677),shine*.57+.31*ramp);
        c=mix(steel,brass,step(.67,light));
        if(bill)c=mix(vec3(.434,.127,.058),brass,.61*shine+.24);
        if(tag==13)c=mix(vec3(.027,.20,.224),vec3(.199,.943,.893),.51+rim);
        if(tag==7||tag==8)c=brass;
        c+=vec3(.34,.784,.97)*rim*.68;
        weight=.72;
    }
    if(era==7&&actor&&!luminous){
        float warm=smoothstep(.0,.27,pig.r-pig.b);
        float band=smoothstep(.36,.412,reflect(-view,n).y);
        vec3 tint=mix(vec3(.076,.331,.452),vec3(.961,.477,.157),warm);
        if(custom)c=mix(c,tint*(.71+.42*band),.416);
        if(tag==2&&rest.x>.371)c=mix(c,vec3(.987,.633,.167),.29+.24*band);
        c+=vec3(.131,.071,.021)+rim*mix(vec3(.149,.524,.675),vec3(.573,.399,.167),warm);
    }
    if(era==8&&actor&&!custom&&!luminous&&tag==15) {
        if(kind==3)c=mix(c,vec3(.13,.098,.068),.23);
        if(kind==2)c=mix(c,vec3(.92,.57,.18),.24);
    }
    if(era==8&&actor&&tag==1&&kind==4&&rest.y<1.55){
        c=mix(vec3(.041,.144,.236),vec3(.912,.931,.863),
            step(.66,fract((rest.y+.047*rest.x)*24.)))*(.7+.34*ramp);
    }
    if(era==0){
        float loss=fbm(st*29.)+.22*val(st*117.);
        vec3 oxide=vec3(.417,.128,.061);
        if(actor){
            if(bike)oxide=vec3(.301,.093,.047);
            else if(bill)oxide=vec3(.732,.237,.083);
            else if(tag==4||tag==3)oxide=mix(vec3(.376,.102,.04),vec3(.631,.214,.079),light);
            else if(eye)oxide=light>.57?rice:vec3(.157,.059,.035);
            else if(custom)oxide=pig;
            else if(mantle)oxide=vec3(.848,.39,.131);
            if(kind==27)oxide=vec3(1.35,.832,.297);
            c=oxide*(.72+.44*loss+.094*ramp)+vec3(.087,.027,.008)*smoothstep(.63,.74,loss);
            weight=.33;
        }
    }
    if(era==2&&!actor) {
        float stop=smoothstep(28.39,29.71,time)*(1.-smoothstep(30.82,32.25,time));
        float temple=step(float(kind),39.);
        float key=.807+.19*step(.23,lit)+.051*n.y;
        float planar=temple>.5?.59+.352*stop:1.;
        vec3 fill=mix(c,pig*mix(key,1.,stop),planar);
        c=mix(fill,vec3(.921,.732,.445),.523*smoothstep(6.,68.,d));
        if(kind>=40)weight=.154;
        if(kind==8&&stop>.1)weight=mix(weight,.14,stop);
    }
    if(era==2 && actor){
        vec3 b=vec3(.078,.229,.277);
        vec3 hue=pig;
        if(!custom&&!eye&&!luminous){
            if(bike)hue=kind==18||kind==2?vec3(.998,.737,.217):vec3(.08,.277,.34);
            else if(bill)hue=mix(vec3(.8,.246,.088),vec3(.989,.716,.236),step(.56,light));
            else if(body)hue=mix(b,rice,step(.66,light));
            else hue=vec3(.902,.511,.14);
            if(outline)hue=vec3(.076,.121,.14);
        }
        if(!luminous)c=hue*(.84+.23*smoothstep(.24,.28,lit))+.02*(val(st*100.)-.5);
        weight=.81;
    }
    if(era==3){
        vec2 h=st*vec2(1.3,.36);
        if(actor) {
            float load=1.-light;
            float fibre=fbm(st*vec2(19.,84.)+.9*fbm(st*9.));
            float blot=fbm(8.*st+1.8*fibre);
            float soak=(.21+.69*(1.-f)+.16*blot)*smoothstep(.42,.79,light);
            float empty=load*smoothstep(.52,.79,fibre)*.32;
            float mist=smoothstep(.48,.85,light)*(.88-.72*smoothstep(1.26,2.2,st.y));
            c=vec3(max(.018,light-.17*soak-.11*rim+.079*(blot-.55)+empty-.14*mist*(1.-blot)));
            weight=1.;
        }else{
            float ink=clamp(1.-lumaP(c),0.,1.);
            float mineral=fbm(h*vec2(1.32,.71)+.8*fbm(h*1.74));
            float streak=fbm(h*vec2(7.8,.67)+mineral*3.9);
            if(kind==8&&vaux>=99.99){
                ink=rockInk(w,n,vaux-100.,d,ink);
                weight=.35+.46*ink;
            }else{
                if(kind==8)ink=ink*(1.02+.64*(.55-streak))+.068*(1.-mineral);
                else ink*=.91;
                if(kind==9&&n.y>.6)ink*=.62;
                ink*=.94-.22*smoothstep(9.,56.,d);
                if(kind==10||kind==11||kind==14||kind==22)
                    ink=max(ink,(.61+.28*streak)*(1.-.58*smoothstep(9.,81.,abs(w.z))));
                if(kind==10||kind==11||kind==22){
                    float among=smoothstep(3.4,7.2,abs(w.z))*(1.-smoothstep(-.4,6.3,w.y));
                    ink*=1.-.71*among;
                }
                if(kind==8&&abs(vaux-79.)<.1)ink=.48*(1.-smoothstep(21.,129.,d));
                if(kind==30)ink*=.33+.21*mineral;
                weight=kind==8?.62:.71;
            }
            float lift=1.-smoothstep(1.19,12.8,-w.y+.51*mineral);
            weight*=lift*lift;
            ink=mix(.04,ink,lift);
            c=vec3(clamp(1.-ink,.036,.983));
        }
    }
    if(era==10){
        c=vec3(light);
        weight=actor?.41:.31;
    }
    if(era==11||era==15) {
        if(kind==43&&era==15){
            float salt=fbm(st*vec2(4.6,8.71)+.8*fbm(st*4.));
            float dab=fbm(st*vec2(51.,3.28)+salt*5.);
            c=vec3(clamp(.41*light+salt*light+.56*smoothstep(.49,.79,dab)*.41,.016,.96));
        }else c=vec3(light);
        weight=actor?.74:.51;
    }
    if(era==4&&!actor){
        vec3 blue=vec3(.087,.201,.302);
        vec3 sand=vec3(.966,.812,.561);
        vec3 sea=vec3(.278,.526,.573);
        if(kind==36) {
            float peak=step(.711,light);
            float wash=smoothstep(.035,.879,(w.y+2.)/31.);
            c=mix(mix(vec3(.345,.575,.626),vec3(.088,.245,.389),wash),vec3(.968,.913,.769),peak);
            weight=.71;
        }else{
            vec3 block=mix(pig,pig*vec3(.534,.64,.77),.27*step(lit,.07));
            if(kind==8)block=mix(blue,sea,step(.381,light));
            if(kind==15)block=mix(sand,vec3(.764,.523,.312),.56*(1.-smoothstep(.15,.31,lit)));
            if(kind==9){
                block=mix(blue,mix(vec3(.503,.155,.103),vec3(.798,.257,.128),step(.31,lit)),step(.1,pig.r-pig.b));
                if(pig.r<.468)block=vec3(.176,.194,.187);
                if(light>.65)block=sand;
            }
            if(kind==14)block=mix(blue,sea,step(.39,light));
            if(kind==11)block=mix(blue,vec3(.541,.628,.363),step(.48,light));
            if(kind==10||kind==22){
                block=mix(vec3(.096,.247,.257),vec3(.319,.518,.394),step(.31,light));
                if(pig.r-pig.g>.14)block=mix(vec3(.81,.468,.422),vec3(.972,.808,.702),step(.59,light));
            }
            if(kind==23)block=mix(vec3(.869,.404,.39),vec3(.991,.895,.713),step(.821,light));
            c=mix(block,vec3(.871,.831,.689),.61*smoothstep(4.,106.,d));
            weight=(kind==11||kind==22)?.36:.858;
        }
    }
    if(era==4&&actor){
        vec3 hue=light>.76?vec3(.963,.912,.766):vec3(.113,.215,.345);
        if(custom||eye)hue=pig;
        else if(bill)hue=mix(vec3(.772,.191,.118),vec3(.943,.631,.238),step(.49,light));
        else if(mantle)hue=vec3(.823,.236,.138);
        else if(tag==3||tag==5||tag==4)hue=vec3(.094,.252,.407);
        else if(bike)hue=kind==18?vec3(.85,.627,.225):kind==1?vec3(.543,.143,.063):vec3(.115,.183,.255);
        if((tag==1||tag==5||custom)&&hue.b>hue.r*1.2){
            vec2 cell=st*vec2(9.,17.);
            vec2 a=vec2(fract(cell.x+.5*floor(cell.y))-.5,fract(cell.y)-.06);
            float shell=length(a*vec2(1.6,.87));
            float band=1.-smoothstep(.028,.066,abs(fract(shell*4.21)-.5));
            hue=mix(hue,vec3(.892,.871,.728),band*.59);
        }
        if(!luminous)c=hue*(.877+.198*step(.285,lit));
    }
    if(era>=12&&era!=15){
        if(kind==40||kind==41||kind==42)c=pig;
        if(kind==40)weight=.04;
    }
    if(era==13){
        vec2 p=vec2(st.x,st.y);
        float pigment=fbm(p*15.)-.5;
        if(actor&&!custom&&!luminous){
            c=kind==18?vec3(.863,.564,.146):vec3(.08,.146,.15);
        }else if(!luminous) c=pig;
        c*=.926+.14*abs(dot(view,n))+.126*pigment;
        weight=actor?1.:.56;
    }
    if(era==14) {
        vec3 cl=pig;
        if(actor&&!custom){
            if(tag==3||tag==4||tag==13)cl=vec3(.046,.37,.365);
            if(bike&&!luminous)cl=kind==18?vec3(.93,.73,.18):vec3(.08,.207,.209);
            if(bill)cl=mix(vec3(.68,.16,.114),vec3(1.,.75,.23),light);
        }
        if(!luminous)c=mist(cl*(.903+.159*lit)+.026,w,d);
        if(kind==18)c+=vec3(.127,.097,.049)*(.45+rim);
        weight=actor?.713:.471;
    }
    if(era==17){
        vec2 g=st;
        float trace=daub(vec2(g.y+sin(8.*g.x)*.065,g.x+.13*sin(g.y*6.21))*vec2(6.,34.));
        if(actor&&!custom){
            vec3 warm=vec3(.916,.371,.126);
            vec3 cold=mix(vec3(.016,.084,.118),vec3(.19,.34,.33),trace);
            if(body)c=mix(cold,vec3(.97,.725,.442),smoothstep(.56,.84,light));
            if(mantle||bill)c=mix(vec3(.476,.047,.021),warm,light);
            if(bike&&!luminous)c=mix(cold,vec3(.81,.244,.147),step(.669,light));
        }
        c*=.731+.514*trace;
        weight=actor?.961:.72;
    }
    if(era==20){c=pig;weight=0.;}
    if(era==24){
        float ready=smoothstep(-.004,.0,age-vaux);
        float travel=exp(-abs(age-vaux)*106.);
        float start=1.-smoothstep(.053,.92,age);
        float trace=max(start,ready);
        c=mix(vec3(.074,.193,.239),pig*(1.08+.094*rim),trace);
        c+=travel*vec3(1.74,1.19,.41);
        weight=.0;
    }
    if(era==21&&actor) {
        if(!custom&&!luminous){
            if(body&&!bill)c=mix(vec3(.496,.322,.763),vec3(1.,.91,.959),light);
            if(mantle)c=vec3(.964,.306,.62);
            if(bill)c=vec3(1.,.52+.34*light,.21+.16*light);
            if(bike)c=mix(vec3(.321,.114,.459),vec3(.968,.633,.996),light);
        }
    }
    if(era==22){
        if(actor&&!luminous&&!custom) {
            vec3 r=reflect(-view,n);
            float angle=.31+.31*r.y+.134*sin(r.y*12.+r.x*1.89);
            vec3 a=vec3(.12,.026,.221),b=vec3(.29,.968,.99),k=vec3(.982,.106,.647);
            c=mix(a,k,smoothstep(.04,.46,angle));
            c=mix(c,b,smoothstep(.41,.69,angle));
            if(bill)c=mix(c,vec3(1.,.544,.478),.438);
            if(tag==13)c=mix(b,vec3(1.),light*.3);
            if(tag==14||tag==17)c+=vec3(.117,.34,.355)*(.261+.739*rim);
            c+=vec3(.17,.51,.63)*rim;
        }
        if(kind==40)c=mix(pig,vec3(.761,.147,.62),smoothstep(4.,98.,d)*.91);
        if(w.y<.063&&!actor&&!luminous)c=vec3(.113,.042,.206)+.34*vec3(.624,.091,.367)*smoothstep(3.,13.,d);
    }
    if(era==23){
        if(actor&&tag==1&&rest.y<1.557)c=vec3(.868,.112,.292)*(.66+.53*ramp);
        if(!actor&&kind==40)c=vec3(.073,.442,.252)*(.67+.66*light);
    }
    if(era==18) {
        float low=.38+.61*exp(-.064*pow(abs(w.x-hero.x),2.)-.088*pow(abs(w.y-hero.y-1.62),2.));
        float substrate=low*(.78+.34*fbm(w.xy*3.246));
        if(actor)c=vec3(.018,.014,.021)+.013*fbm(st*6.);
        else c=pig*substrate;
        weight=.034;
    }
    if(era==19&&actor){
        c=vec3(float(tag)*.04,.0,.0);weight=.36;
    }
    if(era==19&&kind==56){c=vec3(.2,.0,.0);weight=3.75;}
    if(era==16){
        if(actor){
            c=custom?pig*.88:vec3(.089,.048,.036);
            if(!custom&&kind==18)c=vec3(.32,.112,.032);
            c+=vec3(.046,.016,.007)*fbm(st*51.);
        }else if(pig.r>.86&&w.z< -1.89){
            vec2 lamp=(w.xy-hero.xy-vec2(.2,1.62))*vec2(.31,.45);
            float q=exp(-.64*dot(lamp,lamp));
            c=mix(vec3(.754,.281,.103),vec3(1.25,.981,.572),q);
            c*=.936+.142*fbm(w.xy*vec2(1.,12.))+.006*sin(time*18.);
        }else c=mix(pig*.834,vec3(.85,.38,.125),.23);
        weight=.28;
    }
    if(era==12) {
        vec3 wash=vec3(.973,.854,.65);
        vec3 cl=pig;
        if(actor&&!custom) {
            if(tag==3||tag==4||tag==13)cl=vec3(.204,.42,.43);
            if(bike)cl=mix(vec3(.19,.148,.084),vec3(.52,.32,.11),light);
            if(bill)cl=mix(vec3(.71,.37,.153),vec3(.99,.73,.36),light);
        }
        if(!luminous)c=mist(mix(cl,cl*wash,.34)*(.88+.18*lit)+.034,w,d);
        weight=actor?.83:.63;
    }
}
