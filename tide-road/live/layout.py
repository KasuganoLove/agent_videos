"""Shader interfaces. The fragments are expanded directly from the film project."""
from bake import *
import re
PASSES=['light','shadow','sky','sea','bloom','air','composite','gate','trail']
GEOMETRY={'light','shadow','sea','trail'}
def files():
    bank={name+'.frag':source(name+'.frag') for name in PASSES}
    bank.update({name:source(name) for name in ['light.vert','quad.vert']})
    hub=Path(__file__).resolve().parent
    for f in ['copy.frag','sum.frag','exposure.frag','cover.frag']:   
        if (hub/f).is_file():bank[f]=(hub/f).read_text(encoding='utf8')
    return bank
def glsl_es(text,vert):
    precision='#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;\nprecision highp sampler2DShadow;'
    text=text.replace('#version 430',precision)
    text=text.replace('41.2*i)', '41.2*float(i))').replace('meta.x<0?', 'meta.x<0.?').replace('meta.x < 0)', 'meta.x < 0.)')
    if vert=='light.vert':
        text=text.replace('layout(std430, binding=1) readonly buffer Matrices { mat4 bone[]; };',
               '''uniform highp sampler2D joints;
mat4 jointMatrix(int i) {
    return mat4(texelFetch(joints,ivec2(0,i),0),texelFetch(joints,ivec2(1,i),0),
                texelFetch(joints,ivec2(2,i),0),texelFetch(joints,ivec2(3,i),0));
}''')
        text=re.sub(r'\bbone\[([^\]]+)\]',r'jointMatrix(\1)',text)
    # Several identifiers are reserved by the ES grammar.
    for name in ['sample','active','input','output','filter','common','patch','resource','subroutine','partition','cast','inline','external','precisionLevel','half','fixed','varying','smooth','flatInput','packed','centroid','attribute','atomic_uint']:
        text=re.sub(r'\b'+name+r'\b','tr_'+name,text)
    return text
def programs(web=True):
    from shutter import add_motion
    return {k:(glsl_es(v,k) if web else v) for k,v in add_motion(files()).items()}
def chapters():
    return [dict(id=p.id,name=p.title,ordinal=p.ordinal,en=p.en,date=p.date,frame=round(p.begin*60),
                 end=round(p.end*60),picked=round(p.picked*60)) for p in PARTS]
