#version 430
// Two live cameras, one physical rider. The aperture crosses the rider in
// space, so the tyre can have two distinct sets of spokes at the same time.
in vec2 texcoord;
out vec4 final;
uniform sampler2D leftScene,rightScene,noiseTex;
uniform int nextEra,prevEra;
uniform vec2 resolution,anchor;
uniform float q;
float noise(vec2 p){return texture(noiseTex,p/256.).r;}
float smoothNoise(vec2 pt){vec2 f=fract(pt);return noise(floor(pt)+f*f*(3.-2.*f)+.5);}
float shape(float d,float r){return 1.-smoothstep(r,r+1.24/resolution.y,abs(d));}
float starlight(vec2 p,float s) {
    float d=length(p);
    return exp(-d*s*1.72)+.66*exp(-(abs(p.x)*.10+abs(p.y))*s*14.)
               +.70*exp(-(abs(p.x)+abs(p.y)*.087)*s*14.);
}
void main() {
    vec2 uv=texcoord;
    vec3 a=texture(leftScene,uv).rgb,b=texture(rightScene,uv).rgb;
    float aspect=resolution.x/resolution.y;
    vec2 p=(uv-anchor)*vec2(aspect,1.);
    float u=p.x+q*aspect*(.61+.46*q*q);
    float y=uv.y-.5;
    float direction=float((nextEra%3)-1);
    float x=u+(y*.034+.064*y*y)*direction;
    float distance=abs(x);
    float inside=smoothstep(-.0013,.0013,x);
    vec3 col=mix(a,b,inside);
    vec3 copper=vec3(.63,.284,.107),gold=vec3(1.,.789,.414);
    float clear=1.-smoothstep(.805,1.,abs(q));
    float wave=smoothNoise(vec2(y*23.,u*11.)+q*1.14);
    float grain=noise(gl_FragCoord.xy);
    if(nextEra==6) {
        // A whirlpool first appears inside the extinguished lantern.
        float radius=length(p);
        float az=atan(p.y,p.x);
        float ring=pow(clamp((q+.031)/.957,0.,1.),1.56)*1.84;
        float bend=radius*(1.+.046*sin(4.*az+radius*11.-q*4.)+.028*sin(7.*az+q*8.));
        float r=ring-bend;
        float mask=smoothstep(-.017,.014,r)*smoothstep(-.04,.037,q);
        col=mix(a,b,mask);
        if(q>-.21){
            float glow=starlight(p,35.)*exp(-abs(q)*9.)*smoothstep(-.21,-.045,q);
            float dashes=.46+.54*smoothstep(.34,.58,smoothNoise(vec2(az*8.-q*16.,radius*89.)));
            vec3 tones=mix(vec3(.19,.75,.99),vec3(1.,.85,.34),step(.7,wave));
            col+=vec3(.45,.77,1.)*glow+clear*tones*dashes*smoothstep(-.02,.112,q)*
                 (.45*exp(-abs(r)*43.)+.33*shape(r,.003)+.34*shape(r-.053,.0015));
        }
    } else if(nextEra==19) {
        // The light turns on at the downbeat with no slide or change of camera.
        float e=exp(-abs(q)*11.);
        float screen=smoothstep(-.008,.42,q);
        float spark=smoothstep(-.006,-.001,q);
        // The first frame on the beat is already lit. The old architecture
        // lingers behind the trace until the field of the tube settles.
        col=mix(a,b,screen);
        col+=spark*(1.-screen)*vec3(.47,1.13,.7)*max(.0,b.g-.26)*1.53;
        col+=spark*vec3(.097,.49,.25)*e*(.25+.43*exp(-abs(y-q*2.8)*69.));
    } else if(nextEra==11||nextEra==3||nextEra==15||nextEra==17) {
        float dir=nextEra==17?-1.:1.;
        float db=.024*(smoothNoise(vec2(4.*q,y*15.))-.47)+.011*(wave-.52)
                  +.016*(noise(vec2(.15*q,y*392.))-.5);
        float z=x+dir*(.08*sin(y*6.+q*.69)+db);
        vec3 ink=nextEra==17?vec3(.84,.207,.052):vec3(.08,.14,.147);
        float a0=smoothstep(-.002,.002,z);
        float fibres=smoothNoise(vec2(q+z*21.,uv.y*197.));
        float bristle=shape(z,.002+fibres*.015)*.89+shape(z+.025,.002)*fibres;
        float jet=exp(-abs(z)*23.)*(.15+.20*grain);
        col=mix(mix(a,b,a0),ink,clamp(bristle+jet,0.,1.)*clear);
        col+=gold*clear*(.56*shape(z-.012,.001)+.18*shape(z-.018,.0007));
    } else if(nextEra==8||nextEra==1) {
        float goldLight=exp(-abs(x)*22.);
        col=mix(a,b,smoothstep(-.025,.025,x));
        col+=clear*gold*(.42*goldLight+.21*exp(-abs(x)*5.2)+.44*shape(x,.0035)+.22*shape(x+.017,.0017));
        col+=clear*.55*gold*starlight(vec2(x,.34*y+.087*sin(3.5*q)),19.);
    } else if(nextEra>=20||nextEra==22||nextEra==23||nextEra==24) {
        float s=nextEra==20||nextEra==21?.026:.013;
        float r=floor(uv.y/s);
        float d=u+floor(4.*(smoothNoise(vec2(.57,r))-.5))*s;
        vec3 neon=nextEra==20?vec3(.68,.98,.47):nextEra==22?vec3(1.,.43,.8):vec3(.37,.96,.97);
        col=mix(a,b,step(0.,d))+neon*clear*(.27*exp(-abs(d)*39.)+.78*shape(d,.003));
        if(abs(d)>.007&&abs(d)<.134){
            float blink=step(.83,smoothNoise(vec2(floor(d/s),r)));
            col=mix(col,neon,.67*blink*clear);
        }
    } else if(nextEra==5||nextEra==18) {
        float r=x-.18*y+.115*(smoothNoise(vec2(y*10.,q))-.45)+.017*(smoothNoise(vec2(y*66.,q))-.5);
        col=mix(a,b,smoothstep(-.002,.002,r));
        col+=clear*vec3(.47,.79,.96)*(.62*shape(r,.0023)+.41*exp(-abs(r)*28.));
    } else {
        // Bevelled stiles with era-specific inlay, fluting and cast contact.
        float width=(nextEra==4?.034:nextEra==14?.042:nextEra==10?.031:.039);
        float t=x/width;
        vec3 dark=vec3(.144,.095,.068);
        vec3 wood=nextEra==4?vec3(.864,.202,.081):nextEra==14?vec3(.045,.346,.296):
            nextEra==13?vec3(.154,.427,.408):nextEra==2?vec3(.109,.23,.36):
            nextEra==10?vec3(.235,.222,.205):nextEra==7?vec3(.083,.14,.212):vec3(.482,.186,.108);
        float inside1=shape(t,1.);
        float sheen=smoothstep(-1.,-.16,t)*(.7-.31*smoothstep(.19,.91,t));
        vec3 st=mix(dark,wood,.27+sheen);
        float strip=shape(abs(t)-.86,.068)+shape(abs(t)-.54,.027);
        vec2 k=vec2(t,fract((uv.y*1.91+q*.031)/width*.31)*2.-1.);
        float filigree=abs(.87*abs(k.x)+abs(k.y)-.36);
        float pattern=shape(filigree,.029)+.46*shape(k.x,.048);
        if(nextEra==7)pattern=step(.84,cos(k.y*6.283))*.9;
        if(nextEra==4)pattern=shape(abs(k.y)-.88,.065)*.82;
        st=mix(st,mix(copper,gold,.51+sheen*.75),clamp(strip+pattern,0.,1.));
        st+=.057*(grain-.5)+.018*sin(t*17.)+.14*exp(-abs(t+.7)*12.);
        col*=1.-.36*clear*exp(-max(0.,x-width)*23.)*step(.0,x);
        col=mix(col,st,clear*inside1);
        col+=gold*clear*(.45*shape(x+width,.0012)+.19*exp(-abs(x+width)*110.));
    }
    final=vec4(col,1.);
}
