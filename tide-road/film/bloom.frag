#version 430
in vec2 texcoord;
out vec4 frag;
uniform sampler2D src;
uniform vec2 stepUV;
uniform int passNo;
uniform float strength;
void main(){
    vec2 uv=texcoord;
    vec3 v=vec3(0.);
    if(passNo==0){
        v=texture(src,uv+stepUV*vec2(-1,-1)).rgb+texture(src,uv+stepUV*vec2(1,-1)).rgb
         +texture(src,uv+stepUV*vec2(-1,1)).rgb+texture(src,uv+stepUV*vec2(1,1)).rgb;
        v=max(vec3(0.),v*.25-.88)*strength;
    }else{
        v=texture(src,uv).rgb*.19648255;
        v+=.29690696*(texture(src,uv+1.411765*stepUV).rgb+texture(src,uv-1.411765*stepUV).rgb);
        v+=.0944704*(texture(src,uv+3.294118*stepUV).rgb+texture(src,uv-3.294118*stepUV).rgb);
        v+=.01038136*(texture(src,uv+5.17647*stepUV).rgb+texture(src,uv-5.17647*stepUV).rgb);
    }
    frag=vec4(v,1.);
}
