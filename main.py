"""PARALLAX / one window, three live scenes and a reversible clock."""
from pathlib import Path
import sys,os
ROOT=Path(__file__).resolve().parent
import glfw as g
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram,compileShader
from PIL import Image,ImageFont,ImageDraw
from parallax.unheard import main as room
from parallax.rescue import main as help_scene
from parallax.promise import main as promise
from parallax.promise.encounter import camera,ease,END,DECK,FINISH
from parallax.trilogy.notebook_art import page
from parallax.trilogy import lettering as letters
INTRO=9.
START=(INTRO,INTRO+17.,INTRO+39.5)
LENGTH=(11.,16.,FINISH)
CODA=START[-1]+FINISH
TOTAL=CODA+12.
TITLES=('I    UNHEARD','II    HELP','III    THE PROMISE')
OUT=ROOT/'output'/'15_trilogy'

def segment(t):
    if t<INTRO:return -1,t,0.
    if t>=CODA:return 3,t-CODA,0.
    i=2 if t>=START[2] else 1 if t>=START[1] else 0
    local=t-START[i]
    return i,min(local,LENGTH[i]),0 if i==2 else max(0.,(local-LENGTH[i])/(START[i+1]-START[i]-LENGTH[i]))

def shot(i,t):
    if i==-1:return letters.orbit(t,False)
    if i==3:
        if t>=6.8:return letters.orbit(t,True)
        return np.array(camera(FINISH))+np.array([0.,2.,6.9])*ease((t-2.)/4.5)
    if i==0:return room.route(t)
    if i==1:return 90*(ease((t-4)/4.5)-ease((t-11.75)/3.35))
    return np.array(camera(t),float)

class Transport:
    def __init__(self,win):
        self.win=win
        self.t=0.
        self.play=True
        self.drag=None
        self.override=None
        self.hud=True
        self.found=False
        self.ink=0.
    def seek(self,t,keep=False):
        old=segment(self.t)[0]
        self.t=float(np.clip(t,0,TOTAL))
        if not keep or segment(self.t)[0]!=old or old in (-1,3):self.override=None
        self.found=False
        self.ink=0.
        self.play=False
    def pose(self,i,t):
        return shot(i,t) if self.override is None else self.override
    def key(self,w,k,scan,action,mods):
        if not action:return
        if k==g.KEY_ESCAPE:g.set_window_should_close(w,True)
        if k in (g.KEY_LEFT,g.KEY_RIGHT):
            self.seek(self.t+(.1 if k==g.KEY_RIGHT else -.1),True)
        if action!=g.PRESS:return
        self.drag=None
        if k==g.KEY_0:self.seek(self.t)
        if k==g.KEY_H:self.hud=not self.hud
        if k==g.KEY_SPACE:
            if self.t>=TOTAL:self.seek(0.)
            self.play=not self.play
            if self.play:self.override=None;self.found=False;self.ink=0.
        if k in (g.KEY_R,g.KEY_HOME,g.KEY_END):
            self.seek(TOTAL if k==g.KEY_END else 0.)
            self.play=k==g.KEY_R
        if g.KEY_F1<=k<=g.KEY_F3:
            self.seek(START[k-g.KEY_F1])
            self.play=True
        if k in (g.KEY_C,g.KEY_P):
            self.seek(START[2]+(promise.CROSS-1.45 if k==g.KEY_C else END+promise.DURATION-1.5))
            self.play=True
        i,t,_=segment(self.t)
        if i in (-1,3) and g.KEY_1<=k<=g.KEY_3:
            if i==3 and t<6.8:
                self.play=False
                self.override=np.array([(151,7,4.4),(90,12,6.8),(40,9,5.8)][k-g.KEY_1],float)
            return
        if g.KEY_1<=k<=g.KEY_3:
            self.play=False
            j=k-g.KEY_1
            if i==0:self.override=room.MARKS[(0,2,3)[j]].copy()
            elif i==1:self.override=j*45.
            elif t>=DECK:self.override=np.array([(151,7,4.4),(90,12,6.8),(40,9,5.8)][j],float)
            elif t<END:self.override=np.array([(154,4,2.18),(80,28,12),(-16,4,2.18)][j],float)
            else:self.seek(START[2]+END+(2.97,10.9,15.36)[j])
    def down(self,x,y):
        i,t,_=segment(self.t)
        self.play=False
        if self.hud and y<60:
            self.drag=('seek',)
            self.move(x,y)
        elif i==-1 or (i==3 and t>=6.8):self.drag=('glass',x,self.pose(i,t),i==3)
        elif i==2 and END<=t<DECK:self.drag=('memory',x,self.t)
        else:self.drag=('orbit',x,y,i,self.pose(i,t))
    def move(self,x,y):
        if not self.drag:return
        if self.drag[0]=='seek':self.seek((x-.05)*TOTAL/.90,True)
        elif self.drag[0]=='glass':
            _,start,a,outro=self.drag
            angle=float(np.clip(a+(x-start)*.85,-1.1,1.1))
            self.found=outro and abs(angle)<(.018 if self.found else .009)
            self.override=0. if self.found else angle
            if not self.found:self.ink=0.
        elif self.drag[0]=='memory':
            _,a,b=self.drag
            self.seek(np.clip(b+12*(x-a),START[2]+END,START[2]+DECK-.001))
        else:
            _,a,b,i,p=self.drag
            dx,dy=x-a,b-y
            if i==0:
                self.override=p.copy()
                self.override[2]+=dx*2.8
                self.override[3]=np.clip(p[3]-dy*.004,-1.2,1.2)
            elif i==1:self.override=np.clip(p+dx*145,0,90)
            else:self.override=np.array([p[0]+dx*190,np.clip(p[1]+dy*.13,-7,74),p[2]])
    def mouse(self,w,b,a,mods):
        if b!=g.MOUSE_BUTTON_LEFT:return
        if a==g.RELEASE:self.drag=None
        else:self.cursor(w,*g.get_cursor_pos(w),press=True)
    def cursor(self,w,x,y,press=False):
        width,height=g.get_window_size(w)
        if width*height:
            (self.down if press else self.move)(x/width,(height-y)*g.get_framebuffer_size(w)[1]/height)
    def scroll(self,w,x,y):
        i,t,_=segment(self.t)
        if i==2 and (t<END or t>=DECK):
            self.play=False
            self.override=self.pose(i,t).copy()
            self.override[2]=np.clip(self.override[2]*1.12**(-y),1.35,13)
        else:self.seek(self.t+y*.25,True)

def run(win,preview):
    player=Transport(win)
    book=letters.Letters()
    def size():
        w,h=g.get_framebuffer_size(win)
        return w,max(0,h-58) if player.hud else h
    renderers=[m.run(win,False,embedded=size) for m in (room,help_scene,promise)]
    g.set_key_callback(win,player.key)
    g.set_cursor_pos_callback(win,player.cursor)
    g.set_mouse_button_callback(win,player.mouse)
    g.set_scroll_callback(win,player.scroll)
    bridge=compileProgram(compileShader("""#version 330
        out vec2 uv;
        void main(){
            uv=vec2(gl_VertexID%2,gl_VertexID/2);
            gl_Position=vec4(2.*uv-1.,0,1);
        }""",GL_VERTEX_SHADER),compileShader((ROOT/'parallax/trilogy/bridge.frag').read_text(),GL_FRAGMENT_SHADER))
    vao=glGenVertexArrays(1)
    textures=glGenTextures(2)
    glUseProgram(bridge)
    for j,name in enumerate(('leftFrame','rightFrame')):
        glUniform1i(glGetUniformLocation(bridge,name),5+j)
        glActiveTexture(GL_TEXTURE5+j)
        glBindTexture(GL_TEXTURE_2D,textures[j])
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGB8,1,1,0,GL_RGB,GL_UNSIGNED_BYTE,None)
    pages=glGenTextures(2)
    glUniform1i(glGetUniformLocation(bridge,'manuscript'),7)
    glActiveTexture(GL_TEXTURE7)
    for j,tex in enumerate(pages):
        im=page(j)
        glBindTexture(GL_TEXTURE_2D,tex)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,*im.size,0,GL_RGBA,GL_UNSIGNED_BYTE,im.tobytes())
    glActiveTexture(GL_TEXTURE0)
    font=ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts/msyh.ttc'),14)
    def hud(w,h,i,t,p):
        im=Image.new('RGBA',(w,58),(5,12,23,255))
        d=ImageDraw.Draw(im)
        note=TITLES[i] if 0<=i<=2 else 'PARALLAX'
        if i==3 and t>=6.8:note+='     /     '+('ALIGNED' if player.found else 'DRAG TO ALIGN')
        if p:note+='     /     '+TITLES[i+1]
        elif i==1:
            a=player.pose(i,t)
            note+='     /     '+('POWDER' if a<22 else 'VI' if a>68 else 'PARALLAX')
        d.text((w*.05,6),note,font=font,fill='#f4d6a8')
        if w>790:d.text((w*.95,6),f'1   /   2   /   3     VIEW       SPACE   {"PAUSE" if player.play else "PLAY"}       {player.t:05.1f}   /   {TOTAL:.1f} s',font=font,anchor='rt',fill='#bed7ed')
        at=lambda s:round(w*(.05+.9*s/TOTAL))
        d.line((at(0),38,at(TOTAL),38),'#435368',3)
        d.line((at(0),38,at(player.t),38),'#74c9ee',3)
        for s in (*START,CODA):d.line((at(s),32,at(s),44),'#efb57e',2)
        x=at(player.t)
        d.ellipse((x-5,33,x+5,43),'white')
        glUseProgram(0)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glWindowPos2i(0,0)
        glDrawPixels(w,58,GL_RGBA,GL_UNSIGNED_BYTE,im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
        glDisable(GL_BLEND)
    def draw():
        w,h=size()
        if w*h==0:return
        i,t,p=segment(player.t)
        chapter=i
        pose=player.pose(i,t)
        if i==-1:i=0
        if i==3:i=2
        if not (chapter==-1 and t<=7.45 or chapter==3 and t>=6.8):
            for j in range(2 if p else 1):
                glViewport(0,0,w,h)
                local=0. if j else t
                if chapter==-1:renderers[0](0.,shot(0,0.))
                elif chapter==3:renderers[2](FINISH+t,pose if t<6.8 else camera(FINISH))
                else:renderers[i+j](local,shot(i+j,local) if j else pose)
                glActiveTexture(GL_TEXTURE5+j)
                glCopyTexImage2D(GL_TEXTURE_2D,0,GL_RGB8,0,0,w,h,0)
                glActiveTexture(GL_TEXTURE0)
            glDisable(GL_DEPTH_TEST)
            glViewport(0,58 if player.hud else 0,w,h)
            glUseProgram(bridge)
            glBindVertexArray(vao)
            glUniform1i(glGetUniformLocation(bridge,'act'),i)
            glUniform1f(glGetUniformLocation(bridge,'progress'),p)
            if p:
                glActiveTexture(GL_TEXTURE7)
                glBindTexture(GL_TEXTURE_2D,pages[i])
                glActiveTexture(GL_TEXTURE0)
            glDrawArrays(GL_TRIANGLE_STRIP,0,4)
        if chapter==-1 or (chapter==3 and t>=4.3):
            glViewport(0,58 if player.hud else 0,w,h)
            book.draw(t,chapter==3,pose if np.isscalar(pose) else .57,player.ink,w/h)
        if player.hud:
            glViewport(0,0,w,h+58)
            hud(w,h,chapter,t,p)
    if preview:
        OUT.mkdir(exist_ok=True,parents=True)
        def frame():
            draw()
            w,h=g.get_framebuffer_size(win)
            glPixelStorei(GL_PACK_ALIGNMENT,1)
            return Image.frombytes('RGB',(w,h),glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        times=[4.6,10.8,24.25,28,34.7,37.2,46.43,51,71.75,80.3,CODA-1,TOTAL]
        sheet=Image.new('RGB',(1080,900))
        for k,t in enumerate(times):
            player.seek(t)
            shot_frame=frame()
            if k in (2,6):shot_frame.save(OUT/('monkey.png' if k==2 else 'promise.png'))
            sheet.paste(shot_frame.resize((360,224)),(k%3*360,k//3*224))
        sheet.save(OUT/'trilogy.png')
        def key(k):player.key(win,k,0,g.PRESS,0)
        for i in range(3):
            key(g.KEY_F1+i)
            assert player.play and player.t==START[i]
            key(g.KEY_SPACE)
            player.seek(START[i]+6)
            key(g.KEY_1)
            a=frame().tobytes()
            key(g.KEY_3)
            assert frame().tobytes()!=a and player.t==START[i]+6
            player.down(.45,200)
            player.move(.29,200)
            assert frame().tobytes()!=a
            key(g.KEY_0)
        # Compare exact scene pixels after crossing both chapter boundaries backwards.
        samples=[2.,4.5,8.7,11.,23.6,34.66,37.2,41.,45.8,52.,71.,80.,86.,92.,95.,CODA+4.,TOTAL-2.]
        saved={}
        player.down(.05,23)
        for t in samples+samples[::-1]:
            player.move(.05+.9*t/TOTAL,23)
            assert abs(player.t-t)<.00001
            img=frame().tobytes()
            if t in saved:assert img==saved[t],t
            saved[t]=img
        player.seek(TOTAL)
        assert not player.found
        player.down(.5,200)
        player.move(.42,200)
        assert player.found and player.override==0.
        player.ink=1.
        frame().save(OUT/'aligned.png')
        player.move(.34,200)
        assert not player.found and not player.ink
        player.drag=None
        print('Orbit, presets, alignment and reverse seek OK',TOTAL)
        if '--titles' in sys.argv:
            player.hud=False
            proof=Image.new('RGB',(1200,900))
            for j,at in enumerate([.95,4.6,7.32,8.55,CODA+.25,CODA+3.3,CODA+4.35,CODA+5.35,CODA+7.8,CODA+9.7,TOTAL,TOTAL]):
                player.seek(at)
                if j==11:
                    player.down(.5,200)
                    player.move(.42,200)
                    player.ink=1.
                    player.drag=None
                proof.paste(frame().resize((400,225)),(400*(j%3),225*(j//3)))
            proof.save(OUT/'titles.png')
            for name,start,end in [('intro',0.,INTRO+1.76),('epilogue',CODA-2.3,TOTAL)]:
                frames=[]
                for t in np.arange(start,end,.08):
                    player.seek(t)
                    frames.append(frame().resize((640,360),Image.Resampling.LANCZOS))
                if name=='epilogue':
                    player.seek(TOTAL)
                    player.down(.5,200)
                    for j in range(43):
                        player.move(.5-.08*ease((j-5)/18),200)
                        if player.found:player.ink=min(1.,player.ink+.12)
                        frames.append(frame().resize((640,360),Image.Resampling.LANCZOS))
                    player.drag=None
                frames[0].save(OUT/(name+'.gif'),save_all=True,append_images=frames[1:],duration=80,loop=0)
        if '--movie' in sys.argv:
            import cv2
            player.hud=False
            g.set_window_size(win,960,540)
            g.poll_events()
            fps=20
            writer=cv2.VideoWriter(str(OUT/'Parallax.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),fps,(960,540))
            if not writer.isOpened():raise RuntimeError('No MPEG-4 encoder')
            try:
                for k in range(round(TOTAL*fps)):
                    player.seek(k/fps)
                    writer.write(cv2.cvtColor(np.asarray(frame()),cv2.COLOR_RGB2BGR))
                    if k%200==0:print('video',k,flush=True)
            finally:writer.release()
        if '--gif' in sys.argv:
            player.hud=False
            for name,start,end in [('door',INTRO+9.6,INTRO+18.),('mist',INTRO+31.8,INTRO+40.5)]:
                frames=[]
                for t in np.arange(start,end,.08):
                    player.seek(t)
                    frames.append(frame().resize((640,360),Image.Resampling.LANCZOS))
                frames[0].save(OUT/(name+'.gif'),save_all=True,append_images=frames[1:],duration=80,loop=0)
        return
    last=g.get_time()
    while not g.window_should_close(win):
        g.poll_events()
        now=g.get_time()
        if player.play:
            player.t=min(TOTAL,player.t+min(.1,now-last))
            if player.t>=TOTAL:player.play=False
        if player.found:player.ink=min(1.,player.ink+min(.1,now-last)*1.65)
        last=now
        draw()
        g.swap_buffers(win)
        if not player.play:g.wait_events_timeout(.05)

if __name__=='__main__':
    preview='--preview' in sys.argv
    if not g.init():raise RuntimeError('GLFW')
    try:
        g.window_hint(g.CONTEXT_VERSION_MAJOR,3)
        g.window_hint(g.CONTEXT_VERSION_MINOR,3)
        g.window_hint(g.OPENGL_PROFILE,g.OPENGL_COMPAT_PROFILE)
        g.window_hint(g.STENCIL_BITS,8)
        g.window_hint(g.SAMPLES,4)
        g.window_hint(g.VISIBLE,not preview)
        win=g.create_window(960 if preview else 1280,598 if preview else 778,'PARALLAX    /    F1   F2   F3    Chapters      Drag   Orbit      H   HUD      R   Replay',None,None)
        if not win:raise RuntimeError('OpenGL 3.3 compatibility context required')
        g.make_context_current(win)
        g.swap_interval(1)
        run(win,preview)
    finally:g.terminate()
