#version 330
in vec3 pos,c,view,lightPos;
flat in float id;
uniform int mode;
uniform bool casting;
uniform sampler2DShadow shadowMap;
uniform float phase,coda,quiet,attention,focus;
uniform vec3 target;
out vec4 frag;

float hash(vec2 p){
    vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float mist(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float visibility(float nl){
    vec3 q=lightPos*.5+.5;
    if(any(greaterThan(abs(lightPos),vec3(.99))))return 1.;
    q.z-=.00052+.00084*(1.-nl);
    float s=0.;
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        s+=texture(shadowMap,q+vec3(vec2(i,j)/1536.,0.));
    return s/9.;
}
void main(){
    if(casting)return;
    if(mode!=0){frag=vec4(id==3.?1.:0.,id==1.?1.:0.,id==2.?1.:0.,1);return;}
    vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
    vec3 v=normalize(view),key=normalize(vec3(-.46,.85,-.38));
    float nl=max(dot(n,key),0.),sun=visibility(nl);
    float edge=pow(1.-max(dot(n,v),0.),3.);
    float spec=pow(max(0.,dot(n,normalize(v+key))),32.);
    float fill=max(0.,dot(n,normalize(vec3(.7,.35,.51))));
    vec3 lit=c*(vec3(.28,.31,.41)+vec3(.43,.53,.68)*sun*nl+.17*fill);
    lit+=vec3(.37,.67,1.)*(.24*edge+.29*spec*sun);
    // Blue skylight separates hair and cloth from the skyline.
    if(id!=0.)lit+=vec3(.09,.145,.21)*(.24+.76*edge)*(.6+.4*n.y)+.073*c;
    float r=length(pos.xz);
    if(id==0.){
        lit*=.39+.13*sun;
        if(abs(pos.y)<.025){
            vec2 a=pos.xz+vec2(.43,.36),b=pos.xz-vec2(1.14,0.);
            vec2 foot=pos.xz+vec2(3.92,0);
            float d=target.y>0.?min(dot(a,a),dot(b,b)):r*r;
            lit*=1.-.74*exp(-9.*min(d,dot(foot,foot)));
        }
        if(r>7. && c.g>.52)lit+=.31*c;
    }
    // Sample low-lying vapour in world space, with a periodic crosswind.
    float dist=length(view);
    vec2 wind=vec2(sin(phase),cos(phase));
    vec2 p=pos.xz*.55+pos.y*vec2(.16,.43);
    float cloud=.72*mist(p+.27*wind)+.28*mist(2.6*p+.44*wind);
    float low=exp(-2.2*abs(pos.y-.21));
    float far=smoothstep(4.6,13.,r);
    vec3 fog=vec3(.089,.153,.22)+vec3(.053,.086,.101)*cloud;
    fog+=vec3(.038,.066,.078)*(1.-smoothstep(.1,4.,abs(pos.y-1.7)));
    float density=.027*dist+.13*low*cloud+far*1.43;
    // Integrate a thin bank of mist along the visible ray, stopping at the surface.
    float path=min(dist,12.);
    float bank=0.;
    for(int i=0;i<6;i++){
        vec3 s=pos+view-v*(path*(float(i)+.5)/6.);
        float layer=exp(-abs(s.y-.32)*2.45);
        float vapour=mist(s.xz*.68+wind*.45+vec2(.8,2.)*s.y);
        bank+=layer*smoothstep(.23,.86,vapour);
    }
    density+=bank*path*.049;
    fog+=vec3(.046,.067,.084)*min(1.,bank*.4+far*.55);
    if(id==3.)density+=.29;
    if(id==0. && r>7. && c.g>.52)density*=.71;
    if(coda>0.){
        float veil=id==3.?smoothstep(1.8,3.85,coda):id==0.?smoothstep(2.25,5.,coda):smoothstep(4.35,6.18,coda);
        density+=veil*(3.2+cloud);
        fog=mix(fog,vec3(.117,.184,.259),smoothstep(2.3,4.4,coda));
        if(id==1.||id==2.)lit+=smoothstep(2.,4.4,coda)*edge*c*.34;
    }
    if(id==0. || id==3.){
        density+=quiet*(.92+.82*cloud);
        fog=mix(fog,vec3(.043,.079,.145)+cloud*vec3(.035,.06,.083),quiet);
        lit*=1.-.55*quiet;
        if(id==3.){
            density*=1.-.53*attention;
            lit+=attention*(c*.28+vec3(.11,.16,.23)*edge);
        }
    }else{
        lit+=quiet*edge*vec3(.09,.16,.23);
        lit*=1.-.27*attention;
    }
    // Store the circle of confusion in alpha until the dialogue pass.
    float coc=smoothstep(.18,1.95,abs(1./gl_FragCoord.w-focus));
    frag=vec4(mix(lit,fog,1.-exp(-density)),coc);
}
