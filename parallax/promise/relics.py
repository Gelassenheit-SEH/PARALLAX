"""The flare fragments into 80 patches, each rebuilding one crystal facet."""
import ctypes
from math import sin,cos,pi
from itertools import combinations
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram,compileShader
from .encounter import ease



def geometry():
    rows=[]
    def tri(a,b,c,m):
        for p in (a,b,c):rows.append((*p,m))
    def quad(a,b,c,d,m):
        tri(a,b,c,m)
        tri(a,c,d,m)
    def point(x,y,z):
        return (.819*x-.574*y,.574*x+.819*y,1.55+z)
    def lathe(profile,n=8):
        for (y,r,_),(v,s,m) in zip(profile,profile[1:]):
            for i in range(n):
                a,b=[(i+j+.5)*2*pi/n+.16 for j in (0,1)]
                quad(point(r*sin(a),y,r*cos(a)),point(r*sin(b),y,r*cos(b)),
                     point(s*sin(b),v,s*cos(b)),point(s*sin(a),v,s*cos(a)),m)
    lathe([(-.62,0,0),(-.62,.197,2),(-.59,.241,1),(-.53,.241,0),
           (-.51,.228,1),(-.49,.217,2),(-.47,.222,1),(-.16,.191,0),
           (.16,.191,0),(.47,.222,0),(.49,.218,1),(.51,.23,2),
           (.53,.246,1),(.61,.246,0),(.64,.208,1),(.64,0,2)])
    lathe([(.64,.148,0),(.68,.133,1),(.69,.113,2),(.69,0,0)],16)
    for k in range(8):
        a=k*pi/4+.16
        for y in (-.26,.13):
            def inset(x,h,offset):
                r=.178+max(0,abs(y+h)-.16)*.093+offset
                return point(r*sin(a)+x*cos(a),y+h,r*cos(a)-x*sin(a))
            for scale,m,d in [(1,1,0),(.82,2,.002)]:
                pts=[inset(x*scale,h*scale,d) for x,h in
                     [(0,.135),(.034,.047),(.029,-.036),(0,-.105),(-.029,-.036),(-.034,.047)]]
                for i in range(6):tri(inset(0,0,d),pts[i-1],pts[i],m)
    def ring(a,b):
        return point((.105+.014*cos(b))*cos(a),.79+(.105+.014*cos(b))*sin(a),.014*sin(b))
    for a in np.arange(24)*pi/12:
        for b in np.arange(6)*pi/3:
            quad(ring(a,b),ring(a+pi/12,b),ring(a+pi/12,b+pi/3),ring(a,b+pi/3),1)
    shell=np.asarray(rows).reshape(-1,3,4)
    rows=[]
    # Subdivide an icosahedron once. Perturb shared vertices only.
    phi=(1+5**.5)/2
    points=[np.roll([0,i,j*phi],k) for k in range(3) for i in (-1,1) for j in (-1,1)]
    rng=np.random.default_rng(57)
    cache={}
    def cut(p):
        key=tuple(p)
        if key not in cache:
            v=p/np.linalg.norm(p)+rng.normal(0,.034,3)
            cache[key]=.267*v/np.linalg.norm(v)
        return cache[key]
    for a,b,c in combinations(points,3):
        if max(np.linalg.norm(x-y) for x,y in [(a,b),(b,c),(c,a)])>2.01:continue
        u,v,w=cut(a+b),cut(b+c),cut(c+a)
        tri(cut(a),u,w,3)
        tri(cut(b),v,u,3)
        tri(cut(c),w,v,3)
        tri(u,v,w,3)
    facets=np.asarray(rows).reshape(-1,3,4)[:,:,:3]
    # Rotate to the impact orientation, relative to the barrel centre.
    shell[:,:,2]-=1.55
    shell[:,:,:2]=shell[:,:,:2]@np.array([[.574,.819],[-.819,.574]])
    shell[:,:,1]+=-.83-shell[:,:,1].min()
    centroids=shell[:,:,:3].mean(1)
    nearest=np.full(len(shell),np.inf)
    labels=np.zeros(len(shell),int)
    for i in range(len(facets)):
        seed=centroids[nearest.argmax()]
        d=np.linalg.norm(centroids-seed,axis=1)
        labels[d<nearest]=i
        nearest=np.minimum(d,nearest)
    packed=[]
    for i,face in enumerate(facets):
        patch=shell[labels==i].reshape(-1,4)
        pivot=patch[:,:3].mean(0)
        # Bisect the longest edge until source and target triangle counts agree.
        tiles=[face]
        while len(tiles)<len(patch)//3:
            f=tiles.pop(0)
            a,b,c=np.roll(f,-np.linalg.norm(f-np.roll(f,-1,axis=0),axis=1).argmax(),axis=0)
            mid=(a+b)*.5
            tiles.extend((np.array([a,mid,c]),np.array([mid,b,c])))
        landing=[pivot[0]*1.36+rng.uniform(-.58,.58),-.83+pivot[1]-patch[:,1].min(),rng.uniform(-.74,.74)]
        info=[*pivot,*landing,rng.uniform(.15,.68),rng.uniform(-6,6),rng.uniform(0,.48)]
        packed.extend([*v,*q,*info] for v,q in zip(patch,np.vstack(tiles)))
    for mat in (4,5):
        for x,y in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
            packed.append([x,y,0,mat]+[0]*12)
    return np.array(packed,'f4')

VERT="""#version 330
layout(location=0) in vec3 p;
layout(location=1) in float material;
layout(location=2) in vec3 goal;
layout(location=3) in vec3 pivot;
layout(location=4) in vec3 landing;
layout(location=5) in vec3 motion;
uniform vec4 camera;
uniform float time;
uniform bool shadow;
out vec3 pos,world;
flat out int m;
flat out float crystal;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
    m=int(material);
    float a=camera.x;
    float dt=time-2.25;
    crystal=smoothstep(.38+motion.z,2.04+motion.z,dt);
    world=p;
    if(m==5)world=vec3(6.*p.x,-.831,4.*p.y);
    else if(m<4){
        if(dt<0.){
            float u=clamp(1.+dt/1.96,0.,1.);
            world.xy=rot(8.9*(1.-smoothstep(.16,.916,u)))*(p.xy-vec2(0.,camera.w));
            world.y+=camera.w+2.28*(1.-u)*(.31*u+1.);
        }else{
            float f=clamp(dt/(.63+.37*motion.x),0.,1.);
            float slide=1.-(1.-f)*(1.-f);
            vec3 q=p-pivot;
            q.xz=rot(motion.y*slide)*q.xz;
            q.xy=rot(1.6*motion.x*sin(3.14159265*f))*q.xy;
            world=mix(pivot,landing,slide)+q;
            world.y+=4.*motion.x*f*(1.-f);
            world=mix(world,goal,crystal);
            world.y+=.52*crystal*(1.-crystal);
        }
    }
    if(shadow)world.y=-.829;
    pos=mat3(cos(a),0,sin(a),0,1,0,-sin(a),0,cos(a))*world;
    float tilt=.34*smoothstep(2.25,3.47,time)*(1.-smoothstep(3.61,4.92,time));
    pos.yz=rot(tilt)*pos.yz;
    if(m==4)pos=p;
    float z=camera.y-pos.z;
    gl_Position=vec4(2.84*pos.xy/vec2(camera.z,1),z-.08,z);
}
"""
FRAG="""#version 330
in vec3 pos,world;
flat in float crystal;
flat in int m;
uniform vec4 camera;
uniform float time,through;
uniform sampler2D deck;
uniform int mask;
uniform bool shadow;
uniform sampler2D scene;
uniform vec2 focus;
out vec4 color;
void main(){
    if(mask==1){color=vec4(float(m<4 && crystal>.999),0,0,1);return;}
    if(shadow){color=vec4(.019,.024,.049,smoothstep(1.42,2.25,time)*(1.-smoothstep(3.30,4.85,time)));return;}
    if(m==5){
        float r=length(world.xz);
        float dt=max(0.,time-2.25);
        float ring=step(2.25,time)*exp(-32.*abs(r-3.1*dt))*exp(-3.2*dt);
        vec2 grid=abs(fract(world.xz*vec2(.64,2.3))-.5);
        float seam=smoothstep(.485,.5,max(grid.x,grid.y));
        vec3 floorColor=vec3(.085,.127,.195)*(.91-.3*seam);
        floorColor+=vec3(.96,.57,.16)*(ring+.32*exp(-r*r*2.-dt*3.)*step(2.25,time));
        floorColor+=vec3(.02,.17,.47)*smoothstep(2.83,4.4,time)*exp(-1.6*r*r);
        float opacity=exp(-.27*r*r)*smoothstep(.24,1.21,time);
        color=vec4(mix(vec3(.018,.027,.078),floorColor,opacity),1.);
        return;
    }
    if(m==4){
        float r=length(pos.xy);
        color=vec4(vec3(.06,.25,.84)*exp(-8.*max(0.,r-.24))*smoothstep(3.85,4.98,time),1);
        return;
    }
    vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
    vec3 v=normalize(vec3(0,0,camera.y)-pos);
    vec3 R=reflect(-v,n);
    float rim=pow(1.-clamp(dot(n,v),0.,1.),2.);
    float strip=pow(max(0.,1.-abs(R.x+.55)),12.);
    vec3 c;
    {
        vec2 uv=pos.xy/.267;
        vec2 q=uv+.32*n.xy;
        vec3 echo=texture(scene,focus+vec2(.09,.135)*(q-vec2(0,.35))).rgb;
        float core=exp(-3.7*dot(q,q));
        float glint=pow(max(0.,dot(R,normalize(vec3(-.52,.65,.6)))),9.);
        c=mix(vec3(.045,.028,.29),vec3(.035,.26,.61),n.y*.5+.45);
        c+=echo*vec3(.33,.52,.74)+vec3(.02,.40,.75)*core*(.9+.1*sin(time*4.));
        c+=rim*vec3(.31,.23,.79)+strip*vec3(.04,.47,.62)+glint;
        c+=vec3(.44,.03,.54)*max(0.,-n.y)*(.5+.5*sin(8.*n.x));
        vec2 st=gl_FragCoord.xy/vec2(textureSize(deck,0));
        vec2 warped=st+(.11*n.xy+.045*uv)*(1.-through);
        vec3 platform=texture(deck,clamp(warped,0.,1.)).rgb;
        float gate=smoothstep(.17,.92,through+.18*n.z*(1.-through));
        c=mix(c,platform,gate);
    }
    vec3 gem=c;
    {
        vec3 metal=m==0?vec3(.69,.43,.15):m==1?vec3(.98,.73,.36):vec3(.115,.068,.07);
        float key=dot(n,normalize(vec3(-.6,.8,.38)));
        c=metal*(.42+.54*key+.33*abs(R.y)+.7*strip);
        c+=vec3(.34,.55,.86)*(rim+.32*max(0.,R.x));
        c+=vec3(1.,.84,.5)*pow(max(0.,dot(R,normalize(vec3(.45,.6,.7)))),18.);
    }
    color=vec4(mix(c,gem,smoothstep(.0,.86,crystal)),1);
}
"""

class Relics:
    def __init__(self):
        self.program=compileProgram(compileShader(VERT,GL_VERTEX_SHADER),compileShader(FRAG,GL_FRAGMENT_SHADER))
        self.vao=glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER,glGenBuffers(1))
        data=geometry()
        self.count=len(data)-12
        self.impact=.5*(data[:self.count,1].min()+data[:self.count,1].max())
        glBufferData(GL_ARRAY_BUFFER,data.nbytes,data,GL_STATIC_DRAW)
        for i,(n,offset) in enumerate(((3,0),(1,3),(3,4),(3,7),(3,10),(3,13))):
            glEnableVertexAttribArray(i)
            glVertexAttribPointer(i,n,GL_FLOAT,False,64,ctypes.c_void_p(4*offset))

    def render(self,t,glass,mask=False,through=0.,turn=0.):
        if t<0:return
        w,h=glass.size
        a=1.32*ease((t-2.36)/2.73)+turn*(1.-through)
        distance=3.64-2.16*ease((t-3.37)/2.26)
        distance-=1.145*through
        glBindVertexArray(self.vao)
        glUseProgram(self.program)
        def loc(name):return glGetUniformLocation(self.program,name)
        glUniform4f(loc('camera'),a,distance,w/h,self.impact)
        glUniform1f(loc('time'),t)
        glUniform1f(loc('through'),through)
        glUniform1i(loc('deck'),2)
        glUniform1i(loc('mask'),mask)
        glUniform2f(loc('focus'),glass.origin[0]/(w/h),glass.origin[1])
        glBindTexture(GL_TEXTURE_2D,glass.tex)
        glClear(GL_DEPTH_BUFFER_BIT)
        glDrawArrays(GL_TRIANGLES,self.count+6,6)
        if not mask and 1.42<t<4.85:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
            glUniform1i(loc('shadow'),1)
            glDrawArrays(GL_TRIANGLES,0,self.count)
            glUniform1i(loc('shadow'),0)
            glDisable(GL_BLEND)
        glDrawArrays(GL_TRIANGLES,0,self.count)
        if not mask:
            glEnable(GL_BLEND)
            glBlendFunc(GL_ONE,GL_ONE)
            glDrawArrays(GL_TRIANGLES,self.count,6)
            glDisable(GL_BLEND)
