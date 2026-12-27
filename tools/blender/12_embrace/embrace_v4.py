"""Embrace with the V4 standing collections. Run with Blender -b --factory-startup."""
from pathlib import Path
study=Path(__file__).resolve().parents[1]/'13_character_study'/'study.py'
source=study.read_text(encoding='utf8')
exec(source[:source.index('v4=')]+source[source.index('draft='):source.index('if v2:exec')])
out=study.parents[2]/'output'/'12_embrace'/'v4'
out.mkdir(parents=True,exist_ok=True)
from mathutils.bvhtree import BVHTree
trees=[]
def record(o,verts,tag):
    trees.append((tag,o.name,BVHTree.FromPolygons(verts,[p.vertices[:] for p in o.data.polygons])))
with B.data.libraries.load(str(out.parents[1]/'13_character_study'/'v4'/'Characters.blend')) as (_,dest):
    dest.collections=['Vi | Standing','Jinx | Standing']
def sat(x):return min(1,max(0,x))
for d,body in zip([1,-1],dest.collections):
    vi=d==1
    label='Vi' if vi else 'Jinx'
    group(label+' • embrace')
    flesh=skin if vi else pale
    head=next(o for o in body.objects if o.type=='EMPTY')
    center=V((-.015,.096,1.584) if vi else (.013,-.103,1.619))
    R=Euler((-.19,.31,.11) if vi else (-.22,.19,pi+.12)).to_matrix()
    for o in head.instance_collection.objects:
        vs=[center+R@(v.co*head.scale.x) for v in o.data.vertices]
        if o.name.startswith('Temple curl'):
            for v in vs:v.x+=.037*sat((1.52-v.z)/.05)+.014*sat((1.54-v.z)/.062)
        piece=mesh(o.name,vs,[p.vertices[:] for p in o.data.polygons],list(o.data.materials))
        if o.name.startswith('Face'):
            for f in piece.data.polygons:f.material_index=2
        record(o,vs,label+' head')
    for o in list(body.objects):
        if o.type!='MESH' or o.name.startswith(('Woven','Ferrule','Tassel','Shoulder','Upper arm','Glove','Wrap','Palm','Wrist','Finger','Thumb','Polish','Cloud','Rolled','Stud','Neck','Choker')):continue
        col.objects.link(o)
        for v in o.data.vertices:
            x,y,z=v.co
            u=sat((z-.91)/.51)
            x0=d*(-.216+.062*u+.035*sat((z-1.4)/.17))
            # Shift each boot as a unit. Flex the forward knee, keeping both soles planted.
            lead=y*d<0
            low=sat((.86-z)/.63)
            x0+=d*((.086 if lead else -.094)*low+.038*math.sin(pi*low))
            y0=d*(.07-.045*u)
            v.co=(x0+d*x,y0+d*y,z-(.035 if vi else .006)*u)
        record(o,[v.co for v in o.data.vertices],label)
    if not vi:
        braid_start=set(col.objects)
        for j in (-1,1):
            root=center+R@V((-.069,-.046*j,-.018))
            points=[root,V((.212,-.087+.064*j,1.537)),V((.336,-.066+.074*j,1.493)),
                    V((.385,-.042+.085*j,1.415)),V((.378,-.04+.091*j,1.314)),
                    V((.353,-.053+.092*j,1.20)),V((.387,-.059+.098*j,1.055)),
                    V((.392,-.065+.098*j,.86)),V((.391,-.055+.103*j,.64)),
                    V((.423,-.039+.116*j,.398)),V((.453+.025*j,-.06+.12*j,.16+.03*j))]
            def path(u):
                x=u*(len(points)-1);i=min(int(x),len(points)-2);f=x-i
                a,b,c,d=[points[min(max(i+k,0),len(points)-1)] for k in (-1,0,1,2)]
                return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
            for k in range(3):
                vs=[];rs=[]
                for i in range(151):
                    u=i/150
                    t=2*pi*(6.1*u+1.46*u*u+k/3)
                    amp=.023*(1-.56*u)
                    normal=V((0,1,0)).cross(path(min(1,u+.001))-path(max(0,u-.001))).normalized()
                    vs.append(path(u)+amp*(V((0,sin(t),0))+.64*cos(2*t)*normal))
                    rs.append(amp*.89)
                strand('Woven braid',vs,rs,blue if k!=2 else sky,6)
            for u in (.061,.56,.939):
                tube('Ferrule',path(u),path(u+.026),.045*(1-.52*u),gold,n=10)
            tube('Tassel',path(.97),path(1)+V((.018,j*.009,-.084)),.023,blue,.002)
    
    
        for ob in set(col.objects)-braid_start:record(ob,[v.co for v in ob.data.vertices],'Plait')
    base=V((-.11,.035,1.457) if vi else (.115,-.035,1.442))
    neck=center+R@V((-.033,0,-.058))
    tube('Neck',base,neck,.066 if vi else .054,flesh,.048)
    if not vi:tube('Ribbon',base.lerp(neck,.24),base.lerp(neck,.49),.057,ink)
    for j in [-1,1]:
        start=set(col.objects)
        if vi:
            a=V((-.097,.03+j*.18,1.45+.007*(j<0)))
            b=V((.153,-.027+j*.257,1.399+.049*j))
            w=V((.311,-.025+j*.121,1.367+.062*j))
            h=V((.297-.009*j,-.025+j*.066,w.z+.013))
            strand('Scarlet sleeve',[a,b.lerp(a,.5),b],[.065,.056,.05],red,10)
            oval('Shoulder',a,(.078,.068,.073),red)
            tube('Hem',a.lerp(b,.73),a.lerp(b,.88),.058,ink,.055)
        else:
            a=V((.119,-.022+j*.11,1.416+.019*(j>0)))
            b=V((-.15,.044+j*.209,1.192+.021*j))
            w=V((-.357,.04+j*.12,1.215+.035*j))
            h=V((-.378,.04+j*.079,w.z+.016))
            strand('Upper arm',[a,a.lerp(b,.56)+V((0,.023*(j>0)+.032*(j<0),-.034)),b],[.044,.038,.036],flesh,10)
            oval('Shoulder',a,(.053,.047,.053),flesh)
        m=(linen if j<0 else ink) if vi else (plum if j<0 else ink)
        r=.053 if vi else .041
        strand('Wrap',[b,b.lerp(w,.44),w],[r,r*.98,.032],m)
        oval('Elbow',b,(r,r,r),m)
        for k in range(6):
            t=.08+k*.14
            tube('Binding',b.lerp(w,t),b.lerp(w,t+.098),r+.003-(r-.032)*t,m)
        tube('Wrist',w,h,.03,flesh if vi else ink)
        oval('Palm',h,(.023,.052,.039),flesh if vi else ink)
        for i in range(4):
            p=h+V((0,-j*.028,(i-1.5)*.017))
            strand('Finger',[p,p+V((-.006*d,-j*.031,.005)),p+V((-.006*d,-j*(.066-.006*abs(i-1)),.008))],[.011,.01,.007],flesh)
        tube('Thumb',h+V((0,0,.025)),h+V((-.014*d,-j*.027,.037)),.014,flesh,.009)
        for ob in set(col.objects)-start:record(ob,[v.co for v in ob.data.vertices],label+str(j))
    S.collection.children.unlink(col)
    c=asset(col,label+' posed in world space')
    S.collection.children.link(c)
for original in dest.collections:
    B.data.collections.remove(original)
for i,(a,n,t) in enumerate(trees):
    for b,m,u in trees[:i]:
        if a=='Plait' and b in ('Plait','Jinx head'):continue
        if a.split()[0]==b.split()[0] or a.startswith(b) or b.startswith(a):continue
        if a[-1:]==b[-1:]=="1" and a[:2]==b[:2] and n.startswith(('Finger','Palm')) and m.startswith(('Finger','Palm')) and t.overlap(u):print("HIT hands",a,n,b,m)
        if t.overlap(u):print('HIT',a,n,b,m)
# Two harmonics per strand. The same displacement basis is exported to OpenGL.
S.render.fps=30
S.frame_start=1
S.frame_end=240
def wind(ob):
    braid=ob.name.startswith(('Woven','Ferrule','Tassel'))
    ear=ob.name.startswith('Temple.') and ob in list(B.data.collections['Vi • embrace'].objects)
    bang=ob.name.startswith(('Long bang','Highlight','Temple curl'))
    if not (braid or ear or bang or ob.name.startswith(('Silk','Side lock'))):return
    ob.shape_key_add(name='Basis')
    for h in (2,3):
        for sine in (True,False):
            key=ob.shape_key_add(name=('sin' if sine else 'cos')+str(h),from_mix=False)
            key.slider_min=-1
            for i,v in enumerate(ob.data.vertices):
                x,y,z=v.co
                if ear:
                    u=(i//7)/3
                    amp=.012*u**2.2
                    phase=.65-1.35*u
                    axis=V((.9,.18,.26))
                elif bang:
                    # Shared height field keeps the cobalt streak attached to the fringe.
                    u=sat((1.69-z)/.21)
                    amp=.016*u**1.45
                    phase=-.47-1.74*u
                    axis=V((.39,.76,.13))
                elif braid:
                    u=sat((1.31-z)/1.22)
                    amp=.043*u**1.65
                    phase=-2.1*u+.32*y
                    axis=V((.19,.99,.035))
                else:
                    sides=ob.name.startswith('Side lock')
                    u=(i//7)/4 if sides else (i//9)/15
                    amp=(.018 if sides else .018)*u**2.35
                    phase=-1.45*u+(.24 if sides else 0)
                    axis=V((.34,.29,.51))
                a=phase*(h/2)+(.82 if h==3 else 0)
                key.data[i].co=v.co+axis*amp*(1 if h==2 else .33)*(cos(a) if sine else sin(a))
            driver=key.driver_add('value').driver
            driver.expression=('sin' if sine else 'cos')+'((frame-1)*'+str(2*pi*h/240)+')'
for ob in list(S.objects):wind(ob)
S.frame_set(1)
group('Studio')
exec(source[source.index('S.world=B'):source.index('S.camera.location=')])
for name,yaw,pitch,z,size in [('side',0,.08,1.34,1.05),('blue',-1.05,.17,1.44,.87),('red',1.06,.16,1.44,.87),('over',.22,1.42,1.3,1.06),('full',-.31,.11,.88,1.95),('other',pi,.15,1.32,1.1)]:
    S.camera.location=(6*sin(yaw)*cos(pitch),-6*cos(yaw)*cos(pitch),z+6*sin(pitch))
    cam.ortho_scale=size
    point(S.camera,(0,0,z))
    S.render.filepath=str(out/(name+'.png'))
    B.ops.render.render(write_still=True)
S.camera.location=(-4.9,-3.3,2.47)
point(S.camera,(0,0,1.36))
cam.ortho_scale=1.04
for screen in B.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.region_3d.view_perspective='CAMERA'
B.context.preferences.filepaths.save_version=0
S.render.filepath='//embrace.png'
B.ops.wm.save_as_mainfile(filepath=str(out/'Embrace.blend'))




