#version 430
in vec2 texcoord;
uniform sampler2D inkPanel,goldPanel,nightPanel,lettering;
uniform float slide;
layout(location=0) out vec4 result;
vec3 inlay(vec3 left,vec3 right,float u){
    vec3 iris=mix(left,right,smoothstep(-.00028,.00028,u));
    iris=mix(iris,vec3(.317,.206,.121),1.-smoothstep(.0017,.0021,abs(u)));
    iris=mix(iris,vec3(.993,.838,.531),1.-smoothstep(.00094,.00132,abs(u)));
    return mix(iris,vec3(.999,.89,.67),.84*(1.-smoothstep(.00018,.00052,abs(abs(u)-.00291))));
}
void main(){
    vec2 uv=texcoord;
    float y=.5-uv.y;
    float t=.00074*(fract(sin(floor(y*1600.)*.439)*3546.1)-.5);
    float x=uv.x-.589+.079*y+.018*exp(-pow(abs((y+.316)/.145),2.))+.0038*sin(y*15.7)+.00105*sin(49.*y)+t;
    float z=uv.x-.733+.137*y+.0038*sin(y*15.7+4.47)+.00105*sin(49.*y+1.)+t;
    vec3 a=texture(inkPanel,uv).rgb,b=texture(goldPanel,uv).rgb,c=texture(nightPanel,uv).rgb;
    vec3 panel=inlay(inlay(a,b,x+slide),c,z+slide*.62);
    vec2 p=vec2((uv.x-.179)/.38,(y+.143)/.553);
    float d=dot(p,p);
    panel=mix(panel,vec3(1.,.961,.867),.912*exp(-1.72*d*d));
    vec4 title=texture(lettering,vec2(uv.x,1.-uv.y)-vec2(.019,.014));
    result=vec4(mix(panel,title.rgb,title.a),1.);
}
