// Rotate an actual camera about its animated target. At (0,0,1) the original
// matrices are used verbatim. No reprojection of a flat film frame.
function orbit(p,yaw,pitch,zoom) {
  const cam=Array.from(p.subarray(96,99)),target=Array.from(p.subarray(184,187));
  function norm(v){const l=Math.hypot(...v)||1;return v.map(x=>x/l);}
  function cross([a,b,c],[x,y,z]){return [b*z-c*y,c*x-a*z,a*y-b*x];}
  function dot(v,w){return v[0]*w[0]+v[1]*w[1]+v[2]*w[2];}
  const dir=cam.map((v,i)=>v-target[i]);
  const length=Math.max(.12,Math.hypot(...dir)),r=length/zoom;
  const h=Math.atan2(dir[0],dir[2])+yaw;
  const a=Math.max(-1.47,Math.min(1.47,Math.asin(dir[1]/length)+pitch));
  const z=[Math.sin(h)*Math.cos(a),Math.sin(a),Math.cos(h)*Math.cos(a)];
  const eye=z.map((v,i)=>v*r+target[i]);
  const side=norm(cross([0,1,0],z)),up=cross(z,side);
  const x=side.map((v,i)=>v*Math.cos(p[188])+up[i]*Math.sin(p[188]));
  const y=cross(z,x);
  const near=.045,far=1400.,v=1/Math.tan(p[187]*Math.PI/360),u=v/2.4;
  const m=(far+near)/(near-far),b=2*far*near/(near-far);
  for(let k=0;k<3;k++){
    p[4*k]=x[k]*u;p[4*k+1]=y[k]*v;p[4*k+2]=z[k]*m;p[4*k+3]=-z[k];
    p[16+k]=x[k]/u;p[20+k]=y[k]/v;p[24+k]=eye[k]/b;p[28+k]=eye[k]*m/b-z[k];
  }
  p[12]=-dot(x,eye)*u;p[13]=-dot(y,eye)*v;p[14]=b-dot(z,eye)*m;p[15]=dot(z,eye);
  p[19]=0;p[23]=0;p[27]=1/b;p[31]=m/b;
  p.set(eye,96);p.set(eye,100);p[172]=p[172]*r/length;
  if(p[179]>-500) {
    const offset=2*p[179];
    p[101]=offset-eye[1];
    p.copyWithin(64,0,32);
    for(let i=0;i<4;i++){
      p[68+i]=-p[4+i];p[76+i]+=p[4+i]*offset;
      p[81+i*4]=offset*p[19+i*4]-p[17+i*4];
    }
  }
}
