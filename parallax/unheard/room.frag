#version 330 core
in vec3 p,base,local,extent,uvw;
in vec3 stroke;
out vec4 color;
uniform vec2 resolution;
uniform bool words;
uniform bool mesh;
uniform vec3 eye;
uniform float clock,doorOpen,powderShift;

float hash(vec2 t){ return fract(sin(dot(t,vec2(41.3,289.1)))*4358.54); }
float oval(vec2 t,vec2 radii){vec2 q=t/radii;return exp(-dot(q,q));}
// Broken paint loads: staggered strokes with a tapered tip, pigmented
// leading edge and a darker ridge below. Fade out subpixel bristles.
float dab(vec2 uv,vec2 size){
    vec2 q=uv/size;
    float keep=1.-smoothstep(.42,1.65,fwidth(q.y));
    q.x+=hash(vec2(floor(q.y),3.2));
    vec2 tile=floor(q), xy=fract(q)*2.-1.;
    float load=hash(tile);
    float y=xy.y+.16*xy.x*(load-.5);
    float dist=abs(y)+.65*pow(abs(xy.x),3.);
    float shape=1.-smoothstep(.52,.96,dist);
    float edge=1.-smoothstep(.04,.22,abs(y+.49-.24*xy.x*xy.x));
    return keep*shape*((load-.5)*1.65+.23*edge-.12*y);
}
vec3 paintSurface(vec3 rgb, vec2 uv,float kind){
    bool cloth=kind<3.5;
    float bend=cloth?.024:.009;
    uv.y+=bend*(sin(6.*uv.x+3.*uv.y)+.28*sin(18.*uv.x+7.*uv.y));
    if(cloth){
        uv.y+=.08*uv.x;
        vec2 bias=mat2(.86,.50,-.50,.86)*uv;
        float scumble=dab(bias,vec2(.19,.061));
        float broad=dab(uv,vec2(.31,.16));
        float glaze=dab(uv+vec2(.3,.14),vec2(.135,.055));
        float bristle=dab(bias.yx,vec2(.064,.012));
        float value=.135*broad+.16*scumble+.095*glaze+.06*bristle;
        return rgb*(1.+value)+vec3(.045,.011,.025)*(1.-broad)*length(rgb);
    }
    float broad=dab(uv,vec2(.46,.105));
    float body=dab(uv+vec2(.23,.1),vec2(.24,.042));
    float dry=dab(uv,vec2(.135,.012));
    float pigment=.23*broad+.18*body+.1*dry;
    vec3 hue=mix(vec3(.21,.11,.35),vec3(1.,.49,.19),smoothstep(-.18,.18,pigment));
    return rgb*(1.+pigment)+hue*abs(pigment)*min(.45,length(rgb));
}
void main(){
    if(words){color=vec4(base,1);return;}
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    vec3 lamp=vec3(0,.81,0);
    vec3 l=lamp-p;
    float d=length(l);
    float flicker=1.+.027*sin(clock*3.)+.023*cos(clock*6.3);
    float grain=hash(floor(gl_FragCoord.xy))-.5;
    vec3 c;
    if(base.r < -3.5){
        c=vec3(1.,.72,.37)*(.45+.3*cos(31.*p.x+clock)+.25*sin(p.y*19.));
    }else if(mesh){
        vec3 view=normalize(eye-p);
        float facing=dot(n,l/d);
        float rim=pow(1.-abs(dot(n,view)),3.);
        float light=smoothstep(-.55,.86,facing);
        vec3 tint=mix(vec3(.37,.34,.49),vec3(1.28,1.01,.78),light);
        c=base*tint*(.84+.21*max(n.y,0.));
        c+=rim*vec3(.46,.227,.079)*(.36+.48*light);
        if(stroke.z<.5) c+=vec3(.055,.026,.06)*max(n.y,0.);
        else c+=vec3(.14,.065,.026)*pow(max(0.,dot(n,normalize(view+l/d))),10.);
        if(p.z>3.) c+=vec3(.014,.052,.097)*(.6+n.y*.4);
        if(stroke.z<-.5){
            vec3 key=normalize(vec3(-.45,.86,.42));
            c+=vec3(.17,.21,.32)*(rim*.62+.24*pow(max(0.,dot(n,normalize(view+key))),18.));
        }
        if(stroke.z< -1.5 || (stroke.z>=0. && base.b>.72 && base.g>.55)) c=vec3(.03,.68,1.)*(.53+.63*max(0.,dot(n,normalize(vec3(.7,1.,.2)))));
        if(stroke.z>.5 && stroke.z<3.5){
            vec2 delta=p.xz-vec2(-2.,-1.32);
            vec2 sofa=mat2(.921,.389,-.389,.921)*delta;
            float ao=oval(sofa-vec2(-.48,.13),vec2(.79,.35));
            ao+=oval(p.xz-vec2(1.55,-1.75),vec2(.48,.48));
            c*=1.-.83*ao*(1.-smoothstep(.62,.80,p.y));
            float shadow=oval(vec2(sofa.x+.93,p.y-.99),vec2(.44,.34));
            shadow+=oval(vec2(p.x-1.73,p.y-1.08),vec2(.36,.37));
            c*=1.-.54*shadow*smoothstep(.65,1.,p.y);
            c*=.73+.21*smoothstep(.4,.86,p.y);
            // Tuft indentations around the brass studs.
            if(stroke.z<1.5){
                float x=stroke.x;
                vec2 offset=vec2(x-.3*round(x/.3),p.y-1.11);
                c*=1.-.52*oval(offset,vec2(.099,.071))+.21*oval(offset-vec2(.0,.064),vec2(.089,.038));
            }
        }
        if(p.y<.66) c*=.64+.36*smoothstep(.0,.66,p.y);
    }else{
        
        float warm=(.20+max(0.,dot(n,l/d)))*2.6/(1.24+d*d*.51)*flicker;
        float cool=smoothstep(2.6,5.3,p.z);
        vec3 light=vec3(.22,.18,.25)+vec3(1.,.70,.43)*warm+vec3(.08,.26,.49)*cool;
        if(p.z>3.65)
            light+=vec3(1.6,.72,.24)*doorOpen*exp(3.65-p.z)*oval(vec2(p.x+.4,max(0.,p.y-.15)),vec2(.74,1.));
        float shadow=1.;
        if(p.y<.04){
            shadow-=.82*oval(p.xz-vec2(-.93,4.17-powderShift),vec2(.28,.42));
            shadow-=.83*oval(p.xz,vec2(1.19,.64));
            shadow-=.77*oval(p.xz+vec2(2.,1.32),vec2(1.8,.8));
            shadow-=.77*oval(p.xz-vec2(1.68,-1.85),vec2(1.,.8));
        }
        c=base*light*max(.14,shadow);
        if(base.r>.96) c=vec3(1.4,1.17,.83);
    }
    vec3 ray=normalize(p-eye);
    float t=clamp(dot(lamp-eye,ray),0.,distance(p,eye));
    float r=distance(eye+t*ray,lamp);
    c+=vec3(1.,.48,.145)*.075/(.069+6.*r*r)*flicker;
    vec3 gem=vec3(-.783,1.073,3.85-powderShift);
    float g=length(eye+ray*clamp(dot(gem-eye,ray),0.,distance(eye,p))-gem);
    c+=vec3(.02,.42,1.)*.005*smoothstep(.78,.965,doorOpen)/(.018+g*g);
    if(stroke.z>.5 && base.r>0.) c=paintSurface(c,stroke.xy,stroke.z);
    c=mix(c,vec3(.14,.073,.094),smoothstep(3.,11.,distance(eye,p))*.32);
    float vignette=1.-smoothstep(.15,1.4,length((gl_FragCoord.xy/resolution-.5)*1.9))*.63;
    color=vec4(c*vignette+grain*.006,1.);
}


