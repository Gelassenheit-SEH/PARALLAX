#version 330
layout(location=0) in vec3 p;
layout(location=1) in vec3 color;
layout(location=2) in vec3 s2;
layout(location=3) in vec3 c2;
layout(location=4) in vec3 s3;
layout(location=5) in vec3 c3;
layout(location=6) in float obj;
uniform vec3 target;
uniform float phase,lift,bow,wind;
uniform bool casting;
out vec3 lightPos;
uniform vec3 orbit;
uniform float aspect,release,pan;
out vec3 pos,c,view;
flat out float id;
void main(){
 float a=orbit.x,b=orbit.y,d=orbit.z;
 vec3 dir=vec3(cos(a)*cos(b),sin(b),sin(a)*cos(b));
 vec3 right=vec3(sin(a),0,-cos(a));
 vec3 eye=target+dir*d+vec3(0,lift+(target.y>0.?0.:mix(1.365,.67,smoothstep(2.3,6.,d))),0);
 pos=p+wind*(s2*sin(2.*phase)+c2*cos(2.*phase)+s3*sin(3.*phase)+c3*cos(3.*phase));
 if(obj==1. || obj==2.){
    float f=smoothstep(1.41,1.68,p.y);
    pos.x+=(obj==1.?-.027:.046)*release*f;
    pos.y+=.021*release*f;
 }
 if(obj==4.){
    vec3 pivot=vec3(-.193,1.464,-.369);
    vec3 axis=normalize(vec3(.286,0.,-.958));
    vec3 q=pos-pivot;
    pos=pivot+cos(bow)*q+sin(bow)*cross(axis,q)+(1.-cos(bow))*dot(axis,q)*axis;
 }
 vec3 light=normalize(vec3(-.46,.85,-.38));
 vec3 u=normalize(cross(light,vec3(0,1,0)));
 vec3 q=pos-vec3(-1.,1.,0.);
 lightPos=vec3(dot(q,u)/6.,dot(q,cross(u,light))/6.,-dot(q,light)/7.);
 if(casting){gl_Position=vec4(lightPos,1);return;}
 view=eye-pos;
 float z=dot(view,dir);
 gl_Position=vec4(-dot(view,right)*3.36/aspect,-dot(view,cross(dir,right))*3.36,z*1.002-.08,z);
 gl_Position.x-=.24*pan*z;
 c=color;id=obj==4.?1.:obj;
}
