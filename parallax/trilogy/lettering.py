"""Folded glass lettering in an orthographic, tilted-axis orbit."""
from pathlib import Path
from math import sin,cos,pi
import ctypes,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader,compileProgram

def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)

def orbit(t,outro):
    if outro:
        return .57-.55*smooth((t-6)/3.7)+.048*smooth((t-9.7)/1.75)
    return -.87+.87*smooth((t-.36)/3.34)+.69*smooth((t-5.7)/2.68)

def glass():
    """One independently suspended triangular prism per crease in the lettering."""
    rng=random.Random(59)
    verts=[]
    pink=(1.,.085,.345)
    blue=(.035,.68,1.)
    def fold(a,b,c,light,accent=False):
        sign=-side if accent else side
        z=sign*rng.uniform(.44,3.65)
        tint=np.array(pink if sign>0 else blue)*light
        seed=rng.random()
        face=np.array([((x*.934+left-276)/66,(y*height+rise-59)/66,z) for x,y in (a,b,c)])
        back=face-[0.,0.,.045]
        def tri(points,value):
            for pt in points:
                verts.append([*pt,*(tint*value),seed])
        tri(face,1.)
        tri(back,.54)
        for i in range(3):
            tri([face[i-1],face[i],back[i]],.38)
            tri([face[i-1],back[i],back[i-1]],.38)

    # Widths and cap heights deliberately vary, like folded paper cut by hand.
    layout=[(0,1.,0),(64,.98,5),(141,.97,2),(211,1.08,-5),
            (291,1.14,0),(349,.91,7),(404,.98,3),(481,1.,0)]
    for i,(ch,(left,height,rise)) in enumerate(zip('PARALLAX',layout)):
        side=1 if i<4 else -1
        if ch in 'PR':
            apex=(7,117)
            tip=(66,113)
            joint=(56,97)
            root=(18.7,49)
            fold(apex,(0,26),(28,-5),.69)
            fold(apex,tip,joint,1.12)
            fold(apex,joint,(13,85),.56)
            fold(tip,(53,42),(42,59),.86)
            fold(tip,(42,59),joint,.99)
            fold(root,(42,59),(53,42),.58,True)
            if ch=='R':
                fold(root,(42,54),(68,-4),.93)
                fold(root,(68,-4),(50,7),.61)
        elif ch=='A':
            apex=(49,126)
            heel=(0,-3)
            fold(heel,apex,(27,37),.76)
            fold(apex,(43,78),(27,37),1.08)
            fold(apex,(67,18),(43,78),.61)
            fold((43,78),(67,18),(71,-6),.92)
            fold((43,78),(71,-6),(54,9),.86)
            fold((19,29),(52,49),(55,33),1.13,i in (3,6))
            fold((19,29),(55,33),(21,23),.61,i in (3,6))
        elif ch=='L':
            top=(6,126)
            fold(top,(0,10),(23,107),.88)
            fold(top,(23,107),(43,102),1.12)
            fold((0,10),(23,107),(11,28),.57)
            fold((0,10),(11,28),(28,15),.66)
            fold((0,10),(49,20),(57,-2),1.04,i==4)
        else:
            mid=(34,57)
            fold((0,114),(23,105),mid,1.12)
            fold((0,114),mid,(28,44),.65)
            fold(mid,(23,105),(75,-5),.87)
            fold(mid,(75,-5),(49,8),.56)
            fold((75,124),(45,102),mid,.72)
            fold((75,124),mid,(46,57),1.11)
            fold((46,57),(0,-3),mid,.84)
            fold((0,-3),(18,39),mid,1.08)
    return np.array(verts,'f4')

VERT="""#version 330
layout(location=0) in vec3 point;
layout(location=1) in vec3 tint;
layout(location=2) in float seed;
layout(location=3) in vec2 rib;
uniform float angle,aspect,clock;
uniform int fromWings;
uniform int layer;
out vec3 col;

out vec2 uv;
void main(){
    uv=vec2(gl_VertexID%2,gl_VertexID/2);
    col=tint;
    if(layer!=1){gl_Position=vec4(2.*uv-1.,0.,1.);return;}
    vec3 axis=normalize(vec3(.42,1.,0.));
    vec3 q=point*cos(angle)+cross(axis,point)*sin(angle)+axis*dot(axis,point)*(1.-cos(angle));
    q.y+=.077*sin(angle)*sin(clock*1.25+seed*55.);
    float scale=min(.249,aspect*.201);
    gl_Position=vec4(q.x*scale/aspect,q.y*scale+.043,-q.z*.12,1.);
    if(fromWings!=0){
        float f=smoothstep(2.65+.65*seed,7.5+.58*seed,clock);
        vec2 drift=vec2(sin(seed*127.),cos(seed*71.))*vec2(.52/aspect,.49);
        gl_Position.xy=mix(rib,gl_Position.xy,f)+sin(3.14159*f)*drift;
    }
    col*=.92+.12*sin(seed*68.+angle*8.+clock);
}"""
FRAG="""#version 330
uniform int layer;
uniform float aspect,clock,opacity,alignLight;
uniform vec2 gem;
uniform sampler2D note;
in vec3 col;

in vec2 uv;
out vec4 pixel;
float hash(vec2 p){return fract(sin(dot(p,vec2(14.31,63.78)))*14373.7);}
void main(){
    if(layer==1){

        vec3 c=col+.026*alignLight;
        pixel=vec4(c,opacity);return;
    }
    vec2 p=(uv-.5)*vec2(aspect,1.);
    if(layer==0){
        vec3 sky=vec3(.009,.018,.049)+vec3(.023,.052,.09)*exp(-4.*length(p));
        sky+=vec3(.062,.008,.028)*exp(-6.*length(p+vec2(.43,.02)));
        for(int i=0;i<3;i++){
            vec2 q=p*(16.+float(i)*11.)+clock*vec2(.065,-.084);
            vec2 id=floor(q);
            float r=hash(id);
            sky+=vec3(.48,.68,1.)*step(.83,r)*exp(-2400.*dot(fract(q)-r,fract(q)-r))*(.5+.4*sin(r*91.+clock));
        }
        sky+=vec3(.062,.12,.155)*alignLight*exp(-abs(p.y-.022)*12.-2.*abs(p.x));
        pixel=vec4(sky,opacity);return;
    }
    if(layer==2){
        vec2 q=(uv-gem)*vec2(aspect,1.);
        vec2 a=mat2(cos(clock),sin(clock),-sin(clock),cos(clock))*q;
        float d=abs(a.x)+abs(a.y)*.75;
        vec3 c=a.x>0.?vec3(.23,.84,1.):vec3(.08,.39,.95);
        if(a.y>0.)c+=.2;
        pixel=vec4(c,opacity*max(1.-smoothstep(.022,.024,d),.77*exp(-length(q)*18.)));return;
    }
    vec2 st=(p+vec2(0.,.168))/vec2(.44,.11)+.5;
    pixel=vec4(.55,.87,1.,opacity*texture(note,clamp(st,.001,.999)).r);
}"""

class Letters:
    def __init__(self):
        self.program=compileProgram(compileShader(VERT,GL_VERTEX_SHADER),compileShader(FRAG,GL_FRAGMENT_SHADER))
        self.vao=glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        buf=glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER,buf)
        data=glass()
        self.count=len(data)
        glBufferData(GL_ARRAY_BUFFER,data.nbytes,data,GL_STATIC_DRAW)
        for i,n,off in [(0,3,0),(1,3,12),(2,1,24)]:
            glEnableVertexAttribArray(i)
            glVertexAttribPointer(i,n,GL_FLOAT,False,28,ctypes.c_void_p(off))
        self.side=data[::24,2]<0
        self.ribs=glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER,self.ribs)
        glBufferData(GL_ARRAY_BUFFER,self.count*8,None,GL_DYNAMIC_DRAW)
        glEnableVertexAttribArray(3)
        glVertexAttribPointer(3,2,GL_FLOAT,False,8,None)
        im=Image.new('L',(800,200))
        font=ImageFont.truetype(str(Path(__file__).resolve().parents[2]/'assets/fonts'/'ReenieBeanie.ttf'),142)
        ImageDraw.Draw(im).text((400,104),'I promise.',font=font,anchor='mm',fill=255)
        self.note=glGenTextures(1)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D,self.note)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D,0,GL_R8,800,200,0,GL_RED,GL_UNSIGNED_BYTE,im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
        self.loc={n:glGetUniformLocation(self.program,n) for n in ('layer','clock','aspect','angle','opacity','alignLight','gem','fromWings')}

    def draw(self,t,outro,angle,found,aspect,ribs=None):
        glUseProgram(self.program)
        glBindVertexArray(self.vao)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D,self.note)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_DEPTH_TEST)
        loc=self.loc
        glUniform1i(loc['fromWings'],int(outro and t<8.1))
        if ribs is not None:
            index=(np.arange(len(self.side))*17)%39+39*self.side
            order=[0,1,2,0,1,2,2,0,0,2,0,2,0,1,1,0,1,0,1,2,2,1,2,1]
            src=np.ascontiguousarray(ribs[index][:,order],dtype='f4')
            glBindBuffer(GL_ARRAY_BUFFER,self.ribs)
            glBufferSubData(GL_ARRAY_BUFFER,0,src.nbytes,src)
        glUniform1f(loc['clock'],t)
        glUniform1f(loc['aspect'],aspect)
        glUniform1f(loc['angle'],angle)
        glUniform1f(loc['alignLight'],smooth(1-abs(angle)/.052))
        def draw(layer,alpha):
            if alpha<=0:return
            glUniform1i(loc['layer'],layer)
            glUniform1f(loc['opacity'],alpha)
            glDrawArrays(GL_TRIANGLES if layer==1 else GL_TRIANGLE_STRIP,0,self.count if layer==1 else 4)
        draw(0,smooth((t-2.65)/1.5) if outro else 1-smooth((t-7.45)/1.55))
        glClear(GL_DEPTH_BUFFER_BIT)
        glEnable(GL_DEPTH_TEST)
        if outro:
            light=1.-.35*smooth((t-10.8)/1.2)*(1.-smooth(1.-abs(angle)/.068))
            draw(1,light*smooth((t-2.58)/.66))
        else:
            draw(1,smooth(t/.85)*(1-smooth((t-6.35)/1.25)))
        glDisable(GL_DEPTH_TEST)
        if not outro:
            u=smooth((t-6.6)/1.82)
            glUniform2f(loc['gem'],.5-.438*u/aspect,.52-.257*u)
            draw(2,smooth((t-6.4)/.72)*(1-smooth((t-7.52)/.90)))
        else:draw(3,found)
        glDisable(GL_BLEND)
