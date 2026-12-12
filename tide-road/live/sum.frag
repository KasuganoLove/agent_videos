#version 430
in vec2 texcoord;
uniform highp sampler2D src;
out vec4 result;
void main(){vec3 c=max(vec3(0.),texture(src,texcoord).rgb);result=vec4(c*c,1.);}
