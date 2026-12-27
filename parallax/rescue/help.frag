#version 330 core
in vec3 world,paint;
uniform float phase,angle,aspect;
uniform int section;
uniform bool cloud,proof,architecture;
uniform vec2 resolution;
out vec4 pixel;
void main(){
    if(proof){pixel=vec4(1);return;}
    vec2 uv=gl_FragCoord.xy/resolution-.5;
    vec3 n=normalize(cross(dFdx(world),dFdy(world)));
    vec3 p=world;
    // Keep interior rubble behind the exterior projection pane. Release
    // the cut gradually as the camera rounds the corner into the room.
    if(section==2 && !cloud && p.z>2.135+12.*smoothstep(0.,.58,angle)) discard;
    float flash=smoothstep(.585,.597,phase)*exp(-pow(abs(phase-.627)*32.,2.));
    float after=smoothstep(.58,.67,phase)*(1.-smoothstep(.71,1.,phase));
    vec3 l=vec3(0,.45,2.4)-p;
    float d=length(l);
    float lum=max(0.,dot(n,normalize(vec3(1.5,3.,2.1))));
    vec3 light=mix(vec3(.35,.45,.69),vec3(1.1,.95,.8),lum);
    light+=vec3(1.,.47,.17)*.58*max(0.,n.y+.2);
    float rim=pow(max(0.,1.-abs(dot(n,vec3(sin(angle),0,cos(angle))))),3.);
    vec3 c=paint*light+rim*vec3(.068,.11,.16);
    if(p.x< -3.1 && abs(p.z)<1.63)c+=vec3(.17,.39,.21)*exp(-.75*abs(p.y-1.25));
    if(paint.r>.90||paint.b>.96)c=paint*1.27;
    float interior=smoothstep(.27,1.45,angle);
    vec3 tint=mix(vec3(.45,1.22,.91),vec3(.93,.62,1.38),smoothstep(-2.4,2.6,-p.z+.49*p.y));
    c=mix(c,c*tint+vec3(.013,.022,.042)*lum,interior*(architecture?1.:.69));
    vec2 q=vec2(p.x+.44*p.z,p.y+.3*p.z);
    float brush=sin(q.y*65.+sin(q.x*13.)*1.75+sin(6.*q.y))*.036+sin(q.y*123.+sin(27.*q.x))*.022;
    c*=.89+brush;
    if(architecture && p.x< -3.20 && abs(p.z)<1.5)
        c*=.24+.72*exp(-1.6*abs(p.z+.26)-.75*abs(p.y-1.));
    if(architecture && p.z< -1.6 && abs(p.x)<1.55)
        c+=vec3(.015,.058,.105)*exp(-length(p.xy-vec2(.0,1.5)));
    c+=vec3(.016,.45,1.)*(flash*1.25+after*.46)*(1.+max(0.,dot(n,normalize(l))))/(.7+d*.44);
    bool foreground=section==2 && world.x>2.25;
    if(cloud)c=paint;
    vec2 ray=uv*vec2(aspect,1.)*5.28+vec2(2.4*sin(angle),1.31);
    float star=pow(abs(sin(atan(ray.y,ray.x)*8.+2.*sin(ray.x))),18.);
    c+=vec3(.19,.67,1.)*flash*(foreground ? .065 : 1.)*(1.+star*2.)*1.85/(.55+dot(ray,ray));
    c*=1.-.63*smoothstep(.27,.71,length(uv));
    pixel=vec4(c,1);
}
