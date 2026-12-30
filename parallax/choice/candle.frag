#version 120
uniform int part;
uniform sampler2D tableMap;
uniform vec2 feet;
uniform vec3 eyePos;
uniform vec4 levels;
uniform float clock,outro;
varying vec3 p,base;
varying vec2 uv;
float hash(vec2 v){
    vec3 q=fract(v.xyx*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float mottling(vec2 v){
    vec2 i=floor(v),a=fract(v);
    a=a*a*(3.-2.*a);
    return mix(mix(hash(i),hash(i+vec2(1,0)),a.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),a.x),a.y);
}
vec3 linen(vec2 v){
    float dust=mottling(v*94.);
    float fleck=mottling(v*31.);
    vec2 q=v+.087*vec2(mottling(v*7.),mottling(v*9.+4.))+.023*fleck;
    vec3 dye=vec3(mottling(q*3.),mottling(q*3.7+7.),mottling(q*2.6+19.));
    dye=smoothstep(vec3(.46),vec3(.86),dye+.08*(dust-.5));
    vec3 cloth=base-dye.x*vec3(.08,.33,.25)-dye.y*vec3(.34,.13,.08)-dye.z*vec3(.05,.14,.31);
    float ring=abs(length(q-vec2(-.18,3.65))-.118);
    float grime=.75+.17*fleck+.11*dust-.11*smoothstep(.78,.97,dust);
    return mix(cloth,base,.17)*grime*(1.-.32*(1.-smoothstep(.003,.014,ring)));
}
void main(){
    vec3 night=vec3(.033,.024,.028);
    vec3 gold=vec3(1.,.54,.19), ice=vec3(.49,.34,.67);
    float phase=clock*4.5+p.x*2.+p.z*3.;
    float pulse=1.+.034*sin(phase)+.018*sin(phase*2.7);
    float f=p.x<0.?levels.x:levels.y;
    float hint=p.x<0.?levels.z:levels.w;
    float wick=(.65+.21*f+.14*hint)*pulse;
    vec3 c;
    if(part==4){
        float r=length(uv);
        float halo=max(0.,exp(-5.*r)-.007);
        float flame=length(vec2(uv.x*2.8+.02*sin(phase),uv.y));
        c=wick*(vec3(1.,.71,.48)*halo*.39+vec3(1.,.85,.48)*exp(-15.*flame)*2.);
    }else if(abs(part)==5){
        vec3 n=normalize(cross(dFdx(p),dFdy(p)));
        vec3 v=normalize(eyePos-p);
        vec3 r=reflect(-v,n);
        float fresnel=pow(1.-abs(dot(n,v)),3.);
        float strip=abs(dot(r,normalize(vec3(.23,1.,.31))));
        vec3 sky=vec3(.57,.75,1.)*(.09+.81*exp(-50.*(strip-.44)*(strip-.44)));
        vec3 fire=vec3(1.,.56,.24)*pow(max(0.,-r.y),6.);
        c=night+base*(.31+sky+fire)+vec3(.37,.43,.52)*(fresnel+.63*exp(-730.*(strip-.44)*(strip-.44)));
    }else if(abs(part)==1){
        bool powder=part==1;
        float key=powder?levels.x:levels.y;
        float signLight=powder?levels.z:levels.w;
        vec3 tint=powder?vec3(1.04,.95,.82):vec3(.82,.83,1.01);
        float name=(1.-step(.018,base.g))*step(1.8,p.y);
        float pool=.57+.53*exp(-.74*(p.y-1.94)*(p.y-1.94));
        c=night+base*(.009+key*tint*pool*pulse);
        vec3 N=normalize(cross(dFdx(p),dFdy(p)));
        vec3 viewDir=normalize(eyePos-p);
        float side=powder?1.:-1.;
        float u=dot(p.xz,vec2(.898794,-side*.438371));
        float depth=dot(p.xz,vec2(side*.438371,.898794));
        if(powder){
            // Project grain onto the aligned plank so it reads across depth cuts.
            float k=(7.-depth)/9.75;
            vec2 board=vec2(u, p.y-1.32)/k;
            vec2 st=board;
            if(abs(N.y)>.8) st=vec2(depth,u);
            else if(board.y<.6 && abs(board.x)>.446) st=board.yx;
            st.y+=.022*mottling(st*4.)+.007*sin(10.*st.x+st.y*7.);
            float grain=mottling(st*vec2(5.,154.));
            float wear=mottling(st*vec2(8.,27.))*.55+.45*mottling(st*98.);
            float stripe=mottling(st*vec2(3.,54.));
            vec3 oak=base*(.56+.32*grain+.41*stripe+.19*wear);
            vec3 spill=normalize(vec3(.035,.55,.83));
            float green=pow(max(0.,dot(N,normalize(spill+viewDir))),4.);
            float stain=smoothstep(.32,.75,wear+.16*sin(board.x*8.+board.y*4.));
            vec3 reflected=vec3(-.214,.119,.126)*green*(.23+stain)*smoothstep(-.45,.2,board.y+.3*board.x);
            c=night+oak*.009+key*pool*pulse*(oak*tint+reflected);
        }else{
            vec2 st=vec2(u,p.y)+depth*vec2(.53,.31);
            float pits=mottling(st*86.);
            float tarnish=smoothstep(.25,.81,.63*mottling(st*9.)+.37*pits);
            if(p.y>.57){
                c=mix(c,night+base.bgr*vec3(.48,.81,.68)*key*pool,.73*tarnish);
                c*=.76+.32*pits;
            }else c*=.86+.21*pits;
        }
        if(name>.5) c=night+(base+vec3(.07,.26,.18))*signLight;
    }else if(part==0){
        vec2 q=p.xz-vec2(0.,-2.1);
        float glowA=exp(-1.08*dot(q+vec2(1.25,0.),q+vec2(1.25,0.)));
        float glowB=exp(-1.08*dot(q-vec2(1.25,0.),q-vec2(1.25,0.)));
        c=night+base*(.083+.38*smoothstep(4.85,6.6,p.y))+.16*(gold*levels.x*glowA+ice*levels.y*glowB);
        if(abs(p.y)<.02){
            float radius=length(p.xz-vec2(0.,-1.3));
            float bands=abs(fract(radius*4.)-.5);
            c+=vec3(.09,.061,.035)*(1.-smoothstep(.0,.045,bands))*smoothstep(1.7,2.3,radius);
            c+=vec3(.012,.021,.036)*pow(.5+.5*cos(4.5*p.x+1.8*p.z),6.)*smoothstep(1.,6.,abs(p.x));
            vec2 d=(p.xz-feet)*vec2(1.,1.6);
            c+=vec3(.048,.046,.058)*exp(-.52*dot(d,d));
            c*=1.-.86*exp(-13.*dot(d,d));
        }
    }else if(part==2){
        vec3 n=normalize(cross(dFdx(p),dFdy(p)));
        vec3 ray=normalize(eyePos-p);
        vec3 light=vec3(.125,.14,.18);
        float spec=0.;
        for(int i=0;i<6;i++){
            vec3 src=i==0?vec3(-.76,1.36,1.82):i==1?vec3(.82,1.28,3.12):
                     i==2?vec3(-.24,1.39,3.14):i==3?vec3(.77,1.21,1.22):
                     i==4?vec3(.14,.83,1.93):vec3(0.,2.91,2.54);
            vec3 delta=src-p;
            float atten=1./(1.+dot(delta,delta)*(i==5?1.6:6.));
            vec3 dir=normalize(delta);
            light+=vec3(.68,.563,.466)*atten*(.28+.81*abs(dot(n,dir)));
            spec+=atten*pow(abs(dot(n,normalize(dir+ray))),22.);
        }
        bool fabric=abs(p.y-.666)<.0001 && base.g>.76 && base.b>.70;
        vec3 albedo=fabric?linen(p.xz):mix(base,vec3(dot(base,vec3(.3,.55,.15))),.13);
        c=night+albedo*light*wick+spec*vec3(.45,.36,.28)*(fabric?.07:1.);
        if(p.y<.81){
            vec2 st=vec2(.5)+vec2(p.x/2.32,(2.6-p.z)/3.7);
            float blocked=0.;
            for(int i=-2;i<=2;i++) for(int j=-2;j<=2;j++){
                vec2 offset=(vec2(float(i),float(j))*.009+vec2(-.012,.009))/vec2(2.32,3.7);
                float top=2.33-2.18*texture2D(tableMap,st+offset).r;
                blocked+=smoothstep(.006,.04,top-p.y);
            }
            c*=1.-.022*blocked;
        }
        if(base.g>.769 && base.r>.86 && base.b<base.g*.85) c=vec3(1.,.91,.65)*pulse;
        if(base.r>.57 && base.g<.32 && base.b>.22)c+=vec3(.071,.024,.042);
        if(base.b>.82 && base.r<.16)c+=vec3(.05,.33,.6);
    }else{
        c=night+base*(vec3(.53,.55,.68)+levels.x*gold*.75+levels.y*ice*.56);
    }
    if(part==2 || part==3 || abs(part)==1){
        vec3 n=normalize(cross(dFdx(p),dFdy(p)));
        vec3 ray=normalize(eyePos-p);
        float rim=pow(1.-abs(dot(ray,n)),3.);
        vec3 lamp=normalize(vec3(-.6,1.,.58)+ray);
        float shine=pow(abs(dot(lamp,n)),23.);
        float light=abs(part)==1?(part==1?levels.x:levels.y):1.;
        if(part==2) light*=.56;
        if(part==1) light*=.42;
        c+=light*(rim*vec3(.06,.14,.22)+shine*vec3(.36,.27,.18));
    }
    if(part!=4){
        float haze=.065*(1.-exp(-.16*length(eyePos-p)));
        c+=haze*vec3(.55,.34,.19)*exp(-.15*dot(p.xz,p.xz));
    }
    if(outro>0.){
        float delay=clamp((p.z+2.5)*.20,0.,1.4);
        if(abs(part)==5){
            vec3 glass=mix(vec3(.98,.055,.29),vec3(.03,.63,1.),part<0?0.:1.);
            c=mix(c,glass*(.36+c.g),smoothstep(1.,2.6,outro));
            c*=1.-smoothstep(2.65,4.15,outro);
        }else c*=1.-smoothstep(delay,delay+1.36,outro);
    }
    gl_FragColor=vec4(c,1.);
}
