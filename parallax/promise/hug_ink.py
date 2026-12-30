'Pen paths for the reunion. Coordinates in nib units, baseline at 7.'
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader,compileProgram

# Spaces lift the pen. The second stroke of each i is its dot.
GLYPHS={
 'W':'001737415770','L':'000757','F':'600007 0454','S':'602001132436572707',
 'f':'60302119 0353','v':'032753',',':'2719','g':'434323140516273645 4357492908',
 'P':'1017 0130506152432414','V':'00273760','I':'0050 3027 0757',
 'O':'30201102051627475665625130','A':'07213057 1454',
 'a':'53432314051627364543 434757','b':'1017 152443546566472716',
 'c':'534323140516274756','d':'434323140516273645 505767',
 'e':'0524534223140516274656',
 'h':'1007 062434435457','i':'1317 1011','k':'1007 531557',
 'l':'101627','m':'0307 05233437 3543647577','n':'0307 0523445557',
 'o':'331405162746554433','p':'0319 15234455462717','r':'0307 052343',
 's':'534313042546372707','t':'20263746 0353','u':'0316274653 535767',
 'w':'03172734475773','y':'0316274653 53492809',
 '?':'0210305162432535 2727','!':'2015 1717','.':'1717',"'":'2012'
}


# end position, writing time, resting position of the faded ink
LAYOUT=[
 (.792,.27,.94,.58,.155),(.184,.398,.64,.35,.20),
 (.808,.404,1.03,.645,.308),(.792,.226,1.53,.56,.125),
 (.805,.369,1.25,.52,.235),(.193,.185,1.21,.493,.208),
 (.801,.26,.72,.57,.242),(.79,.37,.94,.542,.305)]
def ease(t):
    u=max(0.,min(1.,t))
    return u*u*(3-2*u)


# Relative pen pressure for Jinx, from the first interruption to the outburst.
PRESSURE={'Who':.19,'Was':.44,'For':.72,'Stop':1.}

def plate(text,font,force):
    # Keep the font silhouette. Project each pixel onto its nearest pen segment
    # to obtain a local reveal time, including lifts, dots and crossbars.
    w=int(font.getlength(text))+56
    im=Image.new('L',(w,210))
    draw=ImageDraw.Draw(im)
    timing=np.zeros((210,w),'f4')
    elapsed=0.
    for i,ch in enumerate(text):
        if ch==' ':
            elapsed+=24
            continue
        x=round(28+font.getlength(text[:i+1])-font.getlength(ch))
        y=130+round(force*(6*np.sin(7.91*i)+3*np.sin(4.2*i)))
        mask=Image.new('L',(160,210))
        ImageDraw.Draw(mask).text((20,y),ch,font=font,anchor='ls',fill=255,stroke_width=1)
        l,u,r,b=mask.getbbox()
        left=x+l-20
        draw.bitmap((left,u),mask.crop((l,u,r,b)),fill=255)
        paths=[np.array(list(stroke),float).reshape(-1,2)
               for stroke in GLYPHS[ch.replace(chr(8217),"'")].split()]
        points=np.vstack(paths)
        lo=points.min(0)
        span=np.ptp(points,axis=0)
        yy,xx=np.mgrid[:b-u,:r-l].astype('f4')
        best=np.full(xx.shape,np.inf,'f4')
        target=timing[u:b,left:left+r-l]
        for line in paths:
            elapsed+=9
            line=((line-lo+.5)/(span+1))*[r-l,b-u]
            for a,z in zip(line,line[1:]):
                dx,dy=z-a
                length=max(2.,np.hypot(dx,dy))
                f=np.clip(((xx-a[0])*dx+(yy-a[1])*dy)/length**2,0,1)
                dist=(xx-a[0]-dx*f)**2+(yy-a[1]-dy*f)**2
                hit=dist<best
                target[hit]=elapsed+length*f[hit]
                best[hit]=dist[hit]
                elapsed+=length
    if text in ('I promise I did.','Are you real?'):
        word='real' if 'real' in text else 'promise'
        a=28+round(font.getlength(text[:text.index(word)]))
        b=a+round(font.getlength(word))
        draw.line([(a,158),(b,151),(b-58,159)],fill=255,width=4)
        timing[148:165,a-2:b+3]=elapsed+np.arange(b-a+5)*.52
        elapsed+=(b-a+5)*.52
    # Extend reveal times beyond the glyph for pressure and soft shadow.
    for _ in range(12):
        missing=timing==0
        nearby=np.maximum.reduce([np.roll(timing,n,axis) for axis in (0,1) for n in (-1,1)])
        timing[missing]=nearby[missing]
    return upload(im,timing/elapsed)

def upload(im,timing):
    # Coverage, pressure extension, pen time and the shadow underneath the ink.
    thick=im.filter(ImageFilter.MaxFilter(5))
    shadow=thick.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5))
    rgba=np.stack([np.asarray(im)/255,np.asarray(thick)/255,timing,np.asarray(shadow)/255],2)
    tex=glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D,tex)
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA16,*im.size,0,GL_RGBA,GL_UNSIGNED_SHORT,
                 np.uint16(np.clip(rgba,0,1)*65535))
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
    for axis in (GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T):
        glTexParameteri(GL_TEXTURE_2D,axis,GL_CLAMP_TO_EDGE)
    return tex,im.width,im.height

class Script:
    def __init__(self,cues,vi,jinx,fonts):
        self.program=compileProgram(compileShader('''#version 330
        uniform vec4 box;
        uniform float depth;
        out vec2 uv;
        void main(){
            uv=vec2(gl_VertexID%2,gl_VertexID/2);
            gl_Position=vec4((box.xy+(uv-.5)*box.zw)*vec2(2,-2)+vec2(-1,1),depth,1);
        }''',GL_VERTEX_SHADER),compileShader('''#version 330
        uniform sampler2D sheet;
        uniform vec4 state,ink;
        uniform float glitch;
        in vec2 uv;
        out vec4 color;
        void main(){
            float force=ink.a;
            vec2 q=uv;
            float tick=floor(state.w*14.);
            q.y+=.13*force*(uv.x-.5);
            float jitter=sin(tick*12.1+floor(uv.y*31.)*15.7);
            q.x+=force*(.0013+.014*glitch)*jitter;
            q.y+=force*(.024*sin(uv.x*25.+tick*.41)+.009*sin(uv.x*94.+tick));
            vec4 tap=texture(sheet,q);
            float v=mix(tap.r,tap.g,force);

            float grit=fract(sin(floor((gl_FragCoord.y-.28*gl_FragCoord.x)*.27)*41.32)*812.3);
            float edge=uv.x+.15*grit+.12*sin(39.*uv.y+uv.x*7.);
            float visible=smoothstep(state.z,state.z+.05,edge);
            float written=1.-smoothstep(state.x,state.x+.003,tap.b);
            float shade=tap.a*.85*step(.00001,tap.b);
            float a=v+(1.-v)*shade;
            vec3 tint=mix(vec3(.03,.045,.10),ink.rgb,v/max(.001,a));
            color=vec4(tint,a*written*visible*state.y);
        }''',GL_FRAGMENT_SHADER))
        self.loc={n:glGetUniformLocation(self.program,n) for n in ('box','state','ink','depth','glitch')}
        self.runs=[]
        for i,(start,end,x,y,color,text) in enumerate(cues):
            red=color==vi
            font=ImageFont.truetype(str(fonts/('ReenieBeanie.ttf' if red else 'NanumPenScript.ttf')),112 if red else 100)
            force=PRESSURE.get(text.split()[0].split(chr(8217))[0],0.) if color==jinx else 0.
            run=plate(text,font,force)
            if i<len(LAYOUT):
                x,y,duration,tx,ty=LAYOUT[i]
            else:
                duration=min(1.20,(end-start)*.54)
                tx,ty=x,y
            tint=tuple(int(color[j:j+2],16)/255 for j in (1,3,5))
            self.runs.append((start,end,x,y,tx,ty,duration,tint,force,run))
        im=Image.new('L',(480,180))
        ImageDraw.Draw(im).line([(9,135),(410,32),(69,135),(462,40),(183,116)],fill=255,width=5)
        self.scuff=upload(im,np.broadcast_to(np.linspace(0,1,480),(180,480)))

    def draw(self,t,w,h,radius,gain):
        glUseProgram(self.program)
        glUniform1f(self.loc['glitch'],gain)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_DEPTH_TEST)
        glDepthMask(GL_FALSE)
        def write(run,x,y,width,tint,force,progress,opacity,behind,erase):
            tex,tw,th=run
            glBindTexture(GL_TEXTURE_2D,tex)
            glUniform4f(self.loc['box'],x,y,width,width*w/h*th/tw)
            glUniform1f(self.loc['depth'],1.002-.08/(radius+.62) if behind else -.5)
            glUniform4f(self.loc['ink'],*tint,force)
            glUniform4f(self.loc['state'],progress,opacity,erase,t)
            glDrawArrays(GL_TRIANGLE_STRIP,0,4)
        erase=-.24+1.62*ease((t-18.75)/1.48)
        for i,(start,end,x,y,tx,ty,duration,tint,force,run) in enumerate(self.runs):
            hug=i<len(LAYOUT)
            if not start<t<(20.31 if hug else end):continue
            age=t-end
            drift=ease((age+.09)/2.5) if hug else 0.
            fade=ease((age+.23)/.49) if hug else ease((age+.24)/.24)
            ghost=(.155 if i>=4 else .068)*(1.-ease((age-5.)/5.)) if hug else 0.
            opacity=1.-fade*(1.-ghost)
            if opacity<.005:continue
            width=min(.383,2*min(x,1-x)-.024,run[1]*.00051)
            x+=(tx-x)*drift
            y+=(ty-y)*drift
            progress=min(1.,(t-start)/duration)
            # Add a brief double impression as the nib catches the paper.
            if force and gain>.08:
                write(run,x+.018*gain,y-.007,width,(1.,.18,.48),force,progress,
                      opacity*gain*.74,False,-1.)
            write(run,x,y,width*(1.-.1*drift),tint,force,progress,opacity,
                  hug and fade>.73,erase if hug else -1.)
        for i in range(6):
            u=(t-19.05-.122*i)/.42
            if 0<u<1:
                write(self.scuff,.3+.093*i,.267+.052*np.sin(i*4),.21,
                      self.runs[i%2][7],0.,min(1.,3*u),.69*(1.-ease(u)),True,-1.)
        glDepthMask(GL_TRUE)
        glDisable(GL_DEPTH_TEST)
