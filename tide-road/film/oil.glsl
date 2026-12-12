// Brush flow is calculated in object space so that the broken colour clings
// to the moving feathers. A second set of marks rides on the sky and roofs.
float daub(vec2 brush) {
    float ridge=val(brush*vec2(.66,4.1));
    float hair=val(brush*vec2(2.05,3.8)+ridge*1.72);
    float knife=smoothstep(.44,.59,val(brush*.89+hair*.42));
    return dot(vec3(ridge,hair,knife),vec3(.32,.26,.42));
}
vec3 strokes(vec3 hue,vec3 physical,vec3 normal,vec3 w,vec2 st,bool rider,int tag,bool bill,bool mantle,bool glass) {
    vec2 p=st;
    float load=dot(hue,vec3(.299,.587,.114));
    vec3 cool=vec3(.044,.165,.322),cyan=vec3(.159,.743,.863),lemon=vec3(1.,.814,.251);
    float k=1.;
    if(!rider){
        float phi=fbm(vec2(w.x*.54+w.z*.41,w.y*.87));
        float d=daub(vec2(w.y+phi*.423,w.x+.461*w.z-.21*phi)*vec2(3.16,15.77));
        if(glass)return physical;
        return physical*(.864+.282*d)+(.053*cyan)*smoothstep(.61,.91,d);
    }
    if(glass)return physical;
    if(tag==2||tag==1||tag==3||tag==4||tag==5||tag==6||tag==21) {
        vec2 cp=tag==2?vec2(.132,2.08):vec2(-.267,1.392);
        vec2 v=rest.xy-cp;
        float r=length(v)+.015;
        float a=atan(v.y,v.x)*1.91+log(r)*1.75;
        vec2 field=vec2(1.3*cos(a)+.625*sin(a*2.)+r*.31,47.*r+.863*cos(2.*a));
        if(bill)field=vec2(st.x*9.,(st.y+.26*st.x-.11*st.x*st.x)*64.);
        float thick=daub(field);
        float slit=val(field*vec2(1.32,2.23));
        if(tag==21){
            vec3 tint=mix(hue*.56,hue*1.145,thick)+.099*cyan;
            return tint+.108*slit;
        }
        if(mantle)return mix(vec3(.89,.245,.044),lemon,slit);
        vec3 indigo=mix(vec3(.041,.102,.297),vec3(.085,.359,.735),thick);
        vec3 pale=mix(vec3(.49,.805,.894),vec3(.928,.963,.784),thick);
        vec3 body=mix(indigo,pale,smoothstep(.38,.83,load)*.67);
        if(tag==3||tag==4)body=mix(indigo,cyan,slit*.47);
        if(bill)body=mix(vec3(.82,.295,.043),lemon,clamp(.33*load+.71*thick,.0,1.));
        float gleam=smoothstep(.672,.798,slit)*smoothstep(.43,.66,thick);
        vec3 result=body*(.86+.26*step(.12,normal.y))+vec3(.12,.13,.17)*(slit-.28);
        return result+mix(cyan,lemon,bill?.87:.21)*gleam*.57;
    }
    if(tag>=10&&tag<=12)return mix(physical,hue,.41);
    if(tag==13)return mix(vec3(.957,.238,.04),vec3(1.,.826,.27),daub(p*vec2(10.,77.)));
    return mix(cool,vec3(.153,.485,.728),load)+.18*lemon*step(.671,load);
}
