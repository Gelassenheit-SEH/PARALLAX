"""A fractured image plane. Coordinates are measured in viewport heights."""
import ctypes
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram,compileShader

DURATION=9.85

def mesh(origin,aspect):
    rng=np.random.default_rng(144)
    n=19
    angles=(np.arange(n)+rng.uniform(-.31,.31,n))*2*np.pi/n
    rings=[np.tile(origin,(n,1))]
    radii=[.038,.095,.19,.34,.54,.82,1.2,1.75,2.6]
    while radii[-1]<1.35*np.hypot(max(origin[0],aspect-origin[0]),1):
        radii.append(radii[-1]*1.5)
    for radius in radii:
        a=angles+rng.uniform(-.066,.066,n)
        rings.append(origin+np.stack([np.cos(a),np.sin(a)],1)*rng.uniform(.84,1.16,(n,1))*radius)
    split=np.random.default_rng(53)
    rows=[]
    def add_piece(poly,rays):
        center=np.mean(poly,0)
        if np.any(np.min(poly,0)>[aspect,1]) or np.any(np.max(poly,0)<0):return
        axis=rng.normal(size=3)
        axis/=np.linalg.norm(axis)
        speed=rng.uniform(.45,2.1)
        dz=rng.uniform(-.86,.78)
        drift=(center-origin)*rng.uniform(.38,1.34)+rng.uniform(-.18,.18,2)
        tint=rng.choice([[.14,.67,1],[.33,.29,.92],[.87,.21,.53],[.06,.86,.9],[.8,.56,.32]],p=[.34,.24,.18,.18,.06])
        # Only the outside edge of each fan triangle is a real fracture.
        for i,b in enumerate(poly):
            a=poly[i-1]
            for p,h in [(center,1),(a,0),(b,0)]:
                rows.append([*p,*center,*axis,speed,*drift,dz,*tint,h,float(i in rays)])
    for j,(inner,outer) in enumerate(zip(rings,rings[1:])):
        for k in range(n):
            poly=[inner[k-1],outer[k-1],outer[k]]
            if j:poly.append(inner[k])
            # A few diagonal fractures interrupt the concentric seams.
            pieces=[(poly,(1,3) if j else (0,1))]
            if j and split.random()<.36:
                pieces=[(poly[:3],(0,1)),([poly[0],poly[2],poly[3]],(0,1))]
            for points,rays in pieces:
                add_piece(points,rays)
    return np.array(rows,'f4')


VERT="""#version 330
layout(location=0) in vec2 p;
layout(location=1) in vec2 center;
layout(location=2) in vec4 spin;
layout(location=3) in vec3 velocity;
layout(location=4) in vec3 color;
layout(location=5) in vec2 edge;
uniform float aspect,time,orbit;
uniform vec2 origin;
out vec2 uv;
out float height;
flat out vec3 tint,normal;
flat out float travel,ray;
vec3 rotate(vec3 p,float a){
    vec3 n=spin.xyz;
    return p*cos(a)+cross(n,p)*sin(a)+n*dot(n,p)*(1.-cos(a));
}
void main(){
    vec2 size=vec2(aspect,1.);
    uv=p/size;
    height=edge.x;
    ray=edge.y;
    float t=max(0.,time-.78-.32*length(center-origin));
    if(t>1.15)t=1.15+.93*(1.-exp(-(t-1.15)))+.036*(t-1.15);
    t+=smoothstep(.08,.47,velocity.z)*max(0.,time-2.)*.6;
    travel=t*(1.-exp(-4.*t));
    float a=spin.w*travel;
    vec3 q=rotate(vec3(p-center,0),a)+vec3(center-size*.5,0)+velocity*travel;
    q.y-=.24*t*t+.72*pow(max(0.,time-2.1),2.);
    q.xz=mat2(cos(orbit),sin(orbit),-sin(orbit),cos(orbit))*q.xz;
    float z=1.-q.z;
    gl_Position=vec4(2.*q.xy/size,z-.08,z);
    if(t==0. && orbit==0.)gl_Position.xy=uv*2.-1.;
    normal=rotate(vec3(0,0,1),a);
    tint=color;
}
"""
FRAG="""#version 330
uniform sampler2D frame;
uniform float aspect,time;
uniform vec2 origin;
in vec2 uv;
in float height;
flat in vec3 tint,normal;
flat in float travel,ray;
out vec4 frag;
void main(){
    vec2 delta=(uv*vec2(aspect,1.)-origin);
    float d=length(delta);
    float age=time-.49*pow(d,.71)-.078*(1.-ray);
    float px=height/max(length(vec2(dFdx(height),dFdy(height))),.000001);
    if(any(lessThan(uv,vec2(0)))||any(greaterThan(uv,vec2(1))))discard;
    vec3 base=texture(frame,uv).rgb;
    float f=smoothstep(0.,.68,travel);
    float rim=pow(1.-abs(normal.z),2.);
    float light=pow(abs(dot(normal,normalize(vec3(-.4,.69,.65)))),14.);
    vec3 glass=base*(.71+.39*tint)+tint*(.18+.54*rim)+light*vec3(.48,.64,.83);
    vec3 col=mix(base,glass,f);
    float pulse=exp(-max(0.,age)*6.);
    float crack=smoothstep(0.,.046,age);
    float line=1.-smoothstep(.08,.72+.38*ray+.65*f,px);
    vec3 ice=mix(vec3(.44,.84,1.),tint,.55*f);
    col+=crack*ice*(line*(.4+.68*pulse+.4*f)+exp(-px*.38)*(.26*pulse+.12*f));
    col+=vec3(.45,.87,1.)*exp(-32.*d)*smoothstep(0.,.052,time)*exp(-5.*time);
    frag=vec4(col,1.);
}
"""

class Glass:
    def __init__(self):
        self.program=compileProgram(compileShader(VERT,GL_VERTEX_SHADER),compileShader(FRAG,GL_FRAGMENT_SHADER))
        self.tex=glGenTextures(1)
        self.fbo=glGenFramebuffers(1)
        self.vao=glGenVertexArrays(1)
        self.buffer=glGenBuffers(1)
        self.size=None

    def capture(self,w,h,mask):
        y,x=np.nonzero(mask>127)
        if len(y):
            head=y>=np.percentile(y,86)
            self.origin=np.array([x[head].mean(),y[head].mean()])/h
        else:
            self.origin=np.array([.56*w/h,.58])
        vertices=mesh(self.origin,w/h)
        self.count=len(vertices)
        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER,self.buffer)
        glBufferData(GL_ARRAY_BUFFER,vertices.nbytes,vertices,GL_STATIC_DRAW)
        offset=0
        for i,n in enumerate((2,2,4,3,3,2)):
            glEnableVertexAttribArray(i)
            glVertexAttribPointer(i,n,GL_FLOAT,False,64,ctypes.c_void_p(offset))
            offset+=4*n
        glBindTexture(GL_TEXTURE_2D,self.tex)
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,w,h,0,GL_RGBA,GL_UNSIGNED_BYTE,None)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
        for axis in (GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T):
            glTexParameteri(GL_TEXTURE_2D,axis,GL_CLAMP_TO_EDGE)
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER,self.fbo)
        glFramebufferTexture2D(GL_DRAW_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,self.tex,0)
        glBlitFramebuffer(0,0,w,h,0,0,w,h,GL_COLOR_BUFFER_BIT,GL_NEAREST)
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER,0)
        self.size=(w,h)

    def render(self,t,orbit=0.):
        w,h=self.size
        glClearColor(.018,.027,.078,1)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        glUseProgram(self.program)
        glBindVertexArray(self.vao)
        glBindTexture(GL_TEXTURE_2D,self.tex)
        glUniform1f(glGetUniformLocation(self.program,'orbit'),orbit)
        glUniform1f(glGetUniformLocation(self.program,'aspect'),w/h)
        glUniform1f(glGetUniformLocation(self.program,'time'),t)
        glUniform2f(glGetUniformLocation(self.program,'origin'),*self.origin)
        glDrawArrays(GL_TRIANGLES,0,self.count)
