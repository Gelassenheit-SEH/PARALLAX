"""Unheard • walk through the missing half of a sentence."""
from pathlib import Path
import sys, math, argparse, ctypes
import numpy as np
from PIL import Image
from .mesh import model
from .room import build, free

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
from parallax import projection as text
g,gl=text.g,text.gl
OPEN=math.radians(68)
# x, z, horizontal turn, elevation, vertical field of view
MARKS=np.array([[0,6.45,0,-.045,41],[0,2.96,0,-.085,60],[1.96,1.96,math.pi/4,-.08,59],
                [3.55,0,math.pi/2,0,42],
                [.31,4.64,1.21,-.55,68],[-1.28,1.13,.30,-.29,46],
                [1.68,.78,-.015,-.31,57]],float)

def route(t):
    times=[0,2,4,6,9,11]
    poses=MARKS[[0,0,1,2,3,3]]
    i=min(np.searchsorted(times,t,side='right')-1,4)
    u=np.clip((t-times[i])/(times[i+1]-times[i]),0,1)
    return poses[i]+(poses[i+1]-poses[i])*u*u*(3-2*u)

def camera(pose,aspect):
    x,z,a,b,fov=pose
    eye=np.array([x,1.68,z])
    right=np.array([math.cos(a),0,-math.sin(a)])
    back=np.array([math.sin(a)*math.cos(b),-math.sin(b),math.cos(a)*math.cos(b)])
    view=np.eye(4)
    view[:3,:3]=[right,np.cross(back,right),back]
    view[:3,3]=-view[:3,:3]@eye
    f=1/math.tan(math.radians(fov)/2)
    near,far=.045,32
    proj=np.array([[f/aspect,0,0,0],[0,f,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]])
    return eye,(proj@view).astype('f4')

def run(win,preview,embedded=None):
    frame_size=embedded or (lambda:g.get_framebuffer_size(win))
    program=text.compileProgram(*[text.compileShader((HERE/name).read_text(),kind)
        for name,kind in [('room.vert',gl.GL_VERTEX_SHADER),('room.frag',gl.GL_FRAGMENT_SHADER)]])
    gl.glUseProgram(program)
    gl.glEnable(gl.GL_DEPTH_TEST)
    actors=model()
    meshvao=gl.glGenVertexArrays(1)
    gl.glBindVertexArray(meshvao)
    gl.glBindBuffer(gl.GL_ARRAY_BUFFER,gl.glGenBuffers(1))
    gl.glBufferData(gl.GL_ARRAY_BUFFER,actors.nbytes,actors,gl.GL_STATIC_DRAW)
    for slot,offset in [(0,0),(4,12),(5,24)]:
        gl.glEnableVertexAttribArray(slot)
        gl.glVertexAttribPointer(slot,3,gl.GL_FLOAT,False,36,ctypes.c_void_p(offset))
    meshmode=gl.glGetUniformLocation(program,"mesh")
    loc={k:gl.glGetUniformLocation(program,k) for k in ('eye','vp','words','clock','doorOpen','powderShift')}
    _,centers=text.sculpture()
    letters=np.zeros((len(centers),10),'f4')
    letters[:,:3]=centers*.0078+[0,1.84,0]
    letters[:,3:6]=.008
    vao=text.upload(letters[:,:3].copy())
    gl.glBindVertexArray(vao)
    # Block order is fixed. Anchor the brush grain to each closed-door
    # centre, independently of the animated transform in the instance buffer.
    closed=build(0.)[0]
    # The same VAO also draws the larger text instance batch.
    anchors=np.zeros((max(len(closed),len(letters)),2),'f4')
    anchors[:len(closed)]=closed[:,[0,2]]
    gl.glBindBuffer(gl.GL_ARRAY_BUFFER,gl.glGenBuffers(1))
    gl.glBufferData(gl.GL_ARRAY_BUFFER,anchors.nbytes,anchors,gl.GL_STATIC_DRAW)
    gl.glEnableVertexAttribArray(5)
    gl.glVertexAttribPointer(5,2,gl.GL_FLOAT,False,0,None)
    gl.glVertexAttribDivisor(5,1)
    buffers=gl.glGenBuffers(2)
    for buf,data in zip(buffers,(build(OPEN)[0],letters)):
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER,buf)
        gl.glBufferData(gl.GL_ARRAY_BUFFER,data.nbytes,data,gl.GL_STATIC_DRAW)

    def draw(pose,angle,seconds=None):
        width,height=frame_size()
        if not width or not height: return
        eye,vp=camera(pose,width/height)
        gl.glUniform2f(gl.glGetUniformLocation(program,"resolution"),width,height)
        gl.glViewport(0,0,width,height)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT|gl.GL_DEPTH_BUFFER_BIT)
        gl.glUniform1f(loc['clock'],g.get_time() if seconds is None else seconds)
        gl.glUniform1f(loc['doorOpen'],angle/OPEN)
        u=min(1.,angle/(OPEN*.51))
        gl.glUniform1f(loc['powderShift'],1.18*(1-u*u*(3-2*u)))
        gl.glUniform3f(loc['eye'],*eye)
        gl.glUniformMatrix4fv(loc['vp'],1,True,vp)
        gl.glBindVertexArray(meshvao)
        gl.glUniform1i(meshmode,1)
        gl.glUniform1i(loc['words'],0)
        gl.glDrawArrays(gl.GL_TRIANGLES,0,len(actors))
        gl.glUniform1i(meshmode,0)
        gl.glBindVertexArray(vao)
        blocks=scene[0] if angle==OPEN else build(angle)[0]
        for k,data in enumerate((blocks,letters)):
            gl.glUniform1i(loc['words'],k)
            gl.glBindBuffer(gl.GL_ARRAY_BUFFER,buffers[k])
            if not k: gl.glBufferSubData(gl.GL_ARRAY_BUFFER,0,data.nbytes,data)
            for slot,(count,offset) in enumerate([(3,0),(3,3),(1,6),(3,7)],1):
                gl.glEnableVertexAttribArray(slot)
                gl.glVertexAttribPointer(slot,count,gl.GL_FLOAT,False,40,ctypes.c_void_p(offset*4))
                gl.glVertexAttribDivisor(slot,1)
            gl.glDrawArraysInstanced(gl.GL_TRIANGLES,0,36,len(data))

    scene=build(OPEN)
    if embedded:
        def render(t,pose):
            gl.glUseProgram(program)
            gl.glEnable(gl.GL_DEPTH_TEST)
            gl.glClearColor(.04,.025,.045,1.)
            draw(pose,OPEN*min(1.,t/1.25),t)
        return render
    if preview:
        out=ROOT/'output'/'09_facets'
        out.mkdir(parents=True,exist_ok=True)
        w,h=frame_size()
        def capture(pose,angle=OPEN,seconds=0):
            draw(pose,angle,seconds)
            raw=gl.glReadPixels(0,0,w,h,gl.GL_RGB,gl.GL_UNSIGNED_BYTE)
            return Image.frombytes('RGB',(w,h),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        for i,p in enumerate(MARKS):
            capture(p).save(out/f'view{i+1}.png')
        capture(MARKS[0],0).save(out/'closed.png')
        if '--door' in sys.argv:
            sequence=[capture(MARKS[0],OPEN*k/40,1.25*k/40) for k in range(41)]
            check=Image.new('RGB',(1200,675))
            for n,k in enumerate((0,6,12,16,19,21,24,30,40)):
                check.paste(sequence[k].resize((400,225)),(400*(n%3),225*(n//3)))
            check.save(out/'opening.png')
            for k in reversed(range(41)):
                assert capture(MARKS[0],OPEN*k/40,1.25*k/40).tobytes()==sequence[k].tobytes()
            print('Door reverse seek OK')
        assert all(free(*route(t)[:2],scene[1]) for t in np.linspace(0,11,551))
        assert not free(0,3.5,build(0)[1])
        if args.stills: return
        frames=[capture(MARKS[0],a).resize((640,360),Image.Resampling.LANCZOS) for a in np.linspace(0,OPEN,16)]
        frames+=[capture(route(t),OPEN,t).resize((640,360),Image.Resampling.LANCZOS) for t in np.linspace(1.95,9.05,90)]
        frames[0].save(out/'walk.gif',save_all=True,append_images=frames[1:],duration=[80]*16+[1900]+[80]*88+[2400],loop=0)
        print('route OK',len(letters),gl.glGetString(gl.GL_RENDERER))
        return

    pose=MARKS[0].copy()
    angle=target=OPEN
    start=g.get_time()
    def key(_,code,scan,action,mods):
        nonlocal pose,start,angle,target
        if action!=g.PRESS:return
        if code==g.KEY_ESCAPE:g.set_window_should_close(win,True)
        elif code==g.KEY_SPACE:
            start=g.get_time() if start is None else None
            angle=target=OPEN
        elif g.KEY_1<=code<=g.KEY_7:
            pose=MARKS[code-g.KEY_1].copy()
            start=None
            angle=target=OPEN
        elif code==g.KEY_E:
            start=None
            requested=0 if target else OPEN
            if all(free(*pose[:2],build(t)[1]) for t in np.linspace(0,OPEN,24)):
                target=requested
    g.set_key_callback(win,key)
    last=g.get_time()
    prev=None
    while not g.window_should_close(win):
        g.poll_events()
        now=g.get_time()
        dt=min(.04,now-last)
        last=now
        next_angle=angle+np.clip(target-angle,-dt*1.45,dt*1.45)
        if next_angle!=angle and free(*pose[:2],build(next_angle)[1]):
            angle=next_angle
        held=lambda k: int(g.get_key(win,k)==g.PRESS)
        f=held(g.KEY_W)-held(g.KEY_S)
        r=held(g.KEY_D)-held(g.KEY_A)
        if g.get_mouse_button(win,g.MOUSE_BUTTON_LEFT):
            mouse=np.array(g.get_cursor_pos(win))
            if prev is not None:
                pose[2:4]-=(mouse-prev)*.004
                pose[3]=np.clip(pose[3],-1.25,1.25)
            prev=mouse
            start=None
        else:prev=None
        if f or r:
            start=None
            a=pose[2]
            c,s=math.cos(a),math.sin(a)
            walls=scene[1] if angle==OPEN else build(angle)[1]
            for axis,step in enumerate((r*c-f*s,-f*c-r*s)):
                trial=pose.copy()
                trial[axis]+=step*dt*1.65/math.hypot(f,r)
                if free(*trial[:2],walls):pose=trial
            pose[4]=min(65,pose[4]+dt*40)
        if start is not None:
            pose=route(now-start)
            if now-start>=11:start=None
        draw(pose,angle)
        g.swap_buffers(win)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--door',action='store_true')
    parser.add_argument('--stills',action='store_true')
    args=parser.parse_args()
    if not g.init():raise RuntimeError('GLFW initialization failed')
    try:
        g.window_hint(g.VISIBLE,not args.preview)
        g.window_hint(g.CONTEXT_VERSION_MAJOR,3)
        g.window_hint(g.CONTEXT_VERSION_MINOR,3)
        g.window_hint(g.OPENGL_PROFILE,g.OPENGL_CORE_PROFILE)
        win=g.create_window(960 if args.preview else 1280,540 if args.preview else 720,
            'FACETS OF MEMORY   /   WASD   Drag   E Door   1-7 Views   Space Tour   Esc',None,None)
        if not win:raise RuntimeError('OpenGL 3.3 required')
        g.make_context_current(win)
        g.swap_interval(1)
        run(win,args.preview)
    finally:g.terminate()


