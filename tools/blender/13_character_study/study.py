"""CHARACTER STUDY — faceted study in Blender. Run in a fresh background process only."""
import bpy as B, sys, random, math
from pathlib import Path
from mathutils import Vector as V, Euler
from math import sin,cos,pi
assert B.app.background and not B.data.filepath
B.ops.wm.read_factory_settings(use_empty=True)
S=B.context.scene
out=Path(__file__).resolve().parents[2]/'output'/'13_character_study'
v4='v4' in sys.argv
v3=v4 or 'v3' in sys.argv
v2=v3 or 'v2' in sys.argv
if v2:out=out/('v4' if v4 else 'v3' if v3 else 'v2')
out.mkdir(exist_ok=True,parents=True)
draft='draft' in sys.argv
rng=random.Random(42)
def group(name):
    global col
    col=B.data.collections.new(name)
    S.collection.children.link(col)
def link(name,data):
    o=B.data.objects.new(name,data)
    col.objects.link(o)
    return o
def palette(name,h,metal=.22):
    mats=[]
    for i,v in enumerate([.56,.81,1,1.12,1.43]):
        m=B.data.materials.new(name+str(i))
        m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        c=[(int(h[k:k+2],16)/255)**2.2*v for k in (0,2,4)]+[1]
        m.diffuse_color=c
        for key,val in [('Base Color',c),('Roughness',.29),('Metallic',metal),('Coat Weight',.34),('Coat Roughness',.18),('Transmission Weight',.11 if metal<.5 else 0)]:
            bs.inputs[key].default_value=val
        mats.append(m)
    return mats
red=palette('Garnet','af2146')
pink=palette('Rose','eb2554')
blue=palette('Cobalt','066ac3')
sky=palette('Azurite','19a8ed')
skin=palette('Amber','e8a17c',.05)
pale=palette('Pearl','efbbad',.04)
ink=palette('Obsidian','211d34')
plum=palette('Amethyst','693557')
gold=palette('Brass','dd9552',.75)
linen=palette('Linen','f6dbb0')
iron=palette('Steel','384964',.65)
def mesh(name,vs,fs,mat):
    m=B.data.meshes.new(name)
    m.from_pydata(vs,[],fs)
    for x in mat:m.materials.append(x)
    for f in m.polygons:f.material_index=rng.choice([0,1,1,2,2,2,3,3,4])
    return link(name,m)
def loft(name,rows,mat,n=10,rotation=None):
    vs=[];fs=[]
    for j,(x,y,z,a,b) in enumerate(rows):
        for i in range(n):
            t=2*pi*(i+.19*(j%2))/n
            p=V((a*cos(t),b*sin(t),0))
            vs.append(V((x,y,z))+(rotation@p if rotation else p))
            if j:
                k=j*n+i;l=j*n+(i+1)%n
                fs.extend([(k-n,l-n,k),(l-n,l,k)])
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    return mesh(name,vs,fs,mat)
def tube(name,a,b,r,mat,end=None,n=8):
    a,b=V(a),V(b)
    rot=(b-a).to_track_quat('Z','Y').to_matrix()
    end=r if end is None else end
    return loft(name,[(*a,r,r),(*b,end,end)],mat,n,rot)
def oval(name,p,r,mat,rot=(0,0,0),n=10):
    m=Euler(rot).to_matrix()
    return loft(name,[(*(V(p)+m@V((0,0,r[2]*z))),r[0]*k,r[1]*k) for z,k in [(-1,.23),(-.55,.86),(.12,1),(.73,.74),(1,.28)]],mat,n,m)
def chain(name,pts,r,mat):
    for i in range(len(pts)-1):tube(name,pts[i],pts[i+1],r,mat)
def asset(c,description):
    c.asset_mark()
    c.asset_data.description=description
    c.use_fake_user=True
    return c

def strand(name,path,radii,mat,n=7):
    pts=list(map(V,path))
    faces=[]; vs=[]
    x=V((0,1,0))
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        if abs(x.dot(tangent))>.995:x=V((0,0,1))
        x=(x-tangent*x.dot(tangent)).normalized()
        y=tangent.cross(x)
        for k in range(n):
            a=k*2*pi/n
            vs.append(p+radii[i]*(cos(a)*x+sin(a)*y))
            if i:
                j=i*n+k;l=i*n+(k+1)%n
                faces.extend([(j-n,l-n,l),(j-n,l,j)])
    faces.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    return mesh(name,vs,faces,mat)

if v2:exec(Path(__file__).with_name('portrait.py' if v3 else 'faces.py').read_text())
def portrait(vi,mood='Portrait'):
    global col
    body=col
    label='Vi' if vi else 'Jinx'
    col=B.data.collections.new(label+' | '+mood)
    flesh=skin if vi else pale
    hair=pink if vi else blue
    # Horizontal sections in millimetres. The five anterior columns describe
    # the ridge, nose wing, orbit, cheekbone and temple, mirrored at the seam.
    levels=[
      (-135, 78,76,72,66,55,27,26),
      (-119,104,101,94,81,55,49,0),
      (-98,109,107,102,87,46,68,-36),
      (-82,111,110,106,91,32,78,-68),
      (-69,117,116,110,92,26,84,-84),
      (-54,116,115,109,95,22,89,-98),
      (-44,124,120,109,96,21,94,-108),
      (-35,146,126,110,98,18,99,-114),
      (-23,139,119,109,99,14,103,-118),
      ( -3,126,109,99,92,12,104,-121),
      ( 14,120,113,106,97,10,105,-124),
      ( 36,119,116,111,96,8,106,-122),
      ( 72,113,111,105,87,6,100,-110),
      (106,91,90,85,68,0,81,-89),
      (133,46,45,42,33,-7,45,-52)]
    pts=[];fs=[]
    for i,(z,r,b,o,c,t,w,back) in enumerate(levels):
        if z<0:
            w*=1.02 if vi else .97+.14*z/135
            if not vi:r-=max(0,r-113)*.19
        if -45<z<0:c+=3
        if v3:
            if z<0:
                w*=1-.045*min(1,-z/85) if vi else 1+.10*sin(-z*pi/135)
                if not vi and z<-90:w*=.91
            if z==-35:r-=6 if vi else 9
            if z==-3:o-=3
        if v4:
            # Broad unbroken planes, shallow ridge without eye sockets or lips.
            r,b,o=[(1-f)*x+f*(c+d) for x,d,f in [(r,16,.72),(b,15,.68),(o,10,.46)]]
        half=[(r,0),(b,.123*w),(o,.32*w),(c,.57*w),((c+t)*.61,.84*w),
              (t,w),((back+t)*.49,.91*w),(back*.91,.55*w),(back,0)]
        ring=half+[(x,-y) for x,y in half[-2:0:-1]]
        for j,(x,y) in enumerate(ring):
            pts.append((x*.001,y*.001,z*.001))
            if i:
                k=i*16+j;l=i*16+(j+1)%16
                fs.extend([(k-16,l-16,l),(k-16,l,k)])
    fs.extend([tuple(reversed(range(16))),tuple(range(len(pts)-16,len(pts)))])
    if v4:
        # Five ten-sided sections. Keep a continuous plane across the middle of the face.
        pts=[];fs=[]
        for level,(h,x,r,w) in enumerate([(-.132,.052,.025,.026),(-.088,.031,.077,.073 if vi else .065),
                (-.019,.002,.119,.102),(.069,.001,.116,.103),(.127,0,.068,.069)]):
            for k in range(10):
                a=(k+.5)*pi/5
                pts.append((x+r*cos(a),w*sin(a),h))
                if level:
                    q=level*10+k
                    b=level*10+(k+1)%10
                    fs.append((q-10,b-10,b,q))
        fs.extend([tuple(reversed(range(10))),tuple(range(40,50))])
    face=mesh('Face | continuous planes',pts,fs,flesh)
    for f in face.data.polygons:f.material_index=2 if v4 else rng.choice([1,2,2,2,2,2,3])
    if v4:
        if vi:swept_hair()
    elif v2:features(face,vi,mood)
    else:
        strand('Mouth | resting',[(.11,-.033,-.073),(.117,-.013,-.073),(.119,0,-.075),(.117,.013,-.073),(.11,.033,-.073)],[.0006,.0024,.002,.0024,.0006],plum)
        for j in (-1,1):
            strand('Brow',[(.115,j*.018,.018),(.108,j*.038,.019 if vi else .025),(.096,j*.061,.024),(.084,j*.077,.014)],
                   [.002,.006 if vi else .0045,.004,.0004],ink,5)
    for j in (-1,1):
        oval('Ear',(-.012,.102*j,-.023),(.022,.014,.035),flesh)
        oval('Helix',(-.011,.112*j,-.019),(.012,.005,.02),plum)
        tube('Cuff',(-.008,j*.113,-.035),(-.002,j*.113,-.053),.005,gold)
    oval('Hair | cap',(-.024,0,.085),(.142,.12,.086),hair,n=14)
    oval('Undercut',(-.079,0,.024),(.081,.111,.116),red if vi else blue)
    for j in (-1,1):
        strand('Temple',[(-.092,j*.072,.082),(-.017,j*.097,.077),(.032,j*.099,.033),(.039,j*.098,-.036)],[.044,.031,.019,.002],hair)
    if vi:
        for i in range(0 if v3 else 7):
            u=i/6
            strand('Swept fringe',[(-.107,-.057+.106*u,.107),(-.019,-.078+.154*u,.159+.026*sin(pi*u)),
                  (.074,-.066+.116*u,.151-.022*u+.009*sin(5*u)),(.117,-.045+.14*u,.106-.022*u+.01*sin(5*u)),
                  (.126-.044*u,.027+.085*u,.078-.096*u**2)],
                  [.036,.038,.038,.025,.002],pink if i!=6 else red)
        if not v3:strand('Forelock',[(.079,.04,.131),(.121,.072,.079),(.106,.092,.011),(.08,.098,-.061)],[.029,.027,.016,.001],red)
    else:
        for j in (-1,1):
            for i in range(4):
                u=i/3
                strand('Side part',[(.081,-.027,.137),(.106-.074*u,j*.064,.116),
                  (.048-.093*u,j*.106,.075),(-.066,j*.095,.028),(-.134,j*.059,.008)],
                  [.029,.034,.032,.035,.02],blue)
        strand('Long bang',[(.049,-.043,.141),(.112,-.008,.128),(.143,.049,.074),
                 (.144,.081,.004),(.113,.117,-.097),(.096,.121,-.14)],
                 [.026,.039,.032,.019,.01,.001],blue)
        strand('Highlight',[(.117,-.009,.146),(.163,.049,.084),(.156,.081,.004),(.117,.116,-.08)],[.004,.009,.005,.001],sky)
    if vi:
        for i in range(3):
            strand('Shaved lines',[(-.123,-.08,.013+i*.021),(-.066,-.111,.031+i*.019),(-.023,-.117,.044+i*.018)],[.002,.005,.001],plum)
        for i in range(0 if v4 else 3):
            x=.091-i*.007
            strand('Cheek mark',[(x,-.071-i*.006,-.024),(x-.006,-.074-i*.006,-.042)],[.002,.001],ink)
    else:
        strand('Temple curl',[(.11,.063,.084),(.132,.077,-.014),(.101,.114,-.131),(.121,.125,-.196)],[.019,.016,.008,.001],blue)
        for i in range(3):
            tube('Piercing',(-.026+i*.01,-.114,.002-i*.014),(-.013+i*.01,-.116,.006-i*.014),.003,gold)
    if v2:
        for ob in col.objects:
            for v in ob.data.vertices:v.co.y*=-1
            ob.data.flip_normals()
    head=asset(col,label+' • local origin at head centre, +X forward, +Z up')
    col=body
    return head

def plaits(root):
    for j in (-1,1):
        start=root+V((-.073,j*.054,-.006))
        points=[start,start+V((-.064,.032*j,-.055)),
                V((-.172,.106*j,1.39)),V((-.193,.127*j,1.21)),
                V((-.174,.139*j,1.04)),V((-.214,.133*j,.85)),
                V((-.195,.127*j,.62)),V((-.159,.14*j,.39)),
                V((-.176+.027*j,.155*j,.18+.025*j))]
        def path(u):
            x=u*(len(points)-1);i=min(int(x),len(points)-2);f=x-i
            a,b,c,d=[points[min(max(i+k,0),len(points)-1)] for k in (-1,0,1,2)]
            return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
        for k in range(3):
            vs=[];rs=[]
            for i in range(151):
                u=i/150
                t=2*pi*(6.1*u+1.46*u*u+k/3)
                amp=.028*(1-.56*u)
                normal=V((0,1,0)).cross(path(min(1,u+.001))-path(max(0,u-.001))).normalized()
                vs.append(path(u)+amp*(V((0,sin(t),0))+.64*cos(2*t)*normal))
                rs.append(amp*.89)
            strand('Woven braid',vs,rs,blue if k!=2 else sky,6)
        for u in (.092,.43,.939):
            tube('Ferrule',path(u),path(u+.026),.056*(1-.52*u),gold,n=10)
        tube('Tassel',path(.97),path(1)+V((.018,j*.009,-.084)),.023,blue,.002)


def character(vi):
    label='Vi' if vi else 'Jinx'
    group(label+' | Standing')
    face=portrait(vi)
    flesh=skin if vi else pale
    pants=ink if vi else plum
    z=1.615 if vi else 1.546
    q=link(label+' head',None)
    q.instance_type='COLLECTION'
    q.instance_collection=face
    q.location=(.012,0,z)
    q.scale=(.87,)*3
    q.empty_display_size=.04
    tube('Neck',(0,0,z-.257),(.004,0,z-.065),.077 if vi else .063,flesh,.055)
    def rings(name,sections,mat):
        loft(name,[(x,0,h,r,w) for h,x,r,w in sections],mat,14)
    rings('Trouser yoke',[(.816,0,.094,.142),(.887,-.013,.139,.187),(.957,-.01,.121,.172),(.995,0,.114,.151)],pants)
    waist=[(.939,0,.119,.157),(1.063,0,.091,.115),(1.177,-.008,.111,.141),(z-.267,0,.12,.165),(z-.218,0,.085,.14)]
    if not vi: waist=waist[:2]+[(1.15,0,.103,.131)]
    rings('Waist',waist,linen if vi else flesh)
    rings('Leather belt',[(.933,-.009,.146,.19),(.984,0,.134,.174)],ink)
    oval('Fastener',(.138,0,.956),(.021,.052,.035),iron if vi else gold)
    oval('Inlay',(.156,0,.956),(.008,.031,.019),gold if vi else ink)
    if vi:
        rings('Jacket',[(1.05,-.047,.122,.148),(1.103,-.046,.129,.156),(1.28,-.037,.132,.185),(1.376,-.037,.116,.213),(1.42,-.024,.094,.132)],red)
        if not v4:oval('Hood',(-.138,0,1.354),(.109,.204,.118),red,(0,-.42,0))
        for h in ([] if v4 else [1.061,1.087,1.244]):
            strand('Back piping',[(-.066,-.143,h),(-.179,0,h-.021),(-.066,.143,h)],[.009]*3,ink)
        for h in [1.01,1.032,1.056,1.079]:
            strand('Binding',[(.049,-.104,h),(.104,0,h+.009),(.049,.104,h+.017)],[.009]*3,linen)
    else:
        rings('Halter',[(1.132,.002,.114,.145),(1.163,.005,.116,.152),(1.258,.012,.14,.178),(1.321,0,.116,.142),(1.381,0,.07,.086)],ink)
        tube('Choker',(0,0,1.385),(0,0,1.416),.07,ink,.066,14)
        for j in (-1,1):
            strand('Cross laces',[(.115,j*.049,1.154),(.155,-j*.014,1.25),(.119,-j*.062,1.318),(.055,-j*.075,1.366)],[.009]*4,linen)
        plaits(V((.012,0,z)))
    for j in (-1,1):
        if vi:
            strand('Jacket panel',[(.032,j*.106,1.075),(.048,j*.13,1.21),(.034,j*.15,1.352),(-.024,j*.159,1.386)],[.061,.076,.084,.058],red)
            strand('Lapel',[(.092,j*.063,1.091),(.124,j*.089,1.278),(.097,j*.117,1.419),(-.111,j*.132,1.466)],[.009,.032,.048,.033],ink)
            for h in (1.178,1.266,1.344):oval('Stud',(.119,j*.134,h),(.008,.012,.012),gold)
        else:
            oval('Belt cartridge',(.092,.148*j,.956),(.035,.032,.062),gold)
        # Tapered limbs with an open stance and relaxed hands.
        y=.097*j
        ankle=V((-.029,1.48*y,.105))
        knee=V((.026,1.29*y,.492))
        thigh=V((-.01,y,.88))
        r=.104 if vi else .09
        if v2 and not vi:
            strand('Calf',[ankle,ankle.lerp(knee,.68),knee],[.038,.057,.065],flesh)
            strand('Trouser leg',[knee.lerp(ankle,.16),knee,knee.lerp(thigh,.22),knee.lerp(thigh,.7),thigh],[.069,.073,.082,r,.099],pants,10)
        else:strand('Trouser leg',[ankle,knee.lerp(ankle,.32),knee,knee.lerp(thigh,.22),knee.lerp(thigh,.7),thigh],[.047,.067,.073,.082,r,.099],pants,10)
        if not vi:
            for f in (-.47,.05,.56):
                points=[]
                for u in (0,.22,.7,1):
                    radius=.074+.022*u
                    points.append(knee.lerp(thigh,u)+V((radius*cos(f),radius*sin(f),0)))
                strand('Pinstripe',points,[.006]*4,red)
        else:oval('Knee pad',knee+V((.056,0,0)),(.041,.073,.086),iron)
        if v2 and not vi:knee=ankle.lerp(knee,.49)
        strand('Boot',[ankle,ankle.lerp(knee,.35),ankle.lerp(knee,.65)],[.064,.068,.082],ink)
        for u in (.13,.43,.64):
            tube('Boot cuff',ankle.lerp(knee,u),ankle.lerp(knee,u+.061),.074+.026*u,iron)
            oval('Buckle',ankle.lerp(knee,u)+V((.03,.072*j,0)),(.021,.01,.014),gold)
        oval('Boot toe',(.027,ankle.y,.072),(.139,.073,.067),ink)
        oval('Sole',(.025,ankle.y,.022),(.15,.078,.022),iron)
        for i in range(4):
            tube('Laces',(.092-i*.01,ankle.y-.038,.116+.014*i),(.092-i*.01,ankle.y+.038,.116+.014*i),.005,linen if not vi else plum)
        a=V((0,j*(.215 if vi else .174),z-.239))
        b=V((-.038,j*(.285 if vi else .248),z-.537))
        w=V((.061,j*(.328 if vi else .284),z-.797))
        cloth=red if vi else flesh
        strand('Upper arm',[a+V((0,-j*.052,.013)),a,a.lerp(b,.34),a.lerp(b,.79),b],
          [.074,.09,.086,.074,.061] if vi else [.055,.061,.054,.047,.042],cloth,10)
        oval('Shoulder',a,(.096,.085,.081) if vi else (.066,.062,.055),cloth)
        if vi:
            for u,m in ((.49,red),(.61,ink),(.73,red)):
                tube('Rolled sleeve',a.lerp(b,u),a.lerp(b,u+.125),.09,m,.086,12)
            oval('Stud',a+V((.082,0,0)),(.013,.018,.017),gold)
        elif j==-1:
            for u in (.22,.51,.66):
                center=a.lerp(b,u)
                strand('Cloud scroll',[center+V((.028*cos(k*.42),-.051,.031*sin(k*.42))) for k in range(13)],[.004]*13,blue)
        wrap=linen if vi and j<0 else ink
        strand('Glove',[b,b.lerp(w,.29),w],[.059,.065,.036] if vi else [.046,.049,.032],wrap)
        for i in range(8):
            u=i/9
            radius=(.069 if vi else .054)-.029*max(0,u-.28)
            tube('Wrap',b.lerp(w,u),b.lerp(w,u+.079),radius,wrap if vi else plum,radius-.002)
        hand=w+V((.016,-.005*j,-.055))
        tube('Wrist',w,hand,.033,flesh)
        oval('Palm',hand,(.047,.029,.058),flesh if vi else ink)
        for i in range(4):
            p=hand+V(((i-1.5)*.02,0,-.035))
            tip=p+V((.006,-.019*j,-.071+.009*abs(i-2)))
            strand('Finger',[p,p.lerp(tip,.58)+V((0,.007*j,0)),tip],[.011,.01,.007],flesh)
            if not vi:tube('Polish',tip,tip+V((0,.003*j,.012)),.007,pink if i%2 else blue)
        tube('Thumb',hand+V((.028,0,.01)),hand+V((.063,-j*.016,-.043)),.018,flesh,.012)
    if v2:proportion(col,vi)
    if vi and v4:collapsed_hood()
    S.collection.children.unlink(col)
    return asset(col,label+' | +X forward, origin on floor. Static study.'),face

characters=[character(True),character(False)]
group('Studio')
roots=[]
for i,(c,h) in enumerate(characters):
    o=link(c.name+' instance',None)
    o.instance_type='COLLECTION';o.instance_collection=c
    o.empty_display_size=.04
    roots.append(o)
S.world=B.data.worlds.new('Midnight')
S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.006,.014,.037,1)
def point(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
for p,c,power,size in [((-2,-3,3.2),(1,.61,.45),210,2.3),((2,1,2.8),(.26,.58,1),315,1.7),((-1,2,2),(1,.29,.22),130,1.4),((1,-2,1),(.42,.76,1),65,2)]:
    l=B.data.lights.new('Softbox','AREA')
    l.energy=power;l.color=c;l.size=size
    o=link('Softbox',l);o.location=p;point(o,(0,0,1))
S.render.engine='CYCLES'
S.cycles.samples=3 if draft else 20
S.cycles.use_denoising=True
S.cycles.max_bounces=4
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=384 if draft else 920
S.view_settings.view_transform='AgX'
cam=B.data.cameras.new('Studio')
cam.type='ORTHO'
S.camera=link('Study',cam)
S.camera.location=(0,-6,1.22)
shots=[('faces',0,1.56,.825,.205),('profile',1.57,1.54,1.24,.308),('back',pi,.89,2.04,.443),('front',0,.89,2.04,.443),('three',.62,1.46,1.26,.327)]
if v2:
    variants={} if v4 else {m:[portrait(i==0,m) for i in range(2)] for m in ('Reunion','Alarm')}
    shots=[('faces',0,1.665,.69,.172),('profile',1.57,1.66,.98,.247),('back',pi,.94,2.1,.443),('front',0,.94,2.1,.443),('three',.62,1.66,.82,.205),('reverse',-.73,1.66,.82,.205),('Reunion',-.18,1.665,.69,.172),('Alarm',.18,1.665,.69,.172)]
if v3:shots=[(n,y,h,.79 if sc==.69 else sc,d) for n,y,h,sc,d in shots]
if v4:shots=[shot for shot in shots if shot[0] not in ('Reunion','Alarm')]
def swap(m):
    for i,(body,head) in enumerate(characters):
        next(o for o in body.objects if o.type=='EMPTY').instance_collection=variants[m][i] if m in variants else head
for name,yaw,z,scale,space in shots:
    if v2:swap(name)
    if v3:
        S.render.resolution_y=S.render.resolution_x
        if scale<1:
            S.render.resolution_y=round(S.render.resolution_x*.61)
            scale*=1.31
            space=scale*.25
        for i,(body,_) in enumerate(characters):
            h=next(o for o in body.objects if o.type=='EMPTY')
            h.rotation_euler.y=([.09,-.065] if name=='Reunion' else [.04,.15] if name=='Alarm' else [0,0])[i]
    for i,o in enumerate(roots):
        o.location.x=(2*i-1)*space
        o.rotation_euler.z=-pi/2+yaw
    cam.ortho_scale=scale
    point(S.camera,(0,0,z))
    S.render.filepath=str(out/(name+'.png'))
    B.ops.render.render(write_still=True)
for i,o in enumerate(roots):
    o.location.x=(2*i-1)*.443
    o.rotation_euler.z=-pi/2
S.render.resolution_y=S.render.resolution_x
if v2:swap('Portrait')
if v3:
    for body,_ in characters:next(o for o in body.objects if o.type=='EMPTY').rotation_euler.y=0
cam.ortho_scale=2.1 if v2 else 2.04
point(S.camera,(0,0,.89))
for screen in B.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL'
            v.region_3d.view_perspective='CAMERA'
S.render.filepath='//study.png'
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(out/'Characters.blend'))

