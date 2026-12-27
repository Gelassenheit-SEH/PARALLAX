"""HELP / a single reversible playhead and two independent lines of sight."""
from pathlib import Path
import argparse,sys,ctypes,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from .story import HIT,UNIT,N,MID,fragments,targets,positions,caption
from .stage import Stage

HERE=Path(__file__).resolve().parent
from parallax import projection as gpu
g,gl=gpu.g,gpu.gl
OUT=HERE.parents[1]/'output'/'10_help'

class Player:
    def __init__(self):
        self.t,self.angle,self.play=0.,0.,True
        self.drag=None
    def seek(self,t):
        self.t=min(1.,max(0.,t))
        self.play=False
    def key(self,w,k,scan,action,mods):
        if action==g.RELEASE or (action==g.REPEAT and k not in (g.KEY_LEFT,g.KEY_RIGHT)):return
        if g.KEY_1<=k<=g.KEY_3:self.angle=(k-g.KEY_1)*45.
        elif k==g.KEY_SPACE:
            if self.t>=1:self.t=0
            self.play=not self.play
        elif k==g.KEY_F:self.seek(HIT)
        elif k==g.KEY_R:self.seek(.54)
        elif k==g.KEY_HOME:self.seek(0.)
        elif k==g.KEY_END:self.seek(1.)
        elif k in (g.KEY_LEFT,g.KEY_RIGHT):self.seek(self.t+(.005 if k==g.KEY_RIGHT else -.005))
        elif k==g.KEY_ESCAPE:g.set_window_should_close(w,True)
    def mouse(self,w,action,x,y):
        if action==g.RELEASE:self.drag=None;return
        self.drag=('time' if y>.87 else 'orbit',x,self.angle)
        self.move(x)
    def move(self,x):
        if self.drag:
            kind,x0,a=self.drag
            if kind=='time':self.seek((x-.06)/.88)
            else:self.angle=np.clip(a+(x-x0)*138,0,90)
    def tick(self,dt):
        if self.play:
            self.t=min(1,self.t+dt/16)
            if self.t==1:self.play=False

def run(win,preview,embedded=None):
    frame_size=embedded or (lambda:g.get_framebuffer_size(win))
    player=Player()
    points=fragments()
    static=Stage()
    static.factory()
    scenery=np.concatenate(static.parts)
    program=gpu.compileProgram(*[gpu.compileShader((HERE/name).read_text(),kind) for name,kind in
             [('help.vert',gl.GL_VERTEX_SHADER),('help.frag',gl.GL_FRAGMENT_SHADER)]])
    loc={k:gl.glGetUniformLocation(program,k) for k in ('section','cloud','proof','architecture','angle','phase','resolution','aspect')}
    cloud=gpu.upload(points)
    instance=int(gl.glGetIntegerv(gl.GL_ARRAY_BUFFER_BINDING))
    def batch(data):
        vao=gl.glGenVertexArrays(1)
        gl.glBindVertexArray(vao)
        buf=gl.glGenBuffers(1)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER,buf)
        gl.glBufferData(gl.GL_ARRAY_BUFFER,data.nbytes,data,gl.GL_STATIC_DRAW)
        for i in (0,1):
            gl.glEnableVertexAttribArray(i)
            gl.glVertexAttribPointer(i,3,gl.GL_FLOAT,False,24,ctypes.c_void_p(i*12))
        return vao,buf
    factory,_=batch(scenery)
    actors,buffer=batch(scenery)
    fontpath=str(Path(os.environ['WINDIR'])/'Fonts'/'msyh.ttc')
    font=ImageFont.truetype(fontpath,16)
    small=ImageFont.truetype(fontpath,13)
    def hud(w,h):
        t,a=player.t,player.angle
        inside=a>68
        view='VI     /     救援室' if inside else 'POWDER     /     厂房外' if a<22 else 'PARALLAX     /     碎片之间'
        def strip(height,y):
            im=Image.new('RGBA',(w,height),(8,14,24,232))
            def flush():
                gl.glWindowPos2i(0,y)
                gl.glDrawPixels(w,height,gl.GL_RGBA,gl.GL_UNSIGNED_BYTE,im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
            return ImageDraw.Draw(im),flush
        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(gl.GL_SRC_ALPHA,gl.GL_ONE_MINUS_SRC_ALPHA)
        pen,flush=strip(42,h-42)
        pen.text((20,9),'II    /    HELP       +       '+view,'#a0e2ff',font)
        pen.text((w-18,11),'1   POWDER      2   ORBIT      3   VI      /      SPACE   '+('PAUSE' if player.play else 'PLAY'),'#d3bda3',small,anchor='rt')
        flush()
        pen,flush=strip(68,0)
        pen.text((w*.06,4),caption(t,inside) if inside or a<22 else '同一时刻 · 拖动场景改变观察方向','#ffdfa7',font)
        pen.text((w*.94,7),f'R   54%      F   70%        /        {t*16:05.2f} s     {t*100:04.1f}%','#a5ddff',small,anchor='rt')
        x=w*(.06+.88*t)
        pen.line((w*.06,37,w*.94,37),'#53657f',3)
        pen.line((w*.06,37,x,37),'#72deff',3)
        for stamp,label in [(0,'携带'),(.22,'放出'),(.54,'爆发前'),(.627,'冲击'),(.7,'对齐'),(1,'余波')]:
            u=w*(.06+.88*stamp)
            pen.line((u,31,u,42),'#d1ae76',2)
            pen.text((u,46),label,'#b6bdc9',small,anchor='mt')
        pen.ellipse((x-6,31,x+6,43),'white')
        flush()
        gl.glDisable(gl.GL_BLEND)
    last_scene=None
    def draw(proof=False):
        nonlocal last_scene
        w,h=frame_size()
        if min(w,h)<1:return
        t=player.t
        gl.glClearColor(0.,0.,0.,1.) if proof else gl.glClearColor(.054,.087,.14,1.)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT|gl.GL_DEPTH_BUFFER_BIT|gl.GL_STENCIL_BUFFER_BIT)
        gl.glViewport(0,0,w,h)
        gl.glUseProgram(program)
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glUniform1i(loc['proof'],proof)
        gl.glUniform1f(loc['phase'],t)
        gl.glUniform1f(loc['aspect'],w/h)
        gl.glUniform2f(loc['resolution'],w,h)
        gl.glUniform1f(loc['angle'],np.radians(player.angle))
        if not proof:
            gl.glUniform1i(loc['cloud'],False)
            gl.glUniform1i(loc['architecture'],True)
            gl.glBindVertexArray(factory)
            gl.glDrawArrays(gl.GL_TRIANGLES,0,static.screen_start)
            gl.glDrawArrays(gl.GL_TRIANGLES,static.screen_end,len(scenery)-static.screen_end)
            gl.glUniform1i(loc['architecture'],False)
            gl.glBindVertexArray(actors)
            if last_scene is None or last_scene[0]!=t:
                dynamic=Stage()
                dynamic.story(t)
                data=np.concatenate(dynamic.parts)
                gl.glBindBuffer(gl.GL_ARRAY_BUFFER,buffer)
                gl.glBufferData(gl.GL_ARRAY_BUFFER,data.nbytes,data,gl.GL_STREAM_DRAW)
                last_scene=(t,dynamic.exterior_count,len(data))
            _,cut,total=last_scene
            gl.glDrawArrays(gl.GL_TRIANGLES,0,cut)
            gl.glUniform1i(loc['section'],2)
            gl.glDrawArrays(gl.GL_TRIANGLES,cut,total-cut)
            gl.glUniform1i(loc['section'],0)
            # Opaque for both sets of actors. Only the luminous fragment pass
            # can see through this projection surface, never through its frame.
            gl.glUniform1i(loc['architecture'],True)
            gl.glBindVertexArray(factory)
            screen=(gl.GL_TRIANGLES,static.screen_start,static.screen_end-static.screen_start)
            gl.glEnable(gl.GL_STENCIL_TEST)
            gl.glStencilFunc(gl.GL_ALWAYS,1,0xff)
            gl.glStencilOp(gl.GL_KEEP,gl.GL_KEEP,gl.GL_REPLACE)
            gl.glDrawArrays(*screen)
            if t>=.585:
                # Hidden actors must not punch holes in the luminous projection.
                # Reset depth only where the pane itself won the depth test.
                gl.glStencilFunc(gl.GL_EQUAL,1,0xff)
                gl.glColorMask(False,False,False,False)
                gl.glDepthFunc(gl.GL_ALWAYS)
                gl.glDepthRange(1.,1.)
                gl.glDrawArrays(*screen)
                gl.glDepthRange(0.,1.)
                gl.glDepthFunc(gl.GL_LESS)
                gl.glColorMask(True,True,True,True)
            gl.glDisable(gl.GL_STENCIL_TEST)
            gl.glUniform1i(loc['architecture'],False)
        if t>=.585:
            pos=positions(points,t)
            gl.glBindVertexArray(cloud)
            gl.glBindBuffer(gl.GL_ARRAY_BUFFER,instance)
            gl.glBufferSubData(gl.GL_ARRAY_BUFFER,0,pos.nbytes,pos)
            gl.glUniform1i(loc['cloud'],True)
            gl.glDrawArraysInstanced(gl.GL_TRIANGLES,0,36,len(pos))
        gl.glBindVertexArray(0)
        gl.glUseProgram(0)
        gl.glDisable(gl.GL_DEPTH_TEST)
        if not proof and not embedded:hud(w,h)
    if embedded:
        def render(t,angle):
            player.t,player.angle=t/16,angle
            draw()
        return render
    if preview:
        OUT.mkdir(parents=True,exist_ok=True)
        w,h=frame_size()
        def capture(proof=False):
            draw(proof)
            data=gl.glReadPixels(0,0,w,h,gl.GL_RGB,gl.GL_UNSIGNED_BYTE)
            return Image.frombytes('RGB',(w,h),data).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        def key(k):player.key(win,k,0,g.PRESS,0)
        if args.sweep:
            from .orbit_check import sweep
            return sweep(win,player,capture,OUT,args.sweep)
        for t,k,name in [(sec/16,3,'impact_%02d'%round(sec*10)) for sec in (9.4,9.6,9.8,10,10.2,10.5,11,11.5,12,13)]+[(.71,2,'loose'),(.86,2,'collapse_side'),(.86,3,'collapse_front'),(.17,3,'hit1'),(.326,3,'hit2'),(.478,3,'hit3'),(.54,2,'chair'),(0,2,'roof'),(.442,2,'hammer'),(.758,2,'detach'),(1,2,'debris'),(.749,3,'wall'),(.808,3,'pipe'),(.808,2,'profile'),(.685,2,'trajectory'),(.39,1,'ears'),(.56,1,'peek'),(.683,1,'lift'),(.671,3,'air'),(.743,3,'steel'),(.81,3,'lenses'),(.895,3,'burial'),(0,3,'start'),(.442,3,'strike'),(.38,3,'unlock'),(.77,3,'fall'),(1,1,'end'),(0,1,'carry'),(.24,3,'locked'),(.34,1,'release'),(.54,1,'outside'),(.54,3,'rescue'),
                         (.628,3,'blast'),(HIT,1,'monkey'),(HIT,2,'between'),(HIT,3,'breach'),(1,3,'ruin')]:
            player.seek(t)
            key(g.KEY_1+k-1)
            assert player.t==t
            capture().save(OUT/(name+'.png'))
        key(g.KEY_F)
        for k,mask in zip((g.KEY_1,g.KEY_3),targets()):
            key(k)
            im=np.array(capture(True))
            u=((np.arange(N)+.5-N/2)*UNIT*h/5.28+w/2).astype(int)
            v=((1.76-(N-np.arange(N)-.5)*UNIT)*h/5.28+h/2).astype(int)
            err=np.count_nonzero((im[v[:,None],u,0]>0)!=mask)
            print('GPU mask errors',err)
            assert err==0
        im=capture()
        player.mouse(win,g.PRESS,.06+.88*.94,.95)
        player.move(.06+.88*.70)
        player.mouse(win,g.RELEASE,0,0)
        assert not player.play and np.array_equal(np.asarray(im),np.asarray(capture()))
        print('rewind OK',len(points),gl.glGetString(gl.GL_RENDERER))
        key(g.KEY_1)
        key(g.KEY_R)
        player.mouse(win,g.PRESS,.2,.45)
        player.move(.55)
        player.mouse(win,g.RELEASE,0,0)
        assert player.t==.54 and 0<player.angle<90
        key(g.KEY_SPACE)
        player.tick(.16)
        key(g.KEY_SPACE)
        assert abs(player.t-.55)<1e-6 and not player.play
        if args.gif:
            # Replay with the interactive clock, then scrub both ways across the cut.
            for k in (g.KEY_1,g.KEY_3):
                key(k)
                key(g.KEY_HOME)
                key(g.KEY_SPACE)
                for i in range(161):
                    draw()
                    player.tick(.1)
                assert player.t==1 and not player.play
                player.mouse(win,g.PRESS,.94,.95)
                checks={}
                samples=sorted(set(range(0,321,8)) | set(range(184,301)))
                for i in [*reversed(samples),*samples]:
                    player.move(.06+.88*(i/320))
                    im=capture().tobytes()
                    if i in checks:assert checks[i]==hash(im)
                    checks[i]=hash(im)
                player.mouse(win,g.RELEASE,0,0)
                print('play + scrub OK',k)
            frames=[]
            for t in sorted(set([i/80 for i in range(81)]+[.54,.585,.628])):
                player.seek(t)
                frame=Image.new('RGB',(640,724),'#8ba4b0')
                for k,y in [(g.KEY_1,0),(g.KEY_3,364)]:
                    key(k)
                    frame.paste(capture().resize((640,360),Image.Resampling.LANCZOS),(0,y))
                frames.append(frame)
            frames[0].save(OUT/'comparison.gif',save_all=True,append_images=frames[1:],
                           duration=[950 if i in (0,44,59,83) else 105 for i in range(len(frames))],loop=0)
        return
    g.set_key_callback(win,player.key)
    g.set_scroll_callback(win,lambda w,x,y:player.seek(player.t+.012*y))
    def mouse(win,button,action,mods):
        if button==g.MOUSE_BUTTON_LEFT:
            x,y=g.get_cursor_pos(win)
            width,height=g.get_window_size(win)
            player.mouse(win,action,x/max(width,1),y/max(height,1))
    g.set_mouse_button_callback(win,mouse)
    g.set_cursor_pos_callback(win,lambda win,x,y:player.move(x/max(1,g.get_window_size(win)[0])))
    last=g.get_time()
    while not g.window_should_close(win):
        now=g.get_time()
        player.tick(min(now-last,.10))
        last=now
        draw()
        g.swap_buffers(win)
        if player.play:g.poll_events()
        else:g.wait_events_timeout(.06)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--gif',action='store_true')
    parser.add_argument("--sweep",choices=["after"])
    args=parser.parse_args()
    args.preview |= args.gif or bool(args.sweep)
    if not g.init():raise RuntimeError('GLFW initialization failed')
    try:
        g.window_hint(g.STENCIL_BITS,8)
        g.window_hint(g.VISIBLE,not args.preview)
        g.window_hint(g.CONTEXT_VERSION_MAJOR,3)
        g.window_hint(g.CONTEXT_VERSION_MINOR,3)
        g.window_hint(g.OPENGL_PROFILE,g.OPENGL_COMPAT_PROFILE)
        win=g.create_window(960 if args.preview else 1280,540 if args.preview else 720,'PARALLAX   /   II   HELP',None,None)
        if not win:raise RuntimeError('OpenGL 3.3 compatibility profile required')
        g.make_context_current(win)
        g.swap_interval(1)
        run(win,args.preview)
    finally:g.terminate()


