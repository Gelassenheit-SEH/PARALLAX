"""Build joint-local glass meshes and an assembled Blender character lineup."""
from pathlib import Path
exec((Path(__file__).resolve().parent.parent/'09_facets/glass.py').read_text(encoding='utf8'))
out=here.parents[1]/'output'/'10_help'
out.mkdir(exist_ok=True,parents=True)
mustard=palette('Saffron','c47d31')
smoke=palette('Smoke','909193')
oat=palette('Oak','533232')
library={}
def finish(key,offset,length=1.,scale=1.):
    rows=[]
    braid=[]
    for ob in tuple(col.objects)[finish.start:]:
        m=ob.data
        m.calc_loop_triangles()
        colors=[np.clip(np.array(mat.diffuse_color[:3])**.455,0,.89) for mat in m.materials]
        for tri in m.loop_triangles:
            for idx in tri.vertices:
                x,z,y=m.vertices[idx].co
                target=braid if ob.name.startswith(("Short plait","Braid band","Tassel")) else rows
                target.append((x*scale,y*scale/length,-z*scale,*colors[tri.material_index]))
        ob.location=P(offset)
        ob.scale=(scale,)*3
        ob['joint']=key
    if braid:library['Powder_braid']=np.asarray(braid,'f4')
    library[name+'_'+key]=np.asarray(rows,'f4')
    finish.start=len(col.objects)

for i,(name,w,L,a,l,skinmat,shirt,pants,size) in enumerate([
 ('Powder',.205,.49,.332,.38,pale,slate,slate,1),
 ('Mylo',.215,.53,.351,.441,bronze,hide,vest,.91),
 ('Vi',.243,.58,.36,.472,skin,cotton,plum,1),
 ('Claggor',.32,.61,.397,.46,skin,mustard,ink,1.07),
 ('Vander',.36,.71,.44,.538,skin,smoke,vest,1.17)]):
    group(name+' | Help')
    asset(col,name+' | articulated pieces')
    finish.start=0
    z=(i-2)*1.07
    h=2*l+.09
    H=h+L
    if name in ('Vi','Powder'):
        head((0,0,0),name=='Vi',True)
    elif name=='Mylo':
        mylo_head((0,0,0))
    else:
        v=name=='Vander'
        jaw=body('Jaw',[(.04,-.18,0,.088,.105),(.018,-.114,0,.148,.151),
            (0,.006,0,.168,.16),(-.016,.131,0,.145,.142),(-.02,.18,0,.09,.09)],skinmat)
        ball('Crop',(-.047,.094,0),(.171,.146,.178),oat)
        for j in (-1,1):
            ball('Ear',(0,-.022,j*.157),(.035,.058,.028),skinmat)
            line('Temple',[(.035,.119,j*.121),(.065,.074,j*.139),(.046,-.053,j*.149)],[.045,.042,.006],oat)
        for j in range(-2,3):
            d=j*.058
            line('Quiff',[(.12,.086,d),(.09,.182-.012*j*j,d),(-.032,.228-.016*j*j,d),(-.182,.151,d)],
                 [.029,.064,.055,.006],oat if j!=1 else hide)
        if v:
            body('Beard',[(.085,-.218,0,.058,.077),(.06,-.162,0,.121,.143),(.05,-.096,0,.121,.153)],oat)
            for j in (-1,1):
                line('Whiskers',[(.034,.008,j*.15),(.056,-.104,j*.137),(.11,-.179,j*.083)],[.02,.045,.026],oat)
    finish('head',(0,H+.105+.194*size,z),scale=size*(1.21 if name in ('Vi','Powder') else 1.09 if name=='Mylo' else 1))
    if name=='Claggor':
        band('Bridge',(.184,.012,-.11),(.184,.012,.11),.022,ink)
        for j in (-1,1):
            for x,m,r in [(.15,ink,.101),(.18,brass,.089),(.205,ocean,.073)]:
                band('Optics',(x,.012,j*.101),(x+.026,.012,j*.101),r,m)
        finish('glasses',(0,H+.105+.194*size,z),scale=size)
    band('Neck',(0,-.035,0),(0,.30,0),.38*w,skinmat,.32*w)
    finish('neck',(0,H,z),.30)
    ball('Hips',(0,0,0),(.66*w,.134,.91*w),pants)
    body('Tunic',[(0,L*y,0,w*b,w*c) for y,b,c in [(0,.65,.87),(.27,.58,.76),(.64,.73,.97),(.92,.68,1.01),(1.09,.47,.57)]],shirt)
    band('Belt',(0,L*.08,0),(0,L*.21,0),w*.82,rasp if i==0 else ink,w*.796)
    ball('Clasp',(.805*w,L*.145,0),(.018,.033,.045),brass)
    band('Collar',(0,L,0),(0,L+.066,0),w*.51,vest if i==2 else ink,w*.54)
    if i:
        for j in (-1,1):
            line('Lapels',[(x*w,y*L,d*w*j) for x,y,d in [(-.43,.55,.62),(-.34,.982,.67),(.02,1.032,.72),(.53,.87,.61),(.65,.56,.41),(.54,.22,.31)]],
                 [w*k for k in (.21,.264,.26,.205,.159,.079)],iron if i==3 else vest if i==2 else oat)
            ball('Stud',(.701*w,.85*L,.595*w*j),(.02,.024,.024),brass)
    finish('body',(0,h,z),L)
    r=w*.34
    for key,length,rad,m in [('upper',a,r,skinmat),('lower',a,r*.89,linen if i in (2,3) else ink if i<2 else skinmat),('thigh',l,.465*w,pants),('shin',l,.373*w,boot)]:
        arm=key in ('upper','lower')
        top=key in ('upper','thigh')
        line(key,[(0,-length*u,0) for u in (-.06,.18,.51,.89,1.05)],
             [rad*k for k in (.82,1.066,1,.77,.68)],m,8)
        ball('Joint',(0,0,0),(rad,)*3,m)
        if key=='upper':
            band('Sleeve',(0,0,0),(0,-a*.44,0),r*1.21,shirt,r*1.17)
            band('Hem',(0,-a*.4,0),(0,-a*.49,0),r*1.21,rasp if not i else vest)
        if key=='lower':
            for b in range(5 if m is linen else 2):
                u=.77-b*.143
                band('Wrap',(0,-a*u,0),(0,-a*(u+.126),0),rad*(1.22-.38*u),m if m is linen else hide,rad*(1.17-.38*u))
            ball('Palm',(0,-a,0),(r*.94,r*.99,r*.95),skinmat if i!=1 else ink)
            for b in range(4):
                band('Knuckle',(.52*r,-a-.54*r,(b-1.5)*.378*r),(.69*r,-a+.29*r,(b-1.5)*.378*r),r*.234,skinmat)
        if key=='shin':
            band('Cuff',(0,-l*.36,0),(0,-l*.51,0),rad*1.14,vest)
            band('Strap',(0,-l*.64,0),(0,-l*.73,0),rad,ink)
        finish(key,(0,H if arm and top else H-a if arm else h if top else h-l,z+(1.28 if arm else .52)*w),-length)
    for y,r,m in [(-.065,.022,ink),(-.005,.059,boot)]:
        body('Boot',[(.073,y+r*k,0,.183*b,.097*b) for k,b in [(-1,.94),(0,1),(1,.83)]],m)
    finish('shoe',(0,.09,z+w*.52))
    for ob in list(col.objects):
        if ob['joint'] in ('upper','lower','thigh','shin','shoe'):
            twin=ob.copy()
            twin.location.y=-2*z-ob.location.y
            col.objects.link(twin)
np.savez_compressed(here/'company.npz',**library)
for area in B.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.shading.color_type='MATERIAL'
        sp.region_3d.view_location=(0,0,1)
        sp.region_3d.view_distance=5
        sp.region_3d.view_rotation=V((-1,0,-.12)).to_track_quat('-Z','Y')
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(out/'Company.blend'))
