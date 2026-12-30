"""The Choice | fixed geometry, two calibrated sightlines."""
from pathlib import Path
import sys, time, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D=Path(__file__).resolve().parent
from .tea import set_table,hall,chandelier,flames
from . import seats
from .choice import Passage, Trial, Actor, caption, ease
import glfw as g
from OpenGL.GL import *
from OpenGL.GLU import gluLookAt,gluPerspective

V=np.array
ANGLE=26
R=7.
Y=1.32
def basis(a):
    t=math.radians(a)
    return V([math.cos(t),0,-math.sin(t)]),V([math.sin(t),0,math.cos(t)])
up=V([0.,1.,0.])
triangles=[]
ranges=[]
from OpenGL.GL.shaders import compileProgram,compileShader
def quad(a,b,c,d,color):
    for v in (a,b,c,a,c,d): triangles.append((*v,*color))
def box(p,u,v,w,color):
    for i,j,k,s in [(u,v,w,1),(w,v,u,.69),(u,w,v,1.22)]:
        for sign in (1,-1):
            q=p+k*sign
            quad(q-i-j,q+i-j,q+i+j,q-i+j,V(color)*s*(1 if sign>0 else .79))

def scene():
    global mantle,wing_start
    x,z=basis(0)
    def slab(p,w,h,d,c): box(V(p),x*w/2,up*h/2,z*d/2,V(c))
    slab([0,-.05,0],40,.09,40,[.067,.085,.12])
    for i in range(-12,13):
        slab([i,0,0],.009,.002,28,[.111,.136,.175])
        slab([0,0,i],28,.002,.009,[.111,.136,.175])
    for a in np.linspace(0,360,33)[:-1]:
        u,v=basis(a)
        box(-v*11+up*4.5,u*1.08,up*4.5,v*.1,[.093,.118,.16])
        box(-v*10.88+up*4.5,u*.035,up*4.5,v*.08,[.14,.17,.20])
    hall(quad,box,basis,up)
    ranges.append((0,0,len(triangles)))
    for side in (1,-1):
        start=len(triangles)
        seats.build(quad,box,*basis(side*ANGLE),side==1)
        ranges.append((side,start,len(triangles)-start))
    wing_start=len(triangles)
    mantle=seats.Mantle(quad,*basis(-ANGLE))
    # Mantle emits all left chains first. Preserve their identity past centre.
    half=mantle.size//2
    for side in (-1,1):
        ranges.append((5*side,wing_start+(half if side>0 else 0),half))
    table=len(triangles)
    set_table(quad,slab)
    chandelier(quad)
    body=archive['figure'].reshape(-1,3,6)
    normals=np.cross(body[:,1,:3]-body[:,0,:3],body[:,2,:3]-body[:,0,:3])
    normals/=np.linalg.norm(normals,axis=1,keepdims=True)+1e-9
    body[:,:,3:]=(body[:,:,3:]*.77+.065)*(.72+np.abs(normals@V([-.48,.72,.48]))*.56)[:,None,None]
    ranges.append((2,table,len(triangles)-table))
    ranges.append((3,len(triangles),body.size//6))
    return np.vstack([triangles,body.reshape(-1,6)]).astype('f4')

def smooth(x):
    t=min(1,max(0,x))
    return t*t*(3-2*t)
def shot(a,lift):
    x,z=basis(a)
    target=up*Y-lift*(z*1.14+up*.04)
    eye=target+R*(z*math.cos(lift*.96)+up*math.sin(lift*.96))
    return eye,target

def lighting(a,h):
    # Names lead the turn. Keep the broken supports dark until almost aligned.
    reveal=smooth((h-.09)/.66)
    for side in (1,-1):
        dist=abs(a-side*ANGLE)
        focus=smooth(1-dist/(9 if side==1 else 14))
        label=smooth(1-max(0,dist-17)/22)
        yield focus+(1-focus)*reveal,label+(1-label)*reveal

def table_depth():
    # Static orthographic shadow map below the chandelier, looking down -Y.
    tex=glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D,tex)
    for param in (GL_TEXTURE_MIN_FILTER,GL_TEXTURE_MAG_FILTER):
        glTexParameteri(GL_TEXTURE_2D,param,GL_NEAREST)
    glTexImage2D(GL_TEXTURE_2D,0,GL_DEPTH_COMPONENT24,1024,1024,0,GL_DEPTH_COMPONENT,GL_FLOAT,None)
    fb=glGenFramebuffers(1)
    glBindFramebuffer(GL_FRAMEBUFFER,fb)
    glFramebufferTexture2D(GL_FRAMEBUFFER,GL_DEPTH_ATTACHMENT,GL_TEXTURE_2D,tex,0)
    glDrawBuffer(GL_NONE);glReadBuffer(GL_NONE)
    assert glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE
    glViewport(0,0,1024,1024)
    glClear(GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_PROJECTION);glLoadIdentity()
    glOrtho(-1.16,1.16,-1.85,1.85,.02,2.2)
    glMatrixMode(GL_MODELVIEW);glLoadIdentity()
    gluLookAt(0,2.35,2.6,0,0,2.6,0,0,-1)
    for group,start,count in ranges:
        if group==2:glDrawArrays(GL_TRIANGLES,start,count)
    glBindFramebuffer(GL_FRAMEBUFFER,0)
    glDeleteFramebuffers(1,[fb])
    return tex

views={
    'overhead':((2.65,4.96,2.6),(0,.69,2.6),33),
    'banquet':((4.9,5.6,5.9),(0,1.32,1.68),39),
    'supper':((1.05,1.85,5.28),(0,.87,2.62),32),
    'toys':((-.475,1.19,1.98),(-.51,.864,1.15),37),
    'relic':((1.28,1.29,3.14),(.47,.78,2.35),30),
    'powder':((.25,1.84,.60),(-1.20,1.23,-2.47),45),
    'jinx':((-.31,1.68,.61),(1.20,1.29,-2.47),49)
}

def setup(window):
    global win,program,loc,archive,actor,buffer,shadow_tex
    win=window
    glBindVertexArray(0)
    glBindBuffer(GL_ARRAY_BUFFER,0)
    glActiveTexture(GL_TEXTURE0)
    prev=glGetIntegerv(GL_TEXTURE_BINDING_2D)
    glUseProgram(0)
    program=compileProgram(*[compileShader((D/name).read_text(encoding='utf8'),kind)
                             for name,kind in [('candle.vert',GL_VERTEX_SHADER),('candle.frag',GL_FRAGMENT_SHADER)]])
    loc={key:glGetUniformLocation(program,key) for key in ('levels','clock','part','feet','eyePos','outro')}
    archive=np.load(D.parents[1]/'assets/models/actor.npz')
    actor=Actor(archive)
    data=scene()
    glEnable(GL_DEPTH_TEST)
    buffer=np.ascontiguousarray(data[:,[3,4,5,0,1,2]])
    glInterleavedArrays(GL_C3F_V3F,0,buffer)
    shadow_tex=table_depth()
    glBindTexture(GL_TEXTURE_2D,int(prev))
    triangles.clear()

def draw(a,h,seconds=0,state=None,view=None,size=None,arrival=0.,outro=0.,hint=False):
    w,b=size or g.get_framebuffer_size(win)
    glBindVertexArray(0)
    glBindBuffer(GL_ARRAY_BUFFER,0)
    glInterleavedArrays(GL_C3F_V3F,0,buffer)
    glActiveTexture(GL_TEXTURE0)
    prev=glGetIntegerv(GL_TEXTURE_BINDING_2D)
    glBindTexture(GL_TEXTURE_2D,shadow_tex)
    glEnable(GL_DEPTH_TEST)
    glDisable(GL_BLEND)
    glDisable(GL_CULL_FACE)
    glDepthMask(GL_TRUE)
    if not w or not b:return
    glViewport(0,0,w,b)
    glClearColor(.067,.085,.12,1)
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_PROJECTION);glLoadIdentity()
    closing=ease((state.age-11.05)/2.35) if isinstance(state,Passage) else 0.
    gluPerspective(31+15*h+8*closing,w/b,.05,60)
    glMatrixMode(GL_MODELVIEW);glLoadIdentity()
    eye,target=shot(a,h)
    if state:
        if isinstance(state,Passage):
            # Deliberately drift off the calibrated ray, without moving any fragments.
            right,back=basis(a)
            eye+=state.follow*(up*1.95-back*1.98+right*1.65*state.lock)
            target+=state.follow*(-back*1.18+up*.09)
        else:
            eye+=state.follow*V([state.pos[0]*.62,1.1,-1.65])
            target+=state.follow*V([state.pos[0]*.60,-.15,-.85])
        # Compose the last shot around her seat, retaining a free horizontal orbit.
        dest=V([1.0,1.24,-2.04])
        distance=6.22
        if isinstance(state,Passage):
            dest[1]-=.03*state.sit
            detail=ease((state.age-5.8)/1.48)*(1-ease((state.age-7.51)/1.25))
            dest+=detail*V([.07,.39,.08])
            distance=5.18-.09*state.sit-2.46*detail-.47*closing
        eye=eye*(1-state.close)+(dest+distance*basis(a)[1]+up*.58)*state.close
        target=target*(1-state.close)+dest*state.close
        buffer[-len(actor.rest):,3:]=actor.pose(state)
    if arrival:
        # Look straight at the paint, then trace an arc above the table.
        z=basis(-26)[1]
        mark=-2.178*z+up*2.01
        eye=eye*(1-arrival)+(mark+z*2.46)*arrival+up*3.1*arrival*(1-arrival)
        target=target*(1-arrival)+mark*arrival
    if outro:
        eye+=(eye-target)*.24*ease(outro/3)
    if view:
        eye,target,fov=views[view]
        if view=='powder':
            eye=shot(26,0)[0]
            fov=20
        glMatrixMode(GL_PROJECTION);glLoadIdentity()
        gluPerspective(fov,w/b,.05,60)
        glMatrixMode(GL_MODELVIEW)
    gluLookAt(*eye,*target,*((-1,0,0) if view=='overhead' else up))
    glUseProgram(program)
    (warm,left),(cool,right)=lighting(a,h)
    if state and state.walk and not state.side:
        # Lead the player with light before the camera catches up.
        approach=ease(abs(state.pos[0])/.72)
        if state.pos[0]<0:warm=max(warm,.73*approach)
        else:cool=max(cool,.73*approach)
    if state and state.side:
        lit=ease((state.age-3)/1.2)
        warm+=lit*(1-warm)
        cool+=lit*(1-cool)
        left+=lit*(1-left)
        right+=lit*(1-right)
        warm*=1-.87*state.close
        left*=1-.87*state.close
        flash=.32*np.sin(np.pi*min(1,state.age/1.45))
        if state.side==1:warm+=flash
        else:cool+=flash
    if view:warm=left=cool=right=1
    cool+=arrival*(1-cool)
    right+=arrival*(1-right)
    glUniform1f(loc['outro'],outro)
    glUniform3f(loc['eyePos'],*eye)
    glUniform2f(loc['feet'],*(state.pos if state else (0,0)))
    glUniform4f(loc['levels'],warm,cool,left,right)
    glUniform1f(loc['clock'],seconds)
    growth=state.age-11.05 if isinstance(state,Passage) else -1
    if growth>0:
        buffer[wing_start:wing_start+mantle.size,3:]=mantle.pose(growth)
    for group,start,count in ranges:
        if abs(group)==5 and growth<=0:continue
        if (view=="powder" and group==-1) or (view=="jinx" and group==1):continue
        if view and (group==3 or (view in ('powder','jinx') and group==2)):
            continue
        glUniform1i(loc['part'],group)
        glDrawArrays(GL_TRIANGLES,start,count)
    # View-facing candle halos, occluded by scene depth.
    glUniform1i(loc['part'],4)
    glEnable(GL_BLEND)
    glBlendFunc(GL_ONE,GL_ONE)
    glDepthMask(GL_FALSE)
    glBegin(GL_QUADS)
    for pos in ([] if view in ('powder','jinx') else flames):
        for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
            glTexCoord2f(u,v)
            glVertex3f(*pos)
    glEnd()
    glDepthMask(GL_TRUE)
    glDisable(GL_BLEND)
    glUseProgram(0)
    glBindTexture(GL_TEXTURE_2D,int(prev))
    if state and not view and (not size or hint):
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glWindowPos2i((w-800)//2,8)
        glDrawPixels(800,78,GL_RGBA,GL_UNSIGNED_BYTE,caption(state))
        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)
    if not size and not test:g.swap_buffers(win)
    if outro:
        # Project a facet from each articulated rib into the title's clip space.
        ribs=buffer[wing_start:wing_start+mantle.size,3:].reshape(26,7,-1,3)
        tiles=ribs[:,[4,5,6]][:,:,[192,216,290]].reshape(-1,3)
        clip=np.c_[tiles,np.ones(len(tiles))]@glGetDoublev(GL_MODELVIEW_MATRIX)@glGetDoublev(GL_PROJECTION_MATRIX)
        return (clip[:,:2]/clip[:,3:]).reshape(-1,3,2)

def preview():
    out=D.parents[1]/'output/choice'/'choice';out.mkdir(parents=True,exist_ok=True)
    import cv2,os
    os.chdir(D)
    w,b=g.get_framebuffer_size(win)
    if '--gallery' in sys.argv:
        for view in views:
            draw(0,0,view=view)
            pix=glReadPixels(0,0,w,b,GL_RGB,GL_UNSIGNED_BYTE)
            Image.frombytes('RGB',(w,b),pix).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(D.parents[1]/'output/choice'/(view+'.png'))
        return
    linked='--linked' in sys.argv
    if linked:
        out=D.parents[1]/'output/choice'/'passage'
        out.mkdir(exist_ok=True)
    for walk in ((False,) if linked else (False,True)):
        for side in (1,-1):
            name=('walk' if walk else 'orbit')+('-powder' if side>0 else '-jinx')
            if linked:name=name.replace('orbit','passage')
            state=Passage() if linked else Trial(walk)
            movie=None
            if '--movie' in sys.argv:
                movie=cv2.VideoWriter(str((out/(name+'.mp4')).relative_to(D)),cv2.VideoWriter_fourcc(*'mp4v'),24,(w,b))
                assert movie.isOpened()
            captures=[0,1.6,3.6,6.5,8,10,11.7,13.7]
            if linked:captures=[0,3.95,5.4,6.6,9.4,12.45,15.2,15.6,16.65,18.8,19.1,19.95,20.8,21.9,22.3,22.6,22.8,23.1,23.6,23.8,24.0,24.2,24.4,25.8,26.5,27.2,27.9,28.6,29.3,30.5,32.5]
            for i in range(816 if linked else 336):
                t=i/24
                if walk:
                    state.update(1/24,-side if .5<t<1.93 else 0,int(t>.5))
                else:
                    if .5<t<=1.5:state.drag(side*26/(24*.105),0)
                    direction=0
                    if linked:
                        direction=int(4.25<=t<6.5 or t>=9.75)-int(6.95<=t<9.35)
                    state.update(1/24,forward=direction)
                if movie or (captures and t>=captures[0]):
                    draw(state.angle,state.height,t,state)
                    img=np.frombuffer(glReadPixels(0,0,w,b,GL_RGB,GL_UNSIGNED_BYTE),np.uint8).reshape(b,w,3)
                    frame=np.ascontiguousarray(img[::-1,:,::-1])
                    if movie:movie.write(frame)
                    if linked and captures and captures[0] in (23.6,23.8,24.0,24.2,24.4,25.8) and t>=captures[0]:
                        draw(state.angle+88,state.height,t,state)
                        pixels=glReadPixels(0,0,w,b,GL_RGB,GL_UNSIGNED_BYTE)
                        Image.frombytes('RGB',(w,b),pixels).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out/f'{name}-back-{captures[0]}.jpg',quality=95)
                    if captures and t>=captures[0]:
                        (out/f'{name}-{captures.pop(0)}.jpg').write_bytes(cv2.imencode('.jpg',frame)[1].tobytes())
            if linked:
                state.drag(435,0)
                state.update(1/24)
                draw(state.angle,state.height,t,state)
                pixels=glReadPixels(0,0,w,b,GL_RGB,GL_UNSIGNED_BYTE)
                Image.frombytes('RGB',(w,b),pixels).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out/f'{name}-side.png')
            if movie:movie.release()
            print(name,state.side,state.sit,state.pos,flush=True)
            assert state.side==side and state.sit==1

def run():
    state=Passage()
    prev=None
    def reset(index):
        nonlocal state,prev
        state=Passage() if index==0 else Trial(index==2)
        state.index=index
        prev=None
        mode='WALK   ·   WASD / Arrows' if state.walk else 'ORBIT   ·   Drag / 1 2 3'
        if not index:mode='PASSAGE    /    Drag, hold, then W / S'
        g.set_window_title(win,'PARALLAX    /    TEA     |     '+mode+'      G   Gallery      R   Restart')
    gallery=None
    def key(w,k,sc,action,mods):
        nonlocal gallery
        if action!=g.PRESS:return
        if k==g.KEY_G:
            cycle=[None,*views]
            gallery=cycle[(cycle.index(gallery)+1)%len(cycle)]
            return
        if k==g.KEY_ESCAPE:g.set_window_should_close(w,True)
        if gallery:return
        if k==g.KEY_R:reset(state.index)
        if not state.side and not state.walk:
            if k in (g.KEY_1,g.KEY_2,g.KEY_3):
                if isinstance(state,Passage) and state.lock:
                    if state.distance:return
                    a=state.angle
                    reset(0)
                    state.angle=a
                state.aim={g.KEY_1:26,g.KEY_2:0,g.KEY_3:-26}[k]
            if k==g.KEY_SPACE and state.index:state.height=float(state.height<.5);state.aim=None
    reset(2 if '--walk' in sys.argv else 1 if '--orbit' in sys.argv else 0)
    g.set_key_callback(win,key)
    last=time.monotonic();clock=0
    def down(a,b):return int(bool(g.get_key(win,a) or g.get_key(win,b)))
    while not g.window_should_close(win):
        g.poll_events();now=time.monotonic()
        dt=min(.08,now-last);last=now
        if not g.get_window_attrib(win,g.FOCUSED):
            prev=None;g.wait_events_timeout(.1);continue
        if gallery:
            draw(0,0,clock,view=gallery);prev=None;continue
        clock+=dt
        if g.get_mouse_button(win,0) and (not state.walk or state.side):
            pos=g.get_cursor_pos(win)
            if prev:state.drag(pos[0]-prev[0],(pos[1]-prev[1]) if state.height>.04 or abs(pos[1]-prev[1])>abs(pos[0]-prev[0]) else 0)
            prev=pos
        else:
            if prev and not state.side and abs(abs(state.angle)-26)<2.3:
                state.aim=math.copysign(26,state.angle)
            prev=None
        dx=down(g.KEY_D,g.KEY_RIGHT)-down(g.KEY_A,g.KEY_LEFT)
        forward=down(g.KEY_W,g.KEY_UP)-down(g.KEY_S,g.KEY_DOWN)
        state.update(dt,dx,forward)
        draw(state.angle,state.height,clock,state)


if __name__=='__main__':
    test='--preview' in sys.argv
    assert g.init()
    g.window_hint(g.VISIBLE,not test)
    g.window_hint(g.SAMPLES,4)
    win=g.create_window(1152,648,'PARALLAX   /   17   TEA      |      1 Powder    2 Center    3 Jinx    G Gallery    Drag Orbit    R Replay',None,None)
    assert win
    g.make_context_current(win);g.swap_interval(1)
    setup(win)
    preview() if test else run()
    g.terminate()
