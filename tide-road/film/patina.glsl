vec3 stoneReturn(vec3 c,vec2 uv,float d,float edge,bool isBird) {
    vec2 v=uv*vec2(9.,4.5);
    float s=grainNoise(v*1.3+vec2(.347,.27));
    float t=grainNoise(v*4.7+s*6.);
    float g=grainNoise(v*18.6+2.8*t);
    float chisel=grainNoise(v*83.+s*g*2.);
    float rough=.114*(g-.5)+.191*(t-.5)+.096*(chisel-.5)+.061*(grainAt(uv*resolution)-.5);
    float line=abs(grainNoise(v*1.71+g*.321)-.462);
    float pit=smoothstep(.002,.013,line);
    float relief=.18*(1.-pit)*smoothstep(.375,.62,t);
    float wall=.33*s+.74+rough-relief;
    vec3 base=vec3(.799,.471,.264)*wall;
    float size=dot(uv-.5,uv-.5);
    float burn=1.-smoothstep(.57,.812,lum(c)*.96+rough);
    float isTower=1.-smoothstep(21.,27.,d);
    float tone=isBird?.984:clamp(.59*burn+.22*edge+.069*rough,.0,.87);
    vec3 pigment=vec3(.229,.051,.027)*(.68+wall*.41);
    vec3 fresco=mix(base,pigment,tone*(.97-.464*smoothstep(.68,.88,g*.52+chisel*.48)));
    if(d>41.&&d<490.)fresco=mix(base,fresco,.72);
    fresco*=1.-smoothstep(.059,.54,size)*.442;
    vec2 lens=(uv-beacon.xy)*vec2(2.4,1.);
    float glow=.707*exp(-length(lens)*18.)+.21*exp(-length(lens)*5.75);
    fresco+=vec3(.989,.641,.184)*glow;
    float phase=(time-143.48)*.702+uv.y*.44+uv.x*.55+t*.26+g*.066;
    float front=smoothstep(1.16,1.73,phase);
    return mix(c,fresco,front);
}
