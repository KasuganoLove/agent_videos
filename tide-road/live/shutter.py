"""An analytic shutter interval projected from the original joint and camera matrices.
The new attachment contains motion in UV per exposure. It is not optical flow derived
from movie frames. In exact mode the same shaders can run with integration disabled.
"""

def add_motion(bank):
    uniforms='''
uniform mat4 openVP;
uniform mat4 closeVP;
uniform float rangeRatio;
vec2 exposureVelocity(vec3 a,vec3 b) {
    vec4 startPoint=openVP*vec4(a,1.);
    vec4 endPoint=closeVP*vec4(b,1.);
    if(startPoint.w<=.001||endPoint.w<=.001)return vec2(0.);
    return clamp((endPoint.xy/endPoint.w-startPoint.xy/startPoint.w)*.5,
                    vec2(-.13),vec2(.13))*rangeRatio;
}
'''
    key='light.vert'
    s=bank[key].replace('uniform mat4 VP;',uniforms+'\nuniform mat4 VP;\nout vec3 exposurePath;')
    s=s.replace('world=(m*vec4(ipos,1.)).xyz;', 'world=(m*vec4(ipos,1.)).xyz;vec3 bindWorld=world;')
    s=s.replace('gl_Position=VP*vec4(world,1);','''gl_Position=VP*vec4(world,1);
    exposurePath=vec3(.0,.0,1.);
    if(rangeRatio>.0) {
        vec3 a=world,b=world;
        if(id!=0){
            vec3 past=(bone[id+320]*vec4(ipos,1.)).xyz-bindWorld;
            vec3 future=(bone[id+640]*vec4(ipos,1.)).xyz-bindWorld;
            if((era==18||era==19||era==24)&&uv.x>99.){past.z*=.052;future.z*=.052;}
            if(era==16||era==20||era==21){
                if(uv.x>99.){past=vec3(0.);future=vec3(0.);}
            }
            a+=past;b+=future;
        }
        vec2 velocity=exposureVelocity(a,b);
        exposurePath=vec3(velocity*gl_Position.w,gl_Position.w);
    }''')
    bank[key]=s
    extra='layout(location=2) out vec2 drift;\n'
    for key in ['light.frag','sea.frag']:
        s=bank[key]
        s=s.replace('void main(){',extra+'in vec3 exposurePath;\nvoid main(){\n    drift=exposurePath.xy/max(.0001,exposurePath.z);',1)
        if 'out vec2 drift' not in s:raise ValueError(key)
        bank[key]=s
    key='sky.frag'
    s=bank[key].replace('void main() {',uniforms+'\n'+extra+'void main() {\n    drift=vec2(0.);')
    s=s.replace('float a=dot(ray,sun);','''if(rangeRatio>.0 && era!=22) {
        vec3 skyPoint=eye+ray*456.;
        drift=exposureVelocity(skyPoint,skyPoint);
    }
    float a=dot(ray,sun);''')
    bank[key]=s
    key='composite.frag'
    s=bank[key]
    s=s.replace('c*=fade;', '''float moving=1.;
    if(era==24&&texcoord.x<.52)moving=1.-smoothstep(.0,1.41,age)*(1.-smoothstep(8.06,9.53,age));
    if(era==14&&min((.5-abs(texcoord.x-.5))*2.4,.5-abs(texcoord.y-.5))<.046)moving=0.;
    if(era==20) moving=1.-texture(bezel,vec2(texcoord.x,1.-texcoord.y)).a;
    if(era==23){
        float open=smoothstep(.16,1.63,age)*(1.-smoothstep(5.39,7.18,age));
        moving*=1.-texture(bezel,vec2(texcoord.x,1.-texcoord.y)).a*smoothstep(.89,1.,open);
        moving*=1.-smoothstep(.10,.117,abs(texcoord.x-.5))*smoothstep(.98,1.,open);
    }
    c*=fade;''')
    s=s.replace('c=mix(c,art.rgb,art.a*overlay);','moving*=1.-art.a*overlay;c=mix(c,art.rgb,art.a*overlay);')
    s=s.replace('final=vec4(c,1.);','final=vec4(c,moving);')
    bank[key]=s
    # The two worlds have already been exposed. Integrate the crossing
    # separately where its moving gold or ink edge sweeps across a pixel.
    s=bank['gate.frag']
    prefix,body=s.split('void main() {')
    _,body=body.split('    float aspect=resolution.x/resolution.y;',1)
    body=body.replace('final=vec4(col,1.);','return col;')
    bank['gate.frag']=prefix+'''
    uniform float widthTime;
    vec3 crossing(vec2 uv,vec3 a,vec3 b,float q){
        float aspect=resolution.x/resolution.y;
    '''+body+'''
    void main(){
        vec2 uv=texcoord;
        vec3 a=texture(leftScene,uv).rgb,b=texture(rightScene,uv).rgb;
        float x=(uv.x-anchor.x+q*(.61+.46*q*q))*2.4;
        if(widthTime==0.||nextEra==19||nextEra==6||abs(x)>.206){
            final=vec4(crossing(uv,a,b,q),1.);
            return;
        }
        vec3 flux=vec3(0.);
        for(int i=0;i<8;i++){
            float t=q+widthTime*((float(i)+.5)/8.-.5);
            vec3 c=max(vec3(0.),crossing(uv,a,b,t));
            flux+=c*c;
        }
        final=vec4(sqrt(flux*.125),1.);
    }
    '''
    return bank
