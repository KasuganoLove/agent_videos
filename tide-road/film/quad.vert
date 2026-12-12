#version 430
out vec2 texcoord;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    texcoord=p;
    gl_Position=vec4(2.*p-1.,.9999999,1);
}
