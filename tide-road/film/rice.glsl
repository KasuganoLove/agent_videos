// Wet ink, engraved stone and fine outline are three different transfers.
// The only colour in ink works comes from the paper, shared by actors and air.
float grainNoise(vec2 p) {
    vec2 i=floor(p);
    vec2 f=fract(p);
    return grainAt(i+.5+f*f*(3.-2.*f));
}
vec3 ricePaper(vec2 uv,vec3 c,float depth,bool rider,float edge,float crease){
    vec2 sheet=uv*vec2(2400.,1000.);
    vec2 d=1./resolution;
    vec2 unit=1./vec2(2400.,1000.);
    float baseGrain=grainAt(uv*resolution);
    float textureA=grainNoise(sheet*vec2(.27,.55));
    float textureB=grainNoise(sheet*vec2(.12,.055));
    float fibres=grainNoise(sheet*vec2(.038,.64)+textureB*4.);
    float cloud=grainNoise(sheet*.014);
    float patina=(.42*textureA+.26*textureB+.13*fibres+.19*cloud)-.5;
    vec2 drag=unit*vec2(.84*(textureB-.5)+.31*(fibres-.5),.78*(textureA-.5));
    float value=mix(lum(c),lum(texture(beauty,uv+drag).rgb),.71);
    if(era==15&&value>.975&&!rider){value=.99;edge=0.;crease=0.;}
    float cap=max(0.,min(1.,value));
    if(era==10) {
        // A black ink pad scuffs the raised areas; bruises and scratches run
        // through the passing procession and the bicycle alike.
        float grit=textureA*.41+baseGrain*.43+textureB*.16;
        float hole=smoothstep(.657,.784,grit)*.93;
        float lifted=smoothstep(.671,.791,(.59*baseGrain+.26*textureA+.15*cloud));
        float flecks=.037+.036*cloud+.26*lifted+.087*grit;
        float aura=0.;
        if(!rider&&depth<60.)for(int i=0;i<8;i++){
            aura=max(aura,smoothstep(1.,2.,texture(beauty,uv+compass[i]*unit*5.1).a));
        }
        float k=clamp(cap*(1.-hole)*(1.-.31*edge)*(rider?1.:.76-.68*aura)+flecks*.52+.092*patina,0.,1.);
        return mix(vec3(.009,.016,.023),vec3(.961,.933,.822),k);
    }
    float jet=0.,mean=0.;
    float sampleRadius=era==11?.93:era==3?1.34:3.26;
    for(int i=0;i<8;i++){
        vec2 u=compass[i];
        float n=lum(texture(beauty,uv+u*unit*sampleRadius*(.59+.91*textureA)).rgb);
        jet=max(jet,1.-n);
        mean+=n*.125;
    }
    float heroInk=(rider?1.:.75);
    float contrast=heroInk*max(edge,crease*.64);
    if(era==3&&!rider){
        float load=smoothstep(.018,.284,1.-cap);
        contrast*=mix(.12,.97,load)*(.94+.12*textureB);
    }
    float absorb=1.-cap;
    vec3 background=era==11?vec3(.996,.969,.889):era==15?vec3(.991,.99,.966):vec3(.959,.944,.891);
    if(era==11){
        // A single pressure edge rather than a black fill.
        float width=.92+.08*textureA;
        absorb=max(absorb,contrast*width);
        absorb+=max(.0,jet-absorb)*.12;
        absorb*=.963+.054*patina;
        if(!rider)absorb*=mix(.821,.522,1.-smoothstep(.082,.731,abs(uv.x-.47)*2.4));
    }else{
        float darkness=era==15?.97:1.02;
        absorb=max(absorb,contrast*(.73+.17*textureA)*(rider?1.:.83));
        absorb+=max(.0,jet-absorb)*(.11+.19*textureA);
        absorb=mix(absorb,1.-mean,(era==15?.12:.063));
        absorb*=darkness-(.29*patina+.086*(fibres-.5));
        absorb-=smoothstep(.71,.86,.38*fibres+.43*textureA+.19*baseGrain)*(era==15?.18:.053);
        if(era==3)absorb-=.026*(1.-smoothstep(.36,.87,absorb));
    }
    background+=vec3(.079,.086,.102)*patina+vec3(.016,.015,.009)*(baseGrain-.5);
    return mix(background,vec3(.031,.035,.036),clamp(absorb,0.,.996));
}
