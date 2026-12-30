from pathlib import Path
import sys,ctypes
from math import sin,cos,radians,pi
D=Path(__file__).resolve().parent
OUT=D.parents[1]/'output/14_promise'
import numpy as np
import glfw as g
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader,compileProgram
from PIL import Image
from .encounter import SKETCH,Dialogue,camera,END,ease,REVEAL
from .echoes import Echoes
from .fracture import Glass,DURATION
from .relics import Relics
from .encounter import CROSS,DECK,FINISH
from .platform_mesh import Stage,scene

def skyline():
    rng=np.random.default_rng(14)
    s=Stage()
    s.inside=False
    for i in range(46):
        a=i*2*pi/46
        r=rng.uniform(10,15)
        x,z=r*cos(a),r*sin(a)
        h=rng.uniform(1.6,6)
        s.box(x,h-6,z,1.65,12,1.65,'142139')
        s.box(x,h,z,1.78,.14,1.78,'37516a')
        s.shape((x,h+.06,z),(.76,.64,.76),'203b58',10)
        s.rod((x+.51,h,z),(x+.51,h+1.55,z),.108,'18283b')
        for k in range(4):
            for j in [-1,0,1]:
                if rng.random()<.43:
                    dx,dz=(-.84*np.sign(x),j*.44) if abs(x)>abs(z) else (j*.44,-.84*np.sign(z))
                    s.box(x+dx,h-.6-k*.83,z+dz,.13,.36,.13,rng.choice(['7abca6','e5ad64','6fb6cc']))
    return np.concatenate(s.parts)

def program():
    return compileProgram(*(compileShader((D/n).read_text(),t) for n,t in [('scene.vert',GL_VERTEX_SHADER),('scene.frag',GL_FRAGMENT_SHADER)]))

def run(win,preview,embedded=None):
    frame_size=embedded or (lambda:g.get_framebuffer_size(win))
    prog=program()
    glUseProgram(prog)
    def loc(n):return glGetUniformLocation(prog,n)
    data=np.load(D.parents[1]/'assets/models/embrace.npz')
    cait=np.load(D.parents[1]/'assets/models/cait.npy')
    cait[:,0]-=3.92
    chunks=[np.concatenate([scene(),skyline()]),data['Vi'],data['Jinx'],cait]
    v=np.concatenate([np.column_stack((np.pad(a,((0,0),(0,18-a.shape[1]))),np.full(len(a),i))) for i,a in enumerate(chunks)]).astype('f4')
    glass=Glass()
    echoes=Echoes()
    relics=Relics()
    lens=compileProgram(compileShader("""#version 330
        out vec2 uv;
        void main(){
            uv=vec2(gl_VertexID%2,gl_VertexID/2);
            gl_Position=vec4(2.*uv-1.,0.,1.);
        }""",GL_VERTEX_SHADER),compileShader((D/'lens.frag').read_text(),GL_FRAGMENT_SHADER))
    plate=glGenTextures(1)
    glActiveTexture(GL_TEXTURE1)
    glBindTexture(GL_TEXTURE_2D,plate)
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
    for axis in (GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T):
        glTexParameteri(GL_TEXTURE_2D,axis,GL_CLAMP_TO_EDGE)
    glActiveTexture(GL_TEXTURE0)
    stage=glGenVertexArrays(1)
    posed=np.load(D.parents[1]/'assets/models/confrontation.npz')
    extra=np.concatenate([posed['Vi'],posed['Jinx']])
    shadow=glGenTextures(1)
    shadow_fbo=glGenFramebuffers(1)
    glActiveTexture(GL_TEXTURE3)
    glBindTexture(GL_TEXTURE_2D,shadow)
    glTexImage2D(GL_TEXTURE_2D,0,GL_DEPTH_COMPONENT24,1536,1536,0,GL_DEPTH_COMPONENT,GL_FLOAT,None)
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_COMPARE_MODE,GL_COMPARE_REF_TO_TEXTURE)
    glUseProgram(prog)
    glUniform1i(loc('shadowMap'),3)
    glBindFramebuffer(GL_FRAMEBUFFER,shadow_fbo)
    glFramebufferTexture2D(GL_FRAMEBUFFER,GL_DEPTH_ATTACHMENT,GL_TEXTURE_2D,shadow,0)
    glDrawBuffer(GL_NONE)
    glReadBuffer(GL_NONE)
    assert glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE
    glBindFramebuffer(GL_FRAMEBUFFER,0)
    portal=glGenTextures(1)
    glActiveTexture(GL_TEXTURE2)
    glBindTexture(GL_TEXTURE_2D,portal)
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGB8,1,1,0,GL_RGB,GL_UNSIGNED_BYTE,None)
    glActiveTexture(GL_TEXTURE0)
    glBindVertexArray(stage)
    stage_buffer=glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER,stage_buffer)
    glBufferData(GL_ARRAY_BUFFER,v.nbytes+extra.nbytes,np.concatenate((v,extra)),GL_STATIC_DRAW)
    for i,n in enumerate([3]*6+[1]):
        glEnableVertexAttribArray(i)
        glVertexAttribPointer(i,n,GL_FLOAT,False,76,ctypes.c_void_p(12*i))
    glEnable(GL_DEPTH_TEST)
    angle=-3.25
    pitch=4.
    distance=2.18
    dialogue=Dialogue()
    elapsed=END if preview else 0.
    playing=not preview
    manual=preview
    def take_over():
        nonlocal playing,manual
        manual=True
        playing=False
    drag=None
    def mouse(w,b,a,m):
        nonlocal drag,playing
        if a==g.PRESS and not manual and END+DURATION<=elapsed<DECK:
            playing=False
            drag=(g.get_cursor_pos(w)[0],elapsed)
            return
        if a==g.PRESS:take_over()
        drag=(*g.get_cursor_pos(w),angle,pitch) if a==g.PRESS else None
    def move(w,x,y):
        nonlocal angle,pitch,elapsed
        if drag and len(drag)==2:
            x0,t0=drag
            elapsed=np.clip(t0+8*(x-x0)/g.get_window_size(w)[0],END+DURATION,CROSS)
            return
        if drag:
            u,v,r,p=drag
            angle=r+(x-u)*115/g.get_window_size(w)[0]
            pitch=np.clip(p+(y-v)*.135,-7,74)
    def scroll(w,x,y):
        nonlocal distance
        take_over()
        distance=np.clip(distance*1.12**(-y),(.94 if elapsed<END else 1.35),13)
    def key(w,k,sc,a,m):
        nonlocal angle,pitch,distance,playing,elapsed,drag,manual
        if not a:return
        if k==g.KEY_SPACE and a==g.PRESS:
            if elapsed>=FINISH:elapsed=0.
            manual=False
            playing=not playing
            drag=None
        if k==g.KEY_C and a==g.PRESS:
            elapsed=CROSS-1.45
            angle,pitch,distance=camera(elapsed)
            manual=False
            playing=True
            drag=None
        if k==g.KEY_P and a==g.PRESS:
            elapsed=END+DURATION-1.5
            angle,pitch,distance=camera(elapsed)
            manual=False
            playing=True
            drag=None
        if k==g.KEY_R:
            elapsed=0.
            manual=False
            playing=True
            drag=None
        if k in presets or k in (g.KEY_LEFT,g.KEY_RIGHT):
            take_over()
            drag=None
        if k==g.KEY_ESCAPE:g.set_window_should_close(w,True)
        if k in presets:
            angle,pitch,distance=presets[k]
            elapsed=END if k==50 else 0.
        if k in [g.KEY_LEFT,g.KEY_RIGHT]:angle+=.5 if k==g.KEY_RIGHT else -.5
    presets={49:(154,4,2.18),50:(-16,4,2.18),51:(80,28,12),52:(-3.25,4,2.18)}
    g.set_key_callback(win,key)
    g.set_mouse_button_callback(win,mouse)
    g.set_cursor_pos_callback(win,move)
    g.set_scroll_callback(win,scroll)
    memory_turn=0.
    capture_pose=None
    lift=0.0
    clock=0.0
    def draw(mode=0):
        w,h=frame_size()
        if not w*h:return
        if elapsed>=DECK:
            result=stage_draw(mode,True)
            if not manual and not mode:dialogue.draw(elapsed,w,h)
            return result
        if not mode and not manual and elapsed>=END:
            if glass.size!=(w,h):
                mask=stage_draw(1)[:,:,0]
                stage_draw()
                glass.capture(w,h,mask)
            through=ease((elapsed-CROSS)/(DECK-CROSS))
            if through:
                stage_draw(0,True)
                glActiveTexture(GL_TEXTURE2)
                glCopyTexImage2D(GL_TEXTURE_2D,0,GL_RGB8,0,0,w,h,0)
                glActiveTexture(GL_TEXTURE0)
            glass.render(elapsed-END,memory_turn)
            echoes.render(elapsed-END,glass,memory_turn)
            relics.render(elapsed-END-DURATION,glass,through=through,turn=memory_turn)
            dialogue.draw(elapsed,w,h)
        else:
            glass.size=None
            return stage_draw(mode)
    def stage_draw(mode=0,final=False,fixed=False):
        glBindVertexArray(stage)
        w,h=frame_size()
        if not w*h:return
        glViewport(0,0,w,h)
        glClearColor(*((0,0,0) if mode else (.119,.195,.266)),1.)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        yaw,tilt,radius=camera(DECK) if final and elapsed<DECK else (angle,pitch,distance)
        a,b=radians(yaw),radians(tilt)
        glUseProgram(prog)
        f=1. if fixed else ease((elapsed-DECK)/6.5)
        glUniform3f(loc('target'),* ((-.67+1.03*f,1.06+.18*f,0) if final else (0,0,0)))
        glUniform1f(loc("release"),0 if final else ease((elapsed-REVEAL-.14)/2.6))
        glUniform1f(loc("pan"),0 if final else ease((elapsed-REVEAL+.76)/1.1))
        glUniform3f(loc('orbit'),a,b,radius)
        glUniform1f(loc('aspect'),w/h)
        glUniform1i(loc('mode'),mode)
        hug=SKETCH and not final and not mode and elapsed<DECK
        quiet=ease(elapsed/7.4)*(1.-ease((elapsed-14.45)/4.95)) if hug else 0.
        # Returning to the sisters when orbiting away keeps free views usable.
        rack=ease((elapsed-19.38)/1.31)*ease((cos(a-radians(344))-.89)/.10) if hug else 0.
        focus=radius-.12+rack*(3.92*cos(a)*cos(b)+.12)
        glUniform1f(loc('focus'),focus)
        glUniform1f(loc('attention'),rack)
        glUniform1f(loc('quiet'),quiet)
        glUniform1f(loc('lift'),lift+quiet*(.194*ease((2.35-radius)/.95)+.046*ease((1.4-radius)/.44)))
        glUniform1f(loc('wind'),1.+.32*ease((END-elapsed)/3.) if SKETCH else 1.)
        glUniform1f(loc('phase'),clock*pi/4)
        glUniform1f(loc('coda'),max(0.,elapsed-FINISH))
        beat=elapsed-DECK-4.99
        glUniform1f(loc('bow'),(.176*ease(beat/1.17)-.018*ease((beat-1.17)/.52)) if final else 0.)
        if not mode:
            glBindFramebuffer(GL_FRAMEBUFFER,shadow_fbo)
            glViewport(0,0,1536,1536)
            glClear(GL_DEPTH_BUFFER_BIT)
            glUniform1i(loc('casting'),1)
            if final:
                glDrawArrays(GL_TRIANGLES,0,len(chunks[0]))
                glDrawArrays(GL_TRIANGLES,len(v),len(extra))
                glDrawArrays(GL_TRIANGLES,len(v)-len(cait),len(cait))
            else:glDrawArrays(GL_TRIANGLES,0,len(v))
            glBindFramebuffer(GL_FRAMEBUFFER,0)
            glViewport(0,0,w,h)
            glUniform1i(loc('casting'),0)
        start=len(v)-len(chunks[-1]) if mode==2 else 0
        if final:
            if mode!=2:
                glDrawArrays(GL_TRIANGLES,0,len(chunks[0]))
                glDrawArrays(GL_TRIANGLES,len(v),len(extra))
            glDrawArrays(GL_TRIANGLES,len(v)-len(cait),len(cait))
        else:glDrawArrays(GL_TRIANGLES,start,len(v)-start)
        if mode:
            glPixelStorei(GL_PACK_ALIGNMENT,1)
            return np.frombuffer(glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE),np.uint8).reshape(h,w,3)
        if hug:
            glActiveTexture(GL_TEXTURE1)
            glBindTexture(GL_TEXTURE_2D,plate)
            glCopyTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,0,0,w,h,0)
            glActiveTexture(GL_TEXTURE0)
            glUseProgram(lens)
            glUniform1i(glGetUniformLocation(lens,'plate'),1)
            glUniform1f(glGetUniformLocation(lens,'blur'),(2.1+6.*quiet+3.4*rack)*h/540.)
            glDisable(GL_DEPTH_TEST)
            glDrawArrays(GL_TRIANGLE_STRIP,0,4)
            glEnable(GL_DEPTH_TEST)
        if not manual and elapsed<END:dialogue.draw(elapsed,w,h,radius)
    def shot(name):
        draw()
        w,h=frame_size()
        Image.frombytes('RGB',(w,h),glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(OUT/(name+'.png'))
    if embedded:
        def render(t,pose,turn=0.):
            nonlocal elapsed,angle,pitch,distance,clock,manual,memory_turn,capture_pose
            memory_turn=turn
            if END<=t<DECK:
                pose=camera(END) if pose is None else tuple(pose)
                if pose!=capture_pose:glass.size=None
                capture_pose=pose
            manual=False
            glEnable(GL_DEPTH_TEST)
            # A seek directly into the glass must use the same source as playback.
            if END<=t<DECK and glass.size!=frame_size():
                elapsed,clock=END,END%8
                angle,pitch,distance=pose
                draw()
            elapsed=t
            clock=(t if t>=CROSS else min(t,END))%8
            angle,pitch,distance=pose
            draw()
        return render
    if preview:
        OUT.mkdir(parents=True,exist_ok=True)
        if '--reaction' in sys.argv:
            # Hold the camera still to inspect the wind and the head turn.
            angle,pitch,distance=101,3,2.68
            frames=[]
            for i in range(81):
                elapsed=DECK+4.25+i/24
                clock=elapsed%8
                elapsed=min(elapsed,FINISH)
                stage_draw(0,True,True)
                im=Image.frombytes('RGB',(960,540),glReadPixels(0,0,960,540,GL_RGB,GL_UNSIGNED_BYTE)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                frames.append(im.resize((768,432)))
            frames[0].save(OUT/'reaction.gif',save_all=True,append_images=frames[1:],duration=40,loop=0)
            return
        echo_preview='--echoes' in sys.argv
        parallax='--parallax' in sys.argv
        final_preview='--confrontation' in sys.argv
        reveal_preview='--reveal' in sys.argv
        if reveal_preview or final_preview or parallax or echo_preview or '--fracture' in sys.argv:
            manual=False
            elapsed=END
            clock=END%8
            angle,pitch,distance=camera(END)
            def pixels():
                return glReadPixels(0,0,960,540,GL_RGB,GL_UNSIGNED_BYTE)
            stage_draw()
            before=pixels()
            draw()
            delta=np.abs(np.frombuffer(before,'u1').astype(int)-np.frombuffer(pixels(),'u1'))
            print('origin',glass.origin*540,'max error',delta.max(),'mean',delta.mean())
            assert delta.max()<=1
            frames=[]
            sheet=Image.new('RGB',(880,744))
            keys=[0,6,15,23,35,51]
            output='echoes' if echo_preview else 'fracture'
            if echo_preview:keys=[61,91,99,128,164,188]
            indices=range(20,197) if echo_preview else range(-34,64)
            if parallax:
                output='parallax'
                keys=[222,242,250,262,277,301]
                indices=range(171,314)
                counts=[]
                for tick in range(100,271,5):
                    glClearColor(0,0,0,1)
                    glClear(GL_COLOR_BUFFER_BIT)
                    relics.render(tick/50,glass,True)
                    counts.append(np.count_nonzero(np.frombuffer(pixels(),'u1')[::3]))
                print('gem pixels',counts[::5])
                assert counts[0]==0 and counts[-1]>5000
                if '--sheet' in sys.argv:indices=keys
            if reveal_preview:
                output='reveal'
                keys=[-284,-144,-83,-69,-32,7]
                indices=[*keys[:2],*range(-109,34)]
            if final_preview:
                output='confrontation'
                keys=[365,391,410,440,442,456]
                indices=keys if '--sheet' in sys.argv else range(283,479)
            if '--sheet' in sys.argv:indices=keys
            for i in indices:
                elapsed=END+i/20
                clock=(elapsed if elapsed>=CROSS else min(elapsed,END))%8
                angle,pitch,distance=camera(elapsed)
                draw()
                im=Image.frombytes('RGB',(960,540),pixels()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                if reveal_preview and i==-83:im.save(OUT/"first_signal.png")
                if i in keys:
                    k=keys.index(i)
                    sheet.paste(im.resize((440,248)),(440*(k%2),248*(k//2)))
                if not reveal_preview or i>=-109:
                    frames.append(im.resize((768,432)))
            sheet.save(OUT/(output+'.png'))
            if final_preview:
                elapsed=DECK-.0001
                clock=elapsed%8
                angle,pitch,distance=camera(elapsed)
                draw()
                last_gem=np.frombuffer(pixels(),'u1').astype(int)
                elapsed=DECK
                clock=elapsed%8
                angle,pitch,distance=camera(elapsed)
                draw()
                diff=np.abs(last_gem-np.frombuffer(pixels(),'u1'))
                print('deck handoff mean',diff.mean(),'max',diff.max())
                elapsed=FINISH
                clock=elapsed%8
                angle,pitch,distance=camera(elapsed)
                mouse(win,0,g.PRESS,0)
                x,y=drag[:2]
                for dx in (0,410,-580,0):
                    move(win,x+dx,y-60)
                    shot('angle'+str(dx))
                mouse(win,0,g.RELEASE,0)
                key(win,49,0,g.PRESS,0)
                shot('arm')
            if '--sheet' in sys.argv:return
            frames[0].save(OUT/(output+'.gif'),save_all=True,append_images=frames[1:],duration=50,loop=0)
            if parallax:
                mouse(win,0,g.PRESS,0)
                start=drag[0]
                # Revisit identical camera times on either side of the impact.
                positions=[start+(END+DURATION+t-drag[1])*g.get_window_size(win)[0]/8
                           for t in (1.55,2.24,2.25,2.26,2.65,3.52,4.38,5.29)]
                forward={}
                for x in positions+positions[::-1]:
                    move(win,x,0)
                    draw()
                    frame=pixels()
                    if x in forward:assert forward[x]==frame
                    forward[x]=frame
                print('drag round trip:',len(forward),'matching frames')
                move(win,start-800,0)
                assert abs(elapsed-END-DURATION)<1e-5
                draw()
                move(win,start+800,0)
                assert elapsed==CROSS
                mouse(win,0,g.RELEASE,0)
                key(win,g.KEY_P,0,g.PRESS,0)
                assert playing and not manual
            mouse(win,0,g.PRESS,0)
            draw()
            assert manual and glass.size is None
            key(win,g.KEY_R,0,g.PRESS,0)
            assert playing and elapsed==0
            return
        if '--film' in sys.argv:
            manual=False
            playing=True
            frames=[]
            for i in range(round(END*12)+1):
                elapsed=i/12
                clock=(elapsed if elapsed>=CROSS else min(elapsed,END))%8
                angle,pitch,distance=camera(elapsed)
                if i in (14,57,78,118,161,207,257,277):shot('beat'+str(i))
                if elapsed<18.4:assert not draw(1)[:,:,0].any(),elapsed
                draw()
                frames.append(Image.frombytes('RGB',(960,540),glReadPixels(0,0,960,540,GL_RGB,GL_UNSIGNED_BYTE)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((640,360)))
            key(win,g.KEY_R,0,g.PRESS,0)
            assert playing and elapsed==0
            key(win,g.KEY_SPACE,0,g.PRESS,0)
            assert not playing and not manual
            key(win,g.KEY_SPACE,0,g.PRESS,0)
            assert playing
            mouse(win,0,g.PRESS,0)
            assert manual and not playing
            frames[0].save(OUT/'encounter.gif',save_all=True,append_images=frames[1:],duration=[80,80,90]*(len(frames)//3+1),loop=0)
            return
        for k in presets:
            key(win,k,0,1,0)
            shot(chr(k))
        for angle,pitch,distance,name in [(0,-6,3.7,'arch'),(23,23,4.6,'deck'),(18,28,4.6,'deck2')]:
            shot(name)
        key(win,52,0,1,0)
        from .verify import sweep
        def inspect(a,save):
            nonlocal angle
            angle=a
            if save:shot(save)
            return draw(1),draw(2)
        for i in range(48):
            clock=i/6
            assert not draw(1)[:,:,0].any(),i
        clock=0
        inspect(-2,'orbit08')
        sweep(inspect,OUT)
        for angle,name in [(70,'braid'),(-58,'fringe'),(-118,'ear'),(157,'bang')]:
            distance=3.61 if name=="braid" else 1.62
            lift=.228 if name in ("ear","bang") else 0.
            if lift:distance=.93
            frames=[]
            for i in range(96):
                clock=i/12
                draw()
                frames.append(Image.frombytes('RGB',(960,540),glReadPixels(0,0,960,540,GL_RGB,GL_UNSIGNED_BYTE)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).crop((220,0,740,540)))
            frames[0].save(OUT/(name+'.gif'),save_all=True,append_images=frames[1:],duration=[80,80,90]*(len(frames)//3+1),loop=0)
        lift=0.
        clock=0
        # Replay the actual drag handler from the hidden preset and back.
        key(win,52,0,1,0)
        drag=(480,270,angle,pitch)
        for x in (480,420,360,420,480):
            move(win,x,270)
            print("drag",x,round(angle,2),int((draw(1)[:,:,0]==255).sum()))
        drag=None
        assert angle==-3.25 and not draw(1)[:,:,0].any()
        return
    last=g.get_time()
    while not g.window_should_close(win):
        now=g.get_time()
        dt=min(now-last,.1)
        if playing:
            elapsed=min(FINISH,elapsed+dt)
            angle,pitch,distance=camera(elapsed)
            if elapsed>=FINISH:playing=False
        last=now
        if manual or elapsed>=FINISH:
            clock=(clock+dt)%8
        else:clock=(elapsed if elapsed>=CROSS else min(elapsed,END))%8
        draw()
        g.swap_buffers(win)
        g.wait_events_timeout(.012)

if __name__=='__main__':
    preview='--preview' in sys.argv
    if not g.init():raise RuntimeError('GLFW')
    try:
        g.window_hint(g.VISIBLE,not preview)
        g.window_hint(g.CONTEXT_VERSION_MAJOR,3)
        g.window_hint(g.CONTEXT_VERSION_MINOR,3)
        g.window_hint(g.SAMPLES,0 if preview and '--msaa' not in sys.argv else 4)
        win=g.create_window(960 if preview else 1280,540 if preview else 720,'PARALLAX   /   THE PROMISE      1 Vi    2 Jinx    3 Stage    4 Axis    |    Drag + Wheel   Space Pause   R Replay   P Parallax   C Confrontation',None,None)
        if not win:raise RuntimeError('OpenGL 3.3')
        g.make_context_current(win)
        run(win,preview)
    finally:g.terminate()







