#version 330 core
layout(location=0) in vec3 corner;
layout(location=1) in vec3 center;
layout(location=2) in vec3 size;
layout(location=3) in float yaw;
layout(location=4) in vec3 paint;
layout(location=5) in vec3 chart;
out vec3 stroke;
uniform mat4 vp;
uniform vec3 eye;
uniform bool words,mesh;
out vec3 p, base, local, extent, uvw;
uniform float clock,powderShift;
void main(){
    stroke=chart;
    if(mesh){
        p=corner;
        // Powder and her crystal clear the inward face of the door and its handle.
        // Restore the original mark behind the leaf before its edge reveals her.
        if(chart.z<-.5 && corner.z>3.)
            p.z-=powderShift;
        base=paint;local=p;extent=uvw=vec3(0);
        gl_Position=vp*vec4(p,1);
        return;
    }
    vec3 q=corner*size;
    q.xz=mat2(cos(yaw),-sin(yaw),sin(yaw),cos(yaw))*q.xz;
    p=center+q;
    extent=size;
    uvw=corner;
    if(paint.r < -3.5) p+=vec3(.08*sin(clock*.5+center.y*13.),.1*cos(clock*.4+center.x*11.),.03*sin(clock+center.z));
    // Walk the long axis of each plank instead of projecting one grain across the room.
    vec3 b=corner*size;
    if(size.y>max(size.x,size.z)) stroke=vec3(b.y,b.x+b.z,6.);
    else if(size.z>size.x) stroke=vec3(b.z,b.x+b.y,6.);
    else stroke=vec3(b.x,b.y+b.z,6.);
    stroke.xy+=(words ? center.xz : chart.xy)+vec2(center.y*.65,center.y);
    local=q;
    base=paint;
    if(words){
        // Match the orthographic masks only near the two reading marks.
        float a=1.-smoothstep(.03,1.5,length(eye.xz-vec2(0,6.45)));
        float b=1.-smoothstep(.03,1.25,length(eye.xz-vec2(3.55,0)));
        p.xy-=a*vec2(p.x,p.y-1.68)*p.z/6.45;
        p.zy-=b*vec2(p.z,p.y-1.68)*p.x/3.55;
        float blend=smoothstep(.0,1.,abs(eye.x)/(length(eye.xz)+.001));
        base=mix(vec3(.48,.86,1.),vec3(1.,.84,.56),blend);
        base*=mix(.62+.28*sin(dot(center,vec3(157,96,111))),1.,a+b);
    }
    gl_Position=vp*vec4(p,1);
}
