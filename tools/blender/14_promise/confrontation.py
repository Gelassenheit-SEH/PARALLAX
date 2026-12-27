"""Build with Blender --background --factory-startup -P confrontation.py."""
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
study=here.parent/'13_character_study'/'study.py'
source=study.read_text(encoding='utf8')
exec(source[:source.index('v4=')]+source[source.index('draft='):source.index('if v2:exec')])
out=here.parents[1]/'output'/'14_promise'
out.mkdir(parents=True,exist_ok=True)
with B.data.libraries.load(str(out.parent/'13_character_study/v4/Characters.blend')) as (_,dest):
    dest.collections=['Vi | Standing','Jinx | Standing']

def palm(p,tip,side,grip=False):
    p=V(p)
    tip=V(tip).normalized()
    cross=V(side).normalized()
    normal=tip.cross(cross).normalized()
    mat=skin if vi else ink
    tube('Hand',p,p+tip*.061,.034,mat,.038)
    for i in range(4):
        s=i-1.5
        root=p+tip*.05+cross*s*.019
        mid=root+tip*(.038-.004*abs(s))+cross*s*.004
        end=mid+tip*(.012 if grip else .033)+normal*(.032 if grip else .009)+cross*s*.004
        strand('Finger',[root,mid,end],[.011,.01,.007],skin if vi else pale)
    tube('Thumb',p+cross*.022+tip*.017,p+cross*.054+tip*.05,.015,skin if vi else pale,.01)

def arm(a,b,w,direction,side,wrap,grip=False):
    a,b,w=map(V,(a,b,w))
    mat=red if vi else pale
    r=.077 if vi else .051
    oval('Shoulder',a,(r,r,r),mat)
    strand('Sleeve' if vi else 'Upper arm',[a,a.lerp(b,.43),b],[r,r*.91,r*.72],mat,10)
    if vi:
        for f,m in ((.57,red),(.72,ink)):
            tube('Fold',a.lerp(b,f),a.lerp(b,f+.15),.071,m,.068)
    r=.056 if vi else .044
    oval('Elbow',b,(r,r,r),wrap)
    strand('Forearm',[b,b.lerp(w,.24),w],[r,r*1.04,.031],wrap,10)
    for i in range(7):
        u=i*.135
        tube('Binding',b.lerp(w,u),b.lerp(w,u+.108),r+.004-u*(r-.031),wrap)
    palm(w,direction,side,grip)

def weapon():
    def ax(x):return V((x,-.136,1.03+.064*(1.13-x)))
    def band(x,y,r,m):tube('Casing',ax(x),ax(y),r,m,n=16)
    band(.67,1.16,.147,ink)
    for x in (.665,.718,.995,1.11):band(x,x+.024,.155,gold if x!=.718 else iron)
    for i in range(12):
        off=.147*V((0,cos(i*pi/6),sin(i*pi/6)))
        tube('Rib',ax(.75)+off,ax(.98)+off,.009,iron)
    for i in range(3):
        a=2*pi*i/3+.5
        off=.083*V((0,cos(a),sin(a)))
        tube('Barrel',ax(-.029)+off,ax(.68)+off,.047,iron,n=12)
        tube('Muzzle',ax(-.066)+off,ax(.117)+off,.064,plum,n=12)
        tube('Bore',ax(-.068)+off,ax(-.066)+off,.048,ink,n=12)
    band(.46,.495,.149,iron)
    band(.475,.484,.154,gold)
    for y in (-.242,-.03):
        strand('Carry frame',[(.48,y,1.16),(.485,y,1.23),(.553,y,1.303)],[.018]*3,gold)
    tube('Grip',(.553,-.248,1.303),(.553,-.024,1.303),.021,plum)
    tube('Rear grip',(.91,-.15,1.13),(.995,-.15,1.226),.021,iron)
    strand('Sling',[(.68,-.151,1.19),(1.07,-.181,1.366),(1.235,-.12,1.398),(1.32,.006,1.25),(1.13,-.076,1.08)],[.017]*5,ink)

# Share Embrace's two-harmonic shape keys and their eight-second loop.
def sat(x):return min(1,max(0,x))
wind_source=(here.parent/'12_embrace'/'embrace_v4.py').read_text(encoding='utf8')
exec(wind_source[wind_source.index('def wind(ob):'):wind_source.index('for ob in list(S.objects):wind')].replace(
    "ob in list(B.data.collections['Vi \u2022 embrace'].objects)", "vi"))
S.frame_end=240
parts={}
for label,body in zip(('Vi','Jinx'),dest.collections):
    vi=label=='Vi'
    group(label+' | Confrontation')
    d=1 if vi else -1
    x0,y0=(-.43,.36) if vi else (1.14,0)
    for o in list(body.objects):
        if o.type!='MESH' or o.name.startswith(('Shoulder','Upper arm','Glove','Wrap','Palm','Wrist','Finger','Thumb','Polish','Cloud','Rolled','Stud')):continue
        col.objects.link(o)
        for v in o.data.vertices:
            x,y,z=v.co
            f=min(1,max(0,(z-.91)/.61))
            low=min(1,max(0,(.86-z)/.65))
            step=(.18 if y>0 else -.155)*low
            if o.name.startswith(('Woven','Tassel','Ferrule')):
                step=-.12*min(1,max(0,(1.53-z)/.33))-.11*low
            v.co=(x0+d*(x+step)+(.255 if vi else .086)*f,y0+d*y,z-(.064 if vi else .008)*f)
    head=next(o for o in body.objects if o.type=='EMPTY')
    center=V((-.16,.36,1.547) if vi else (1.21,0,1.541))
    R=Euler((-.07,-.055,-.29) if vi else (.04,.084,pi+.045)).to_matrix()
    portrait_parts=set()
    for o in head.instance_collection.objects:
        piece=mesh(o.name,[center+R@(v.co*head.scale.x) for v in o.data.vertices],
                   [p.vertices[:] for p in o.data.polygons],list(o.data.materials))
        portrait_parts.add(piece)
        if o.name.startswith('Face'):
            for f in piece.data.polygons:f.material_index=2
    if vi:
        arm((-.264,.175,1.326),(-.12,.085,1.084),(-.048,.23,1.289),(-.48,.32,.84),(0,1,0),linen)
        arm((-.26,.532,1.32),(.004,.431,1.204),(.239,.305,1.304),(.46,-.13,.88),(0,1,0),linen)
    else:
        weapon()
        arm((1.197,.122,1.301),(.886,.038,1.303),(.593,-.133,1.34),(-.95,0,-.29),(0,1,0),ink,True)
        arm((1.201,-.126,1.304),(1.211,-.296,1.051),(.997,-.183,1.213),(-.8,0,-.59),(0,1,0),plum,True)
    rows=[]
    for ob in col.objects:
        m=ob.data
        wind(ob)
        offsets=np.zeros((len(m.vertices),12),'f4')
        if m.shape_keys:
            for k,key in enumerate(list(m.shape_keys.key_blocks)[1:]):
                for i,v in enumerate(m.vertices):
                    x,y,z=key.data[i].co-v.co
                    offsets[i,3*k:3*k+3]=(x,z,-y)
        # Tag the whole head so hair, ear jewellery and face pivot together.
        tag=4 if vi and ob in portrait_parts else (1 if vi else 2)
        m.calc_loop_triangles()
        colors=[np.maximum(mat.diffuse_color[:3],0)**.455 for mat in m.materials]
        for tri in m.loop_triangles:
            for i in tri.vertices:
                x,y,z=m.vertices[i].co
                rows.append((x,z,-y,*colors[tri.material_index],*offsets[i],tag))
    parts[label]=np.array(rows,'f4')
    col.asset_mark()
    B.data.collections.remove(body)
np.savez_compressed(here/'confrontation.npz',**parts)
for area in B.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.region_3d.view_location=(.3,0,1)
        area.spaces.active.region_3d.view_distance=3
        area.spaces.active.region_3d.view_rotation=Euler((1.45,0,0)).to_quaternion()
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(out/'Confrontation.blend'))
