#version 330 core
layout(location=0) in vec3 vertex;
layout(location=1) in vec3 data;
uniform float angle,phase,aspect;
uniform bool cloud;
out vec3 world,paint;
void main(){
    world=vertex;
    paint=data;
    if(cloud){
        float h=abs(phase-.70);
        float a=h*float(gl_InstanceID%37);
        vec3 q=vertex;
        q.xy=mat2(cos(a),sin(a),-sin(a),cos(a))*q.xy;
        // Thin the debris after alignment so the rear wall remains legible.
        float scale=1.-.4*smoothstep(.0,.1,h);
        scale*=1.-.59*smoothstep(.703,.747,phase);
        world=data+q*.034*scale;
        float v=fract(sin(float(gl_InstanceID)*8.9)*754.65);
        paint=mix(vec3(.042,.41,1),vec3(.74,1.,1.),v*v);
    }
    float c=cos(angle),s=sin(angle);
    vec3 view=vec3(c*world.x-s*world.z,world.y-1.76,s*world.x+c*world.z);
    float pitch=.195*sin(2.*angle);
    view.yz=mat2(cos(pitch),sin(pitch),-sin(pitch),cos(pitch))*view.yz;
    // One deterministic camera impulse for scenery, actors and fragments.
    float kick=smoothstep(.585,.606,phase)*(1.-smoothstep(.616,.692,phase));
    kick+=.39*smoothstep(.712,.741,phase)*(1.-smoothstep(.75,.933,phase));
    view.xy+=kick*vec2(.052*sin(phase*633.)+.025*sin(phase*380.),
                        .081*cos(phase*718.)+.026*sin(phase*527.));
    float radius=max(2.64,4.68/aspect)+1.06*sin(2.*angle);
    gl_Position=vec4(view.x/(radius*aspect),view.y/radius,-view.z/15.,1.);
}

