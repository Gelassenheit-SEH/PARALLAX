"""Build Cait at the stair landing. Blender +X forward, Z up."""
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
src=(here.parent/'13_character_study/study.py').read_text()
exec(src[:src.index('v4=')]+src[src.index('draft='):src.index('if v2:exec')])
out=here.parents[1]/'output/14_promise'
out.mkdir(parents=True,exist_ok=True)
group('Cait | Landing')
sapphire=palette('Uniform','394787')
silk=palette('Cravat','afc4db')
hair=palette('Midnight','192250')
brass=palette('Filigree','d59c55',.61)
def body(name,rows,mat):
    loft(name,[(x,0,z,w,d) for z,x,w,d in rows],mat,12)
body('Coat',[(.81,0,.137,.19),(.94,0,.147,.182),(1.09,.013,.092,.116),(1.27,.031,.132,.156),(1.376,.042,.105,.168),(1.424,.042,.082,.112)],sapphire)
body('Belt',[(1.008,0,.127,.16),(1.067,.009,.113,.142)],ink)
oval('Clasp',(.13,0,1.036),(.018,.047,.029),brass)
tube('Neck',(.04,0,1.39),(.065,0,1.556),.055,pale)
tube('Collar',(.045,0,1.403),(.05,0,1.479),.076,ink,.069)
body('Cravat',[(1.204,.165,.006,.004),(1.35,.161,.018,.074),(1.426,.115,.023,.051),(1.46,.102,.013,.043)],silk)
oval('Brooch',(.15,0,1.396),(.017,.027,.032),brass)
oval('Enamel',(.165,0,1.396),(.009,.019,.023),blue)
body('Face',[(1.489,.116,.036,.035),(1.533,.088,.077,.071),(1.606,.068,.11,.098),(1.697,.055,.1,.101),(1.74,.042,.07,.068)],pale)
for f in col.objects['Face'].data.polygons:f.material_index=2
oval('Crown',(.021,0,1.68),(.148,.124,.119),hair)
body('Fall',[(1.173,-.155,.026,.084),(1.32,-.136,.058,.133),(1.494,-.072,.075,.13),(1.68,-.039,.09,.118)],hair)
for j in (-1,1):
    def P(x,y,z):return V((x,y*j,z))
    strand('Part',[P(.092,-.028,1.762),P(.136,.046,1.727),P(.111,.1,1.659),P(.071,.111,1.539),P(.095,.12,1.405),P(.141,.121,1.307)],[.024,.039,.032,.023,.016,.001],hair)
    strand('Trim',[P(.074,.161,1.402),P(.157,.102,1.35),P(.17,0,1.195)],[.01,.011,.007],brass)
    strand('Tail',[P(.106,.07,1.013),P(.127,.109,.904),P(.113,.153,.785)],[.036,.053,.025],sapphire)
    a=P(.045,.165,1.382)
    b=P(.008,.234,1.13)
    h=P(.149 if j<0 else .056,.265,.922 if j<0 else .868)
    strand('Sleeve',[a,b],[.055,.042],pale)
    oval('Epaulette',a,(.088,.079,.072),sapphire)
    tube('Braid',a,a.lerp(b,.098),.085,brass,.083,10)
    strand('Gauntlet',[b,b.lerp(h,.38),h],[.05,.047,.029],ink)
    tube('Cuff',b,b.lerp(h,.084),.052,brass,.048)
    oval('Glove',h,(.037,.029,.058),ink)
    for k in range(4):
        p=h+V(((k-1.5)*.015,0,-.03))
        tube('Finger',p,p+V((.013,-j*.012,-.054+.006*abs(k-1))),.009,ink,.006)
    heel=P(.122*j,.124,.102)
    knee=P(.044+.085*j,.104,.508)
    strand('Leg',[P(0,.091,.91),knee],[.092,.059],ink)
    strand('Boot',[heel,heel.lerp(knee,.63),knee],[.051,.068,.063],ink)
    tube('Gaiter',knee,heel.lerp(knee,.92),.073,brass)
    oval('Toe',heel+V((.043,0,-.037)),(.131,.061,.064),ink)
    oval('Sole',heel+V((.043,0,-.087)),(.134,.064,.015),iron)
asset(col,'Cait • stair landing, +X forward')
rows=[]
for o in col.objects:
    m=o.data
    m.calc_loop_triangles()
    colors=[np.maximum(mat.diffuse_color[:3],0)**.455 for mat in m.materials]
    for t in m.loop_triangles:
        for i in t.vertices:
            x,y,z=m.vertices[i].co
            rows.append((x,z,-y,*colors[t.material_index]))
np.save(here/'cait.npy',np.array(rows,'f4'))
group('Studio')
exec(src[src.index('S.world=B'):src.index('S.camera.location=')])
S.render.resolution_x=580
cam.ortho_scale=2.05
S.camera.location=(5,-2.7,1.66)
point(S.camera,(0,0,.9))
S.render.filepath=str(out/'Cait.png')
B.ops.render.render(write_still=True)
S.render.filepath='//Cait.png'
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(out/'Cait.blend'))
