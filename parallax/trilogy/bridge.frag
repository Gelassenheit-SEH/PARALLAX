#version 330
uniform sampler2D leftFrame,rightFrame,manuscript,nameInk;
uniform float progress,matchTime;
uniform int act;
in vec2 uv;
out vec4 pixel;
float hash(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=smoothstep(0.,1.,fract(p));
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec3 grade(vec3 c,int scene){
    float l=dot(c,vec3(.21,.72,.07));
    vec3 cool=vec3(.012,.029,.053);
    if(scene==0)c=mix(c,vec3(l),.09)*vec3(.97,.97,1.04);
    if(scene==1)c=mix(c,vec3(l),.14)*vec3(.94,.93,1.);
    if(scene==2)c*=vec3(1.04,1.01,1.);
    return c+cool*max(0.,1.-l*3.)*(scene==2?.15:.52);
}
// Test stroke time before filtering, otherwise blank pixels leak future ink.
vec3 mark(ivec2 point,float time){
    vec4 m=texelFetch(manuscript,point,0);
    return mix(vec3(1.),m.rgb,smoothstep(m.a-.012,m.a+.012,time));
}
void main(){
    vec3 c=grade(texture(leftFrame,uv).rgb,act);
    vec2 p=uv-.5;
    if(act==4){
        c=texture(leftFrame,uv).rgb;
        if(matchTime>=0.){
            float t=matchTime;
            float u=smoothstep(.67,2.45,t);
            float aspect=float(textureSize(leftFrame,0).x)/float(textureSize(leftFrame,0).y);
            float width=.287*min(1.,1.84/aspect);
            vec2 home=vec2(.635,.856);
            vec2 st=(uv-mix(home,vec2(.50,.494),u))/mix(vec2(width,.30*width*aspect),vec2(.94/aspect,.43),u);
            st.x+=.022*sin(t*53.)*step(.84,hash(vec2(floor(t*18.),floor(uv.y*97.))))*sin(3.14159*u);
            vec4 ink=texture(nameInk,clamp(.5+st*vec2(1.,-1.),.001,.999));
            vec3 name=mix(ink.rgb,vec3(.96,.085,.88)*ink.b,smoothstep(.6,2.36,t));
            c=mix(c,name*ink.a,smoothstep(0.,.67,t));
            vec3 chair=texture(rightFrame,uv).rgb;
            float paint=smoothstep(.18,.52,min(chair.b,chair.r)-chair.g);
            c=mix(c,chair*mix(paint,1.,smoothstep(2.73,3.95,t)),smoothstep(2.29,2.46,t+.22*st.x));
        }
    }else if(progress>0.){
        // A dry brush passes over the frame, leaving the reverse side of the page.
        float t=progress;
        vec2 q=vec2(uv.x,uv.y+.21*uv.x);
        float fibre=noise(q*vec2(8.,410.));
        float tooth=noise(q*vec2(4.,31.));
        float stroke=.57*uv.x+.18*q.y+.14*tooth+.08*fibre;
        float cover=smoothstep(stroke-.07,stroke+.07,t*5.5);
        float lift=smoothstep(stroke-.07,stroke+.07,(t-.79)*5.5);
        vec3 next=grade(texture(rightFrame,uv).rgb,act+1);
        vec2 res=vec2(textureSize(leftFrame,0));
        vec2 st=p*res/vec2(960,540)/min(res.x/960.,res.y/540.)+.5;
        float grain=hash(floor(uv*res));
        float mottling=noise(uv*4.)+.46*noise(uv*13.)+.22*noise(uv*49.);
        float edge=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
        float fold=abs(st.x-.507+.004*noise(st*10.));
        float age=.18*(mottling-.79)+.072*(grain-.5)+.06*(fibre-.5)
            -.22*exp(-edge*19.)*(.6+tooth)-.125*exp(-fold*310.)+.065*exp(-abs(fold-.005)*350.);
        vec3 paper=vec3(.89,.78,.59)+age*vec3(.76,1.,1.19);
        vec2 coord=clamp(st,.001,.999)*vec2(textureSize(manuscript,0))-.5;
        ivec2 ij=ivec2(coord);
        vec2 f=fract(coord);
        paper*=mix(mix(mark(ij,t),mark(ij+ivec2(1,0),t),f.x),
                    mix(mark(ij+ivec2(0,1),t),mark(ij+ivec2(1),t),f.x),f.y);
        vec3 leaf=mix(c,paper,cover);
        if(act==0)c=mix(leaf,next,lift);
        else{
            // Wet cobalt grows out of the flare tip, drifting up before the fog clears.
            float u=max(0.,(t-.682)/.318);
            vec2 v=(st-vec2(.428,.711))*vec2(1.778,1.);
            vec2 a=v*4.-vec2(.75,1.8)*u;
            float swirl=noise(a+noise(2.*a))+.45*noise(2.8*a)+.17*noise(7.*a);
            float dist=length(v-vec2(.085,.17)*min(1.,u*3.));
            float spread=1.98*u-dist+.35*(swirl-.81);
            float bloom=smoothstep(.0,.17,spread)*smoothstep(.0,.095,u);
            vec3 smoke=mix(vec3(.023,.13,.32),vec3(.17,.65,.92),smoothstep(.35,1.48,swirl));
            smoke=mix(smoke,vec3(.14,.24,.34),smoothstep(.24,.83,u));
            c=mix(leaf,smoke,bloom);
            c=mix(c,next,smoothstep(.51,.99,u+.14*(swirl-.81)));
            c=mix(c,next,smoothstep(.91,1.,u));
        }
    }
    pixel=vec4(c*(1.-.15*smoothstep(.27,.71,length(p))),1.);
}
