"""PARALLAX / one window, four live scenes and a reversible clock."""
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
from copy import copy
from parallax.choice import main as tea
from parallax.promise.encounter import signature,camera,ease,END,DECK,FINISH
from parallax.trilogy.notebook_art import page
from parallax.trilogy import lettering as letters
INTRO=9.
START=(INTRO,INTRO+17.,INTRO+39.5)
LENGTH=(11.,16.,FINISH)
MATCH=START[-1]+FINISH-.40
GATE=MATCH+7.5
CODA=GATE+18.

TOTAL=CODA+12.
TITLES=('I    UNHEARD','II    HELP','III    THE PROMISE','PARALLAX','IV    THE CHOICE')
OUT=ROOT/'output'/'18_choice'

def segment(t):
    if t<INTRO:return -1,t,0.
    if t>=CODA:return 3,t-CODA,0.
    if t>=MATCH:return 4,t-MATCH,0.
    i=2 if t>=START[2] else 1 if t>=START[1] else 0
    local=t-START[i]
    return i,min(local,LENGTH[i]),0 if i==2 else max(0.,(local-LENGTH[i])/(START[i+1]-START[i]-LENGTH[i]))

def shot(i,t):
    if i==-1:return letters.orbit(t,False)
    if i==3:return letters.orbit(t,True)
    if i==4:return 0.
    if i==0:return room.route(t)
    if i==1:return 90*(ease((t-4)/4.5)-ease((t-11.75)/3.35))
    return np.array(camera(t),float)

def view_scope(seconds):
    i,t,_=segment(seconds)
    # A platform camera and an orbit around memory shards use different units.
    if i==2:return (i,0 if t<END else 1 if t<DECK else 2)
    return (i,0)

class Transport:
    def __init__(self,win):
        self.win=win
        self.waiting=False
        self.choice=tea.Passage()
        self.route=-1
        self.paths={}
        self.angle_offset=0.
        self.t=0.
        self.play=True
        self.drag=None
        self.override=None
        self.fracture_view=None
        self.rail=None
        self.walking=False
        self.join=None
        self.room_walls=room.build(room.OPEN)[1]
        self.hud=True
        self.found=False
        self.ink=0.
    def ending(self,elapsed):
        # Fixed-step snapshots keep gait, gaze and hair reversible on seek.
        if self.route not in self.paths:
            state=tea.Passage()
            state.angle=26*self.route
            while not state.side:state.update(1/60,forward=1)
            self.paths[self.route]=[state]
        path=self.paths[self.route]
        k=round(elapsed*60)
        while len(path)<=k:
            state=copy(path[-1])
            state.update(1/60)
            path.append(state)
        return path[k]

    def advance(self,dt,forward=0):
        if not self.play:return
        if self.waiting:
            self.choice.update(dt,forward=forward)
            if self.choice.side:
                self.route=self.choice.side
                self.paths[self.route]=[copy(self.choice)]
                self.waiting=False
                self.t=GATE+1e-6
                self.drag=None
            return
        if self.t<=GATE and self.t+dt>=GATE:
            self.t=GATE
            self.waiting=True
            self.choice=tea.Passage()
            self.choice.clock=GATE-MATCH
            self.drag=None
            self.angle_offset=0.
            self.override=None
            return
        if (segment(self.t)[0]==0 and not self.walking and self.override is not None
                and self.rail is None and self.join is None):
            self.resume_walk()
        before=view_scope(self.t)
        self.t=min(TOTAL,self.t+dt)
        self.change_view(before,True)
        if self.t>=TOTAL:self.play=False

    def set_rail(self,at,tilt=0.):
        # Keep a separate camera clock so dragging never scrubs the door.
        at=float(np.clip(at,2.,9.))
        goal=2. if at>=8.98 else 9.
        start=self.t
        duration=min(abs(goal-at),max(.25,START[0]+10.3-start))
        self.join=None
        self.rail=(start,at,goal,duration,tilt)
        self.override=self.rail_pose()

    def rail_time(self):
        if self.rail is None:return float(np.clip(self.t-START[0],2,9))
        start,at,goal,duration,_=self.rail
        return at+(goal-at)*min(1.,max(0.,(self.t-start)/duration))

    def rail_pose(self):
        pose=room.route(self.rail_time())
        start,_,_,duration,tilt=self.rail
        pose[3]+=tilt*(1.-ease((self.t-start)/duration))
        return pose

    def resume_walk(self):
        # Find a clear approach to the next part of the camera path.
        pose=self.override.copy()
        def clear(a,b):
            count=max(2,int(np.linalg.norm(b-a)/.045)+2)
            return all(room.free(x,z,self.room_walls) for x,z in np.linspace(a,b,count))
        samples=np.arange(2.,9.01,.25)
        points=np.array([room.route(t)[:2] for t in samples])
        near=np.argmin(np.linalg.norm(points-pose[:2],axis=1))
        preferred=min(near+4,len(points)-1)
        if near>=len(points)-3:preferred=near-4
        start=pose[:2]
        path=[start]
        # Doorway and table corners are useful detours from off-route positions.
        corners=[np.array(pt) for pt in [(0,4.95),(0,2.42),(-1.55,.88),
                 (1.55,.88),(1.55,-.93),(-1.55,-.93),(3.3,-2.9),(-4.35,-2.9)]]
        queue=[path]
        order=np.argsort(abs(np.arange(len(points))-preferred))
        for path in queue:
            target=next((k for k in order if clear(path[-1],points[k])),None)
            if target is not None:break
            for k in range(len(corners)-1,-1,-1):
                corner=corners[k]
                if clear(path[-1],corner):
                    queue.append(path+[corner])
                    corners.pop(k)
        else:
            # An opening door can temporarily cover the starting point.
            return
        path=np.array(path+[points[target]])
        lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        dest=room.route(samples[target])
        pose[2]=dest[2]+(pose[2]-dest[2]+np.pi)%(2*np.pi)-np.pi
        duration=max(.45,lengths[-1]/1.65,abs(dest[2]-pose[2])*.5)
        self.join=(self.t,duration,pose,dest,path,lengths,samples[target])

    def walk(self,dt,forward,right):
        i,t,p=segment(self.t)
        self.walking=i==0 and not p and not self.drag and bool(forward or right)
        if not self.walking:return
        pose=self.pose(i,t).copy()
        c,s=np.cos(pose[2]),np.sin(pose[2])
        step=np.array([right*c-forward*s,-forward*c-right*s])
        step*=1.65*dt/np.linalg.norm(step)
        walls=self.room_walls if t>=1.25 else room.build(room.OPEN*t/1.25)[1]
        for axis in (0,1):
            trial=pose.copy()
            trial[axis]+=step[axis]
            if room.free(*trial[:2],walls):pose=trial
        self.rail=self.join=None
        self.override=pose

    def change_view(self,before,keep):
        after=view_scope(self.t)
        if not keep or after!=before:
            self.fracture_view=self.override if keep and before==(2,0) and after==(2,1) else None
            self.override=None
            self.rail=self.join=None
            self.walking=False
        elif self.join is not None:
            start,duration,pose,dest,path,lengths,at=self.join
            if self.t>=start+duration:
                self.set_rail(at)
            else:
                u=ease((self.t-start)/duration)
                self.override=pose+(dest-pose)*u
                for axis in (0,1):
                    self.override[axis]=np.interp(u*lengths[-1],lengths,path[:,axis])
        elif self.rail is not None:
            self.override=self.rail_pose()

    def seek(self,t,keep=False):
        self.waiting=False
        self.angle_offset=0.
        old=view_scope(self.t)
        self.t=float(np.clip(t,0,TOTAL))
        self.change_view(old,keep and old[0] not in (-1,3))
        self.found=False
        self.ink=0.
        self.play=False
    def pose(self,i,t):
        if self.override is not None:return self.override
        if i==2 and END<=t<DECK:return 0.
        return shot(i,t)
    def key(self,w,k,scan,action,mods):
        if not action:return
        if k==g.KEY_ESCAPE:g.set_window_should_close(w,True)
        if self.waiting and k in (g.KEY_1,g.KEY_2,g.KEY_3,g.KEY_LEFT,g.KEY_RIGHT,g.KEY_A,g.KEY_D):
            if action==g.PRESS and not self.choice.distance:
                self.choice=tea.Passage()
                self.choice.aim=26 if k in (g.KEY_1,g.KEY_LEFT,g.KEY_A) else 0 if k==g.KEY_2 else -26
                self.play=True
            return
        if k in (g.KEY_LEFT,g.KEY_RIGHT):
            self.seek(self.t+(.1 if k==g.KEY_RIGHT else -.1),True)
        if action!=g.PRESS:return
        self.drag=None
        if k==g.KEY_0:
            if segment(self.t)[0] in (0,1,2):
                self.override=self.fracture_view=self.rail=self.join=None
            else:self.seek(self.t)
        if k==g.KEY_H:self.hud=not self.hud
        if k==g.KEY_SPACE:
            if self.t>=TOTAL:self.seek(0.)
            self.play=not self.play
            self.angle_offset=0.
            if self.play and segment(self.t)[0] not in (0,1,2):
                self.override=None
                self.found=False
                self.ink=0.
        if k in (g.KEY_R,g.KEY_HOME,g.KEY_END):
            self.seek(TOTAL if k==g.KEY_END else 0.)
            self.play=k==g.KEY_R
        if g.KEY_F1<=k<=g.KEY_F3:
            self.seek(START[k-g.KEY_F1])
            self.play=True
        if k==g.KEY_F4:
            self.seek(MATCH)
            self.play=True
        if k in (g.KEY_C,g.KEY_P):
            self.seek(START[2]+(promise.CROSS-1.45 if k==g.KEY_C else END+promise.DURATION-1.5))
            self.play=True
        i,t,_=segment(self.t)
        if i in (-1,3):return
        if i==4 and g.KEY_1<=k<=g.KEY_3:
            if self.t<=GATE:
                self.seek(GATE)
                self.play=True
                self.advance(0.)
                self.choice.aim=(26,0,-26)[k-g.KEY_1]
            else:
                self.play=False
                self.angle_offset=(50,0,-50)[k-g.KEY_1]
            return
        if g.KEY_1<=k<=g.KEY_3:
            self.play=False
            j=k-g.KEY_1
            if i==0:self.set_rail((2.,6.,9.)[j])
            elif i==1:self.override=j*45.
            elif t>=DECK:self.override=np.array([(151,7,4.4),(90,12,6.8),(40,9,5.8)][j],float)
            elif t<END:self.override=np.array([(154,4,2.18),(80,28,12),(-16,4,2.18)][j],float)
            else:self.override=(-.38,0.,.38)[j]
    def down(self,x,y):
        i,t,_=segment(self.t)
        if i==4 and abs(self.t-GATE)<1e-7 and not self.waiting:
            self.play=True
            self.advance(0.)
        if self.waiting and not (self.hud and y<60):
            self.drag=('choose',x)
            self.play=True
            return
        self.play=False
        if self.hud and y<60:
            self.drag=('seek',)
            self.move(x,y)
        elif i==0 and (self.override is None or self.rail is not None):
            self.drag=('rail',x,y,self.rail_time(),self.pose(i,t)[3])
        elif i==4:self.drag=('tea',x,self.angle_offset)
        elif i==-1 or (i==3 and t>=6.8):self.drag=('glass',x,self.pose(i,t),i==3)
        elif i==3:self.play=True;return
        elif i==2 and END<=t<DECK:self.drag=('memory',x,self.pose(i,t))
        else:self.drag=('orbit',x,y,i,self.pose(i,t))
    def move(self,x,y):
        if not self.drag:return
        if self.drag[0]=='seek':
            target=(x-.05)*TOTAL/.90
            self.seek(GATE if abs(target-GATE)<.45 else target,True)
        elif self.drag[0]=='rail':
            _,a,b,at,pitch=self.drag
            tilt=pitch-room.route(at)[3]+(y-b)*.002
            self.set_rail(at+12*(x-a),float(np.clip(tilt,-.8,.8)))
        elif self.drag[0]=='choose':
            self.choice.drag((x-self.drag[1])*1280,0)
            self.drag=('choose',x)
        elif self.drag[0]=='tea':
            self.angle_offset=self.drag[2]+(x-self.drag[1])*185
        elif self.drag[0]=='glass':
            _,start,a,outro=self.drag
            angle=float(np.clip(a+(x-start)*.85,-1.1,1.1))
            self.found=outro and abs(angle)<(.018 if self.found else .009)
            self.override=0. if self.found else angle
            if not self.found:self.ink=0.
        elif self.drag[0]=='memory':
            _,a,b=self.drag
            self.override=float(np.clip(b+1.6*(x-a),-.58,.58))
        else:
            _,a,b,i,p=self.drag
            dx,dy=x-a,b-y
            if i==0:
                self.join=None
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
        if self.waiting:return
        if i==2 and (t<END or t>=DECK):
            self.play=False
            self.override=self.pose(i,t).copy()
            self.override[2]=np.clip(self.override[2]*1.12**(-y),(.94 if t<END else 1.35),13)
        else:self.seek(self.t+y*.25,True)

def run(win,preview):
    player=Transport(win)
    book=letters.Letters()
    def size():
        w,h=g.get_framebuffer_size(win)
        return w,max(0,h-58) if player.hud else h
    renderers=[m.run(win,False,embedded=size) for m in (room,help_scene,promise)]
    tea.setup(win)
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
    glUniform1i(glGetUniformLocation(bridge,'nameInk'),8)
    glActiveTexture(GL_TEXTURE8)
    glBindTexture(GL_TEXTURE_2D,glGenTextures(1))
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,800,240,0,GL_RGBA,GL_UNSIGNED_BYTE,signature().tobytes())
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
        note=TITLES[i] if i>=0 else 'PARALLAX'
        if i==3 and t>=6.8:note+='     /     '+('ALIGNED' if player.found else 'DRAG TO ALIGN')
        if player.t==GATE and not player.waiting:note+="    /    SPACE   CHOOSE"
        if player.waiting:note+="    /    "+("W   APPROACH" if player.choice.lock else "DRAG   +   HOLD")
        if p:note+='     /     '+TITLES[i+1]
        elif i==1:
            a=player.pose(i,t)
            note+='     /     '+('POWDER' if a<22 else 'VI' if a>68 else 'PARALLAX')
        d.text((w*.05,6),note,font=font,fill='#f4d6a8')
        custom=i in (0,1,2) and player.override is not None
        action='PAUSE' if player.play else 'RESUME HERE' if custom else 'PLAY'
        guide='1 / 2 / 3  VIEW'
        if i in (0,1,2):guide=('0  AUTO CAMERA' if custom else 'DRAG  LOOK')+'     '+guide
        if i==0:
            guide=('DRAG  LOOK' if custom and player.rail is None else 'DRAG  MOVE')+'    WASD  WALK    1/2/3  VIEW    0  AUTO'
        if i==3:guide='R  REPLAY'
        right=f'{guide}      SPACE  {action}      {player.t:05.1f} / {TOTAL:.1f} s'
        if d.textlength(note+right,font=font)+20>w*.9:right=f'SPACE  {action}'
        if d.textlength(note+right,font=font)+12<w*.9:
            d.text((w*.95,6),right,font=font,anchor='rt',fill='#bed7ed')
        at=lambda s:round(w*(.05+.9*s/TOTAL))
        d.line((at(0),38,at(TOTAL),38),'#435368',3)
        d.line((at(0),38,at(player.t),38),'#74c9ee',3)
        for s in (*START,MATCH,GATE,CODA):d.line((at(s),32,at(s),44),'#efb57e',2)
        x=at(player.t)
        d.ellipse((x-5,33,x+5,43),'white')
        glUseProgram(0)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glWindowPos2i(0,0)
        glDrawPixels(w,58,GL_RGBA,GL_UNSIGNED_BYTE,im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
        glDisable(GL_BLEND)
    hint_fonts={}
    def replay_hint(w,h,t):
        # Leave the title and the hidden promise unobstructed.
        alpha=round(230*ease((t-8.25)/.85))
        if not alpha:return
        lines=('Drag the timeline back to revisit a scene.',
               'Drag the scene or press 1 / 2 / 3 for another view.   Space continues from there.')
        size_px=max(8,min(16,int(w/45)))
        if size_px not in hint_fonts:hint_fonts[size_px]=ImageFont.truetype(font.path,size_px)
        f=hint_fonts[size_px]
        panel=Image.new('RGBA',(w,60))
        d=ImageDraw.Draw(panel)
        for j,line in enumerate(lines):
            d.text((w/2,15+25*j),line,font=f,anchor='mm',fill=(*((247,214,169) if not j else (191,216,237)),alpha),
                   stroke_width=1,stroke_fill=(3,8,18,alpha))
        glUseProgram(0)
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glWindowPos2i(0,58+int(h*.065))
        glDrawPixels(w,60,GL_RGBA,GL_UNSIGNED_BYTE,panel.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
        glDisable(GL_BLEND)

    def draw():
        w,h=size()
        if w*h==0:return
        i,t,p=segment(player.t)
        chapter=i
        pose=player.pose(i,t)
        if i==-1:i=0
        ribs=None
        match=chapter==4 and t<4.
        if chapter==3:i=4
        if not (chapter==-1 and t<=7.45 or chapter==3 and t>=8.1):
            for j in range(2 if p or match else 1):
                glViewport(0,0,w,h)
                local=0. if j else t
                if chapter==-1:renderers[0](0.,shot(0,0.))
                elif match and not j:renderers[2](FINISH-.4,camera(FINISH-.4))
                elif i==4:
                    if player.waiting:state=player.choice
                    elif player.t<=GATE:
                        state=tea.Passage()
                        state.clock=t
                    else:state=player.ending(min(player.t,CODA)-GATE)
                    arrival=1-ease((t-3.55)/3.95) if chapter==4 else 0.
                    ribs=tea.draw(state.angle+player.angle_offset,state.height,state.clock,state,
                                  size=(w,h),arrival=arrival,outro=t if chapter==3 else 0.,hint=player.waiting)
                elif i==2 and END<=local<DECK:
                    renderers[2](local,player.fracture_view,pose)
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
            glUniform1f(glGetUniformLocation(bridge,'matchTime'),t if match else -1.)
            if p:
                glActiveTexture(GL_TEXTURE7)
                glBindTexture(GL_TEXTURE_2D,pages[i])
                glActiveTexture(GL_TEXTURE0)
            glDrawArrays(GL_TRIANGLE_STRIP,0,4)
        if chapter==-1 or (chapter==3 and t>=2.55):
            glViewport(0,58 if player.hud else 0,w,h)
            book.draw(t,chapter==3,pose if np.isscalar(pose) else .57,player.ink,w/h,ribs)
        if player.hud:
            glViewport(0,0,w,h+58)
            hud(w,h,chapter,t,p)
            if chapter==3:replay_hint(w,h,t)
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
        # A resume may change the HUD label, never the scene under it.
        for sec in (10.4,30.,59.,73.25,76.5,87.,92.5):
            player.seek(sec)
            key(g.KEY_SPACE)
            player.down(.45,225)
            player.move(.59,215)
            player.drag=None
            assert not player.play and player.t==sec
            view=copy(player.override)
            before=np.asarray(frame())[:-58]
            key(g.KEY_SPACE)
            assert np.array_equal(before,np.asarray(frame())[:-58])
            player.advance(.27)
            assert player.t>sec
            if sec==10.4:assert not np.array_equal(view[:2],player.override[:2])
            else:assert np.array_equal(view,player.override)
            key(g.KEY_0)
            assert player.play and player.override is None
        player.seek(START[0]+3.)
        player.down(.18,220)
        player.move(.8,220)
        assert np.allclose(player.pose(0,3),room.MARKS[3])
        player.move(.05,220)
        assert np.allclose(player.pose(0,3),room.MARKS[0])
        player.drag=None
        key(g.KEY_2)
        key(g.KEY_SPACE)
        player.advance(3.1)
        assert np.allclose(player.pose(0,6.1),room.MARKS[3])
        key(g.KEY_1)
        for _ in range(45):player.walk(1/30,1,0)
        assert player.override[1]<4.1
        for _ in range(90):player.walk(1/30,1,0)
        assert player.override[1]>.72 and room.free(*player.override[:2],player.room_walls)
        player.walk(0,0,0)
        key(g.KEY_SPACE)
        for _ in range(30):
            player.advance(1/60)
            assert room.free(*player.override[:2],player.room_walls)
        assert player.override[1]>.85
        for f,r in [(1,0),(-1,0),(0,1),(0,-1),(1,1)]:
            player.seek(START[0]+3.4)
            key(g.KEY_SPACE)
            for _ in range(12):
                player.walk(1/60,f,r)
                player.advance(1/60)
            last=player.override.copy()
            player.walk(0,0,0)
            for k in range(30):
                player.advance(1/60)
                assert room.free(*player.override[:2],player.room_walls)
                if k==0:assert np.linalg.norm(last[:2]-player.override[:2])<.02
            assert np.linalg.norm(last[:2]-player.override[:2])>.05
        print('Room rail, free walk, key release, resume and collision OK')
        for boundary in (*START[1:],MATCH):
            player.seek(boundary-.1)
            key(g.KEY_3)
            key(g.KEY_SPACE)
            player.advance(.2)
            assert player.override is None
            frame()
        print('Manual resume and scene changes OK')
        # Compare exact scene pixels after crossing both chapter boundaries backwards.
        samples=[2.,4.5,8.7,11.,23.6,34.66,37.2,41.,45.8,52.,71.,80.,86.,92.,95.,MATCH+1.3,MATCH+3.8,GATE,GATE+7.,GATE+16.,CODA+4.,CODA+5.,TOTAL-2.]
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
        if '--tea' in sys.argv:
            player.seek(GATE)
            key(g.KEY_SPACE)
            player.advance(.01)
            key(g.KEY_1)
            for _ in range(90):player.advance(1/24)
            assert player.choice.lock==1
            key(g.KEY_3)
            for _ in range(90):player.advance(1/24)
            assert player.choice.lock==-1
            for side in (1,-1):
                key(g.KEY_F4)
                for _ in range(190):player.advance(1/24)
                assert player.waiting and player.t==GATE
                player.down(.5,200)
                player.move(.5+side*26/(1280*.105),200)
                player.drag=None
                for _ in range(60):player.advance(1/24)
                assert player.choice.lock==side
                for _ in range(32):player.advance(1/24,1)
                for _ in range(12):player.advance(1/24,-1)
                assert 0<player.choice.distance<.4
                for _ in range(66):player.advance(1/24,1)
                assert not player.waiting and player.route==side
                for _ in range(120):player.advance(1/24)
                at=player.t
                frozen=frame().tobytes()
                player.down(.5,200)
                player.move(.65,200)
                assert frame().tobytes()!=frozen
                player.seek(MATCH-1)
                frame()
                player.seek(at)
                key(g.KEY_SPACE)
                assert frame().tobytes()==frozen
                for _ in range(650):player.advance(1/24)
                assert player.t==TOTAL and not player.play
                player.down(.05+.9*(MATCH-1)/TOTAL,22)
                assert segment(player.t)[0]==2
                player.drag=None
            cuts=[MATCH+x for x in (0,.8,1.8,2.5,3.15,4.,5.,6.,7.,7.5)]
            cuts+=[GATE+x for x in (1.,4.,9.,13.,15.)]+[CODA+x for x in (1.,2.9,3.7,4.2,5.2,6.,7.,8.4,12.)]
            proof=Image.new('RGB',(1200,1122))
            for j,at in enumerate(cuts):
                player.seek(at)
                proof.paste(frame().resize((300,187)),(300*(j%4),187*(j//4)))
            proof.save(OUT/'choice.jpg',quality=94)
            print('Both paths OK',MATCH,GATE,CODA)
        if '--passage' in sys.argv:
            import cv2
            for side,name in [(1,'powder'),(-1,'jinx')]:
                player.seek(MATCH-2.)
                player.play=True
                fps=24
                writer=cv2.VideoWriter(str(OUT/(name+'.mp4')),cv2.VideoWriter_fourcc(*'mp4v'),fps,(960,598))
                assert writer.isOpened()
                step=0
                try:
                    for k in range(fps*50):
                        if player.waiting:
                            step+=1
                            if step==10:player.down(.5,200)
                            if 10<=step<=39:player.move(.5+side*26*ease((step-10)/29)/(1280*.105),200)
                            if step==40:player.drag=None
                        player.advance(1/fps,int(step>102))
                        writer.write(cv2.cvtColor(np.asarray(frame()),cv2.COLOR_RGB2BGR))
                        if player.t==TOTAL:break
                    assert player.route==side and player.t==TOTAL
                    player.down(.5,200)
                    for j in range(80):
                        player.move(.5-.08*ease((j-9)/34),200)
                        if player.found:player.ink=min(1.,player.ink+1.65/fps)
                        writer.write(cv2.cvtColor(np.asarray(frame()),cv2.COLOR_RGB2BGR))
                    assert player.found
                    player.drag=None
                finally:writer.release()
                print('Recorded',name,flush=True)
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
                player.seek(0.)
                player.play=True
                step=0
                for k in range(round((TOTAL+12)*fps)):
                    if player.waiting:
                        step+=1
                        if step==1:player.choice.aim=-26.
                    player.advance(1/fps,int(step>4*fps))
                    writer.write(cv2.cvtColor(np.asarray(frame()),cv2.COLOR_RGB2BGR))
                    if player.t>=TOTAL:break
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
        down=lambda *keys:int(any(g.get_key(win,k)==g.PRESS for k in keys))
        player.walk(min(.1,now-last),down(g.KEY_W)-down(g.KEY_S),down(g.KEY_D)-down(g.KEY_A))
        if player.play:
            player.advance(min(.1,now-last),down(g.KEY_W,g.KEY_UP)-down(g.KEY_S,g.KEY_DOWN))
        if player.found:player.ink=min(1.,player.ink+min(.1,now-last)*1.65)
        last=now
        draw()
        g.swap_buffers(win)
        if not player.play:g.wait_events_timeout(.012 if player.walking else .05)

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
        win=g.create_window(960 if preview else 1280,598 if preview else 778,'PARALLAX    /    F1   F2   F3   F4    Chapters     Drag   Orbit     1 / 2 / 3   Views     0   Auto     Space   Play/Pause     H   HUD      R   Replay',None,None)
        if not win:raise RuntimeError('OpenGL 3.3 compatibility context required')
        g.make_context_current(win)
        g.swap_interval(1)
        run(win,preview)
    finally:g.terminate()
