"""Two-sided glass memories, laid out in viewport-height units."""
from pathlib import Path
from math import sin,exp
from PIL import Image
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader,compileProgram
from .encounter import ease

VERT="""#version 330
uniform vec4 pose;
uniform vec4 shape;
uniform float aspect;
uniform vec3 tumble;
out vec2 uv;
out vec3 edges;
const vec2 hull[6]=vec2[](vec2(-.56,-.16),vec2(-.35,-.54),vec2(.37,-.43),
    vec2(.55,.21),vec2(.26,.54),vec2(-.48,.39));
void main(){
    int j=gl_VertexID/3, k=gl_VertexID%3;
    vec2 p=k==0?vec2(0):hull[(j+k-1)%6];
    uv=p+0.5;
    edges=vec3(k==0?1.:0.,uv.x-shape.z,shape.w-uv.x);
    vec2 q=p*vec2(shape.x,shape.x*.46);
    float pivot=tumble.x*shape.x;
    q.x-=pivot;
    float dz=q.y*sin(tumble.y);
    q.y*=cos(tumble.y);
    float z=pose.z+q.x*sin(pose.w)+dz*cos(pose.w)+pivot*sin(tumble.z);
    q.x=q.x*cos(pose.w)-dz*sin(pose.w)+pivot*cos(tumble.z);
    float c=cos(shape.y),s=sin(shape.y);
    q=mat2(c,s,-s,c)*q+pose.xy;
    gl_Position=vec4(2.*q/vec2(aspect,1.),z-.08,z);
}
"""
FRAG="""#version 330
in vec2 uv;
in vec3 edges;
uniform sampler2D memory,now;
uniform vec2 focus;
uniform vec4 crop;
uniform float panic,turn;
uniform int reality;
out vec4 frag;
void main(){
    vec3 dist=edges/max(fwidth(edges),vec3(.00001));
    if(min(edges.y,edges.z)<0.)discard;
    float d=min(dist.x,min(dist.y,dist.z));
    vec2 p=clamp(uv,0.,1.);
    vec3 ink;
    bool cold=reality==1 || !gl_FrontFacing;
    if(cold){
        vec2 q=focus+vec2(gl_FrontFacing?p.x-.5:.5-p.x,p.y-.72)*vec2(.31,.26);
        ink=texture(now,q).rgb*vec3(1.05,1.23,1.49);
    }else{
        vec2 q=crop.xy+p*crop.zw;
        q.y=1.-q.y;
        ink=texture(memory,q).rgb*vec3(1.56,1.47,1.42);
        ink.r=mix(ink.r,texture(memory,q+vec2(.011,0)).r*1.6,panic);
    }
    vec3 rim=cold?vec3(.24,.79,1.):vec3(1.,.55,.32);
    ink+=rim*(.61*exp(-max(d,0.)*.78)+.13*exp(-max(d,0.)*.09));
    ink+=vec3(.39,.56,.81)*pow(abs(sin(turn)),6.);
    frag=vec4(ink,1.);
}
"""

class Echoes:
    def __init__(self):
        self.shader=compileProgram(compileShader(VERT,GL_VERTEX_SHADER),compileShader(FRAG,GL_FRAGMENT_SHADER))
        self.loc={n:glGetUniformLocation(self.shader,n) for n in
                  'memory now pose shape tumble aspect focus panic turn crop reality'.split()}
        self.images={}
        for name in ('vi','powder','offer','flare','promise'):
            with Image.open(Path(__file__).resolve().parents[2]/'assets/promise/memories'/(name+'.png')) as im:
                tex=glGenTextures(1)
                self.images[name]=tex
                glBindTexture(GL_TEXTURE_2D,tex)
                glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,im.width,im.height,0,GL_RGBA,GL_UNSIGNED_BYTE,im.convert('RGBA').tobytes())
                glGenerateMipmap(GL_TEXTURE_2D)
                glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR)

    def render(self,t,glass,orbit=0.):
        if t<1.58:return
        w,h=glass.size
        aspect=w/h
        glUseProgram(self.shader)
        u=self.loc
        glUniform1f(u['aspect'],aspect)
        glUniform2f(u['focus'],glass.origin[0]/aspect,glass.origin[1])
        glUniform1i(u['now'],1)
        glActiveTexture(GL_TEXTURE1)
        glBindTexture(GL_TEXTURE_2D,glass.tex)
        glActiveTexture(GL_TEXTURE0)
        hit=sum(exp(-((t-beat)/.105)**2) for beat in (4.32,6.59,7.84,8.16))
        glUniform1f(u['panic'],hit)
        camera=.105*sin(t*1.53)+.046*hit+orbit
        # onset, departure, x, y, width, depth, roll, crop
        shots=[
          ('vi',1.58,4.27,-.255,.083,1.02,.94,.095,(.05,0,.86,1)),
          ('powder',2.02,4.63,.298,-.055,.72,.81,-.13,(.36,.04,.64,.96)),
          ('offer',3.92,6.02,-.38,-.05,.78,1.04,-.16,(.05,0,.78,1)),
          ('flare',4.25,6.26,.22,.074,.94,.87,.08,(.25,0,.75,1)),
          ('promise',5.84,7.74,0,.025,1.18,.89,.045,(.12,0,.77,1)),
          ('cait',7.11,9.80,.05,.055,.50,.69,-.2,(0,0,1,1))]
        for name,start,end,x,y,width,z,roll,crop in shots:
            if not start<t<end+.87:continue
            side=-1 if x<0 else 1
            arrive=ease((t-start)/1.02)
            fall=max(0.,t-end)
            cold=name=='cait'
            if cold:side=1
            turn=orbit+side*(3.12*(1-arrive)+.17*sin(t*1.9+z*8))
            x+=side*(1-ease((t-start)/.68))*(aspect+1.3)
            z+=.38*(1-arrive)-.035*(t-start)
            x+=camera*(1.35*z-1.4)
            y+=.026*sin(2*t+side)
            glUniform1i(u['reality'],int(cold))
            glUniform4f(u['crop'],*crop)
            glBindTexture(GL_TEXTURE_2D,self.images.get(name,glass.tex))
            split=ease((t-end+.14)/.25)
            for i,(a,b) in enumerate(((-1,.39),(.39,.63),(.63,2))):
                j=i-1
                dt=max(0.,fall-.043*(j+1))
                twist=turn+j*(.11*split+.05*hit)+dt*(j+.28)*2.4
                glUniform3f(u['tumble'],j*.29,dt*(3.6+1.5*j)*side,turn)
                glUniform1f(u['turn'],twist)
                glUniform4f(u['pose'],x+j*(.025*split+.24*dt),y-(2.75+.46*j)*dt*dt,
                            z+.38*dt+j*.023*split,twist)
                glUniform4f(u['shape'],width,roll+j*.36*dt,a,b)
                glDrawArrays(GL_TRIANGLES,0,18)
