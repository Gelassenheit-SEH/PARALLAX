"""Two views, one uninterrupted orbit. Times are seconds."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader,compileProgram
from pathlib import Path
import sys

SKETCH="--classic" not in sys.argv

# Keep the short replies on cue and compress the long silences.
REVEAL=20.70
END=REVEAL+3.74
VI='#ff859b'
JINX='#62cdff'
CAIT='#b5baff'
# onset, release, horizontal centre, baseline region, voice, text
LINES=[
 (.45,2.22,.745,.29,VI,'Powder?'),
 (4.20,5.52,.264,.38,JINX,'Vi?'),
 (5.70,7.52,.756,.46,VI,'Oh, Powder!'),
 (8.45,11.63,.797,.317,VI,'I tried to come back.'),
 (9.87,11.63,.80,.412,VI,'I promise I did.'),
 (12.55,14.55,.226,.50,JINX,'Are you real?'),
 (16.13,18.38,.772,.37,VI,"I’m here."),
 (16.96,18.38,.762,.455,VI,"I’m right here."),
 (REVEAL,END-.46,.149,.235,JINX,'Who’s she?'),
 (REVEAL+1.78,END,.814,.34,CAIT,'Who are you?')]

LINES.extend([
 (END+2.56,END+4.35,.34,.875,VI,"I can't lose you."),
 (END+4.87,END+6.25,.65,.89,VI,"Light it up."),
 (END+6.34,END+7.68,.32,.91,VI,"And I'll find you."),
 (END+7.43,END+8.68,.72,.86,VI,"I promise."),
 (END+8.36,END+9.85,.23,.155,JINX,"Was that why you came?"),
 (END+13.42,END+15.65,.56,.901,JINX,"For this stupid stone?")])

CROSS=END+15.65
DECK=CROSS+1.45
FINISH=DECK+6.8
LINES.extend([
 (DECK+.34,DECK+2.55,.44,.19,VI,"Powder, it's okay."),
 (DECK+2.37,DECK+4.58,.802,.235,JINX,"Stop calling me that."),
 (DECK+4.77,FINISH,.754,.145,JINX,"It's Jinx now.")])

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def camera(t):
    if t>=DECK:
        f=ease((t-DECK)/6.5)
        return 59+48*f,12-5*f,6.45-2.93*f
    u=ease((t-10.95)/(REVEAL+.39-10.95))
    if SKETCH and t<END:
        close=ease(t/6.1)
        near=ease((t-10.7)/2.7)
        back=ease((t-14.45)/4.1)
        radius=2.66-.99*close-.71*near+1.22*back
        return 148+6*close+190*u,4+1.3*4*u*(1-u),radius
    return 154+190*u,4+3.5*4*u*(1-u),2.18-.36*4*u*(1-u)

def signature():
    # Cut brush strokes with a split nib and a rising baseline.
    im=Image.new('RGBA',(800,240))
    d=ImageDraw.Draw(im)
    strokes=[[(75,71),(249,37),(214,73),(92,84)],[(190,59),(223,55),(177,176),(137,204),(66,179),(48,131),(93,160),(139,169)],
             [(271,60),(322,38),(249,194),(231,173)],[(317,184),(291,193),(366,38),(391,44),(420,137),(481,26),(508,32),(418,196),(395,169),(367,99)],
             [(490,61),(529,40),(686,174),(619,154)],[(459,200),(622,50),(750,13),(620,96)]]
    for poly in strokes:
        d.polygon(poly,fill='#090c22')
    im=im.filter(ImageFilter.GaussianBlur(8))
    d=ImageDraw.Draw(im)
    for x,y,c in [(-7,5,'#e42b76'),(5,-3,'#0871be'),(0,0,'#89edff')]:
        for poly in strokes:d.polygon([(a+x,b+y) for a,b in poly],fill=c)
    for a,b in [((47,79),(244,30)),((212,49),(154,210)),((307,48),(241,210)),((476,49),(669,183)),((439,209),(737,12)),((161,222),(623,189))]:
        d.line((a,b),fill='#c1fcff',width=3)
    return im


from .hug_ink import Script

class Dialogue:
    def __init__(self):
        self.shader=compileProgram(compileShader("""#version 330
        uniform vec4 box;
        out vec2 uv;
        void main(){
            uv=vec2(gl_VertexID%2,gl_VertexID/2);
            gl_Position=vec4((box.xy+(uv-.5)*box.zw)*vec2(2,-2)+vec2(-1,1),0,1);
        }""",GL_VERTEX_SHADER),compileShader("""#version 330
        uniform sampler2D letters;
        uniform float alpha;
        in vec2 uv;
        out vec4 color;
        void main(){
            vec2 q=uv;
            color=texture(letters,clamp(q,.001,.999));
            color.a*=alpha;
        }
        """,GL_FRAGMENT_SHADER))
        self.box=glGetUniformLocation(self.shader,'box')
        self.alpha=glGetUniformLocation(self.shader,'alpha')
        self.feedback=compileProgram(compileShader("""#version 330
        out vec2 uv;
        void main(){
            uv=vec2(gl_VertexID%2,gl_VertexID/2);
            gl_Position=vec4(uv*2.-1.,0.,1.);
        }""",GL_VERTEX_SHADER),compileShader(Path(__file__).with_name('feedback.frag').read_text(),GL_FRAGMENT_SHADER))
        self.picture=glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D,self.picture)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
        for axis in (GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T):
            glTexParameteri(GL_TEXTURE_2D,axis,GL_CLAMP_TO_EDGE)
        fonts=Path(__file__).resolve().parents[2]/'assets/fonts'
        self.script=Script(LINES[:-1],VI,JINX,fonts) if SKETCH else None
        self.tiles=[]
        for start,end,x,y,color,text in LINES:
            if self.script and end!=FINISH:continue
            face=fonts/('ReenieBeanie.ttf' if color==VI else 'NanumPenScript.ttf')
            size=101 if color==VI else 86
            if start<DECK and len(text)<14:size+=12
            font=ImageFont.truetype(str(face),size)
            if font.getlength(text)>750:
                font=ImageFont.truetype(str(face),int(size*750/font.getlength(text)))
            im=Image.new('RGBA',(800,240))
            args=dict(xy=(400,120),text=text,font=font,anchor='mm',align='center',spacing=2)
            ImageDraw.Draw(im).multiline_text(**args,fill='#090e20',stroke_width=8)
            im=im.filter(ImageFilter.GaussianBlur(9))
            ImageDraw.Draw(im).multiline_text(**args,fill=color,stroke_width=1)
            if end==FINISH:im=signature()
            self.tiles.append((start,end,x,y,color,self.upload(im)))
        self.words=[]
        for word in ("It's","now."):
            im=Image.new('RGBA',(800,240))
            ImageDraw.Draw(im).text((400,120),word,font=ImageFont.truetype(str(fonts/'NanumPenScript.ttf'),175),
                                    fill='#bcf6ff',anchor='mm',stroke_width=4,stroke_fill='#10182a')
            self.words.append(self.upload(im))

    @staticmethod
    def upload(im):
        tex=glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D,tex)
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,800,240,0,GL_RGBA,GL_UNSIGNED_BYTE,im.tobytes())
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
        return tex

    def draw(self,t,w,h,radius=2.18):
        glActiveTexture(GL_TEXTURE0)
        beat=t-DECK
        # Early dropouts stay close to Cait. Leave the exact fracture frame clean.
        if beat>=0:
            pulses=[(1.24,.18,.39),(2.43,.23,.73),(3.28,.12,.33),(4.63,.19,.53),(5.01,.26,1.),(5.38,.11,.38)]
        else:
            beat=t-REVEAL
            pulses=[(-.40,.16,.39),(.065,.19,.55),(.38,.085,.26),
                    (1.84,.16,.46),(3.43,.21,.59),(4.09,.10,.34),
                    (12.22,.16,.34),(17.31,.17,.43)]
        gain=max(a*ease(1-abs(beat-b)/r) for b,r,a in pulses)
        if gain>0:
            glDisable(GL_DEPTH_TEST)
            glDisable(GL_BLEND)
            glUseProgram(self.feedback)
            glBindTexture(GL_TEXTURE_2D,self.picture)
            glCopyTexImage2D(GL_TEXTURE_2D,0,GL_RGB8,0,0,w,h,0)
            glUniform1f(glGetUniformLocation(self.feedback,'gain'),gain)
            glUniform1f(glGetUniformLocation(self.feedback,'focus'),1-ease((t-REVEAL)/3.4))
            glUniform1f(glGetUniformLocation(self.feedback,'time'),beat)
            glDrawArrays(GL_TRIANGLE_STRIP,0,4)
        if self.script:self.script.draw(t,w,h,radius,gain)
        glUseProgram(self.shader)
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        def stamp(tex,x,y,width,opacity):
            glUniform1f(self.alpha,opacity)
            glUniform4f(self.box,x,y,width,width*.3*w/h)
            glBindTexture(GL_TEXTURE_2D,tex)
            glDrawArrays(GL_TRIANGLE_STRIP,0,4)
        for start,end,x,y,voice,tex in self.tiles:
            if start>=DECK:
                u=t-start
                if u<0 or t>end:continue
                if end==FINISH:
                    # The name lands on the first frame of Vi's reaction.
                    fly=1-ease((u-.055)/.185)
                    settle=1-ease((u-.24)/.18)
                    k=min(1.,1.84*h/w)
                    fade=1-ease((u-1.63)/.4)
                    stamp(self.words[0],.635-(.183+.023*settle)*k,.168,.305*k,ease(u/.1)*fade)
                    stamp(tex,.635+.59*fly,.144+.046*fly,(.287+.042*settle)*k,fade)
                    stamp(self.words[1],.635+.19*k+.19*(1-ease((u-.22)/.16)),.16,.303*k,ease((u-.22)/.16)*fade)
                else:
                    vi=voice==VI
                    f=ease(u/(.39 if vi else .135))
                    stamp(tex,x if vi else .755+.14*(1-f),y if vi else .169,.393 if vi else .45,
                          f*ease((end-t)/.22))
                continue
            if start<t<end:
                u=t-start
                out=ease((end-t)/.30)
                if voice==JINX and start>=REVEAL:
                    # A small overshoot anticipates the final name strike.
                    f=ease(u/.17)
                    recoil=1-ease((u-.17)/.16)
                    width=.405 if start>=END else .375
                    stamp(tex,x+.095*(1-f)-.009*recoil,y,
                          width*(1+.065*recoil),f*out)
                elif voice==CAIT:
                    f=ease(u/.23)
                    stamp(tex,x+.021*(1-f),y,.35,f*out)
                else:
                    # Breath at the reunion, then shorter echoes in the glass.
                    f=ease(u/(.42 if start<END else .27))
                    width=min(.384 if voice==VI else .36, 2*(min(x,1-x)-.034))
                    stamp(tex,x,y+.016*(1-f),width*(.967+.033*f),f*out)
        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)
