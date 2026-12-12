uniform sampler2D bezel;
vec2 nudge(float age){
    float q=age-3.6;
    return (1.-smoothstep(.11,.68,abs(q)))*vec2(.016*sin(q*72.),.023*cos(q*57.));
}
float flatHeart(vec2 p){
    p.y-=.31*sqrt(abs(p.x));
    return 1.-smoothstep(.67,.86,length(p));
}
vec3 feed(vec2 uv,vec3 film){
    float timeIn=smoothstep(.16,1.63,age);
    float open=1.-smoothstep(5.39,7.18,age);
    float narrow=timeIn*open;
    float halfWidth=mix(.5,9./(16.*2.4*2.),narrow);
    float insideFeed=smoothstep(.89,1.,narrow);
    float area=1.-smoothstep(halfWidth-.00025,halfWidth+.00025,abs(uv.x-.5));
    vec3 picture=film;
    vec2 pos=vec2((uv.x-.5)*2.4,uv.y);
    picture*=1.-insideFeed*.379*smoothstep(.70,.97,1.-uv.y);
    if(insideFeed>.0 && abs(pos.x)<.282){
        for(int i=0;i<12;i++){
            float index=float(i);
            float t=fract(age*.675+.23*index);
            vec2 anchor=vec2(.209-.023*sin(t*8.+index*5.3)-.017*index/12.,.39+t*.52);
            vec2 point=(pos-anchor)*vec2(64.,68.);
            float coverage=flatHeart(point)*.86*(1.-smoothstep(.57,.92,t))*smoothstep(.0,.13,t);
            vec3 tint=mix(vec3(1.,.293,.345),vec3(1.,.761,.218),sin(index*6.21)*.5+.46);
            picture=mix(picture,tint,coverage*insideFeed);
        }
        float row=uv.y-.231;
        if(row>0.&&row<.51&&pos.x<.19&&pos.x>-.26){
            vec2 strip=vec2((pos.x+.26)/2.4,fract(age*.153-row));
            vec4 note=texture(bezel,strip);
            float show=smoothstep(.0,.068,row)*(1.-smoothstep(.16,.326,row));
            picture=mix(picture,note.rgb,note.a*insideFeed*show);
        }
        vec4 frame=texture(bezel,vec2(uv.x,1.-uv.y));
        picture=mix(picture,frame.rgb,frame.a*insideFeed);
    }
    float f=(uv.x-.5)/(2.*halfWidth)+.5;
    float meter=1.-smoothstep(.002,.003,abs(uv.y-.018));
    picture=mix(picture,mix(vec3(.63,.61,.58),vec3(.976,.976,.946),step(f,age/7.2)),
          meter*(.4+.6*insideFeed)*smoothstep(.12,.31,age));
    return picture*area;
}
vec3 drawEditor(vec2 uv,vec3 paint,float distance,vec3 glowing){
    vec2 p=vec2(uv.x,1.-uv.y)*vec2(3840.,1600.);
    float open=smoothstep(.06,1.5,age)*(1.-smoothstep(8.06,9.53,age));
    vec4 chrome=texture(bezel,vec2(uv.x,1.-uv.y));
    vec2 g=abs(fract(p/71.5-.5)-.5);
    float grid=(1.-smoothstep(.003,.026,min(g.x,g.y)))*.031+.007;
    vec3 desk=vec3(.036,.091,.139)+vec3(.39,.89,1.)*grid;
    vec3 c=paint+desk*.037+vec3(.36,.83,1.)*grid;
    c+=glowing;
    float begin=.81,rate=7./30.;
    float line=(age-begin)/rate;
    float row=floor((p.y-212.)/42.);
    if(p.x<1984.&&p.y>1479.&&p.y<1516.)chrome.rgb=vec3(.043,.09,.141);
    if(row>=0.&&row<30.&&p.x<1984.){
        vec2 code=texture(bezel,vec2((33.+row*24.)/3840.,1497./1600.)).rg;
        float width=dot(round(code*255.),vec2(256.,1.));
        float cursor=172.+clamp(line-row,0.,1.)*width;
        if(p.x>cursor&&p.x>=154.)chrome.rgb=vec3(.043,.09,.141);
        if(line>=row&&line<row+1.){
            chrome.rgb+=vec3(.027,.063,.067);
            if(abs(p.x-cursor)<2.8)chrome.rgb=vec3(.97,.71,.29);
        }
    }
    return mix(c,chrome.rgb,open*chrome.a);
}
