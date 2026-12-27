from pathlib import Path
exec(Path(__file__).with_name('glass.py').read_text(encoding='utf8'))
group('Powder | At the door')
leg((0,.73,-.067),(0,.425,-.085),(-.124,.082,-.086),(.07,0,-.12),.08,slate)
leg((0,.73,.067),(.13,.425,.085),(.128,.082,.086),(.3,0,.12),.08,slate)
body('Sash',[(0,.67,0,.14,.14),(0,.788,0,.136,.138)],rasp)
body('Tunic',[(0,.73,0,.148,.147),(.036,.885,0,.116,.116),(.088,1.05,0,.14,.14),(.108,1.12,0,.105,.14),(.114,1.15,0,.08,.078)],slate)
band('Neck',(.11,1.119,0),(.202,1.294,0),.065,pale,.053)
band('Collar',(.107,1.125,0),(.123,1.161,0),.08,ink)
arm((.103,1.094,.129),(.167,.862,.185),(.406,.854,.053),False)
hand((.406,.854,.053),(.46,.869,.034),(.07,.017,-.012),(0,.016,0),False)
arm((.113,1.105,-.122),(.194,.887,-.139),(.295,1.002,-.056),False)
hand((.295,1.002,-.056),(.332,1.01,-.035),(.064,.033,0),(0,0,.016),False)
ball('Hex crystal',(.351,1.073,-.028),(.063,.061,.063),stone)
head((.214,1.313,0),False)
powder=col

group('Vi | In the armchair')
leg((-.14,.763,.115),(-.46,1.003,.278),(-.607,.63,.724),(-.8,.6,.834),.116,plum)
leg((.035,.737,.264),(-.098,.693,.636),(-.173,.126,.802),(-.37,0,.95),.12,plum)
body('Breeches',[(-.053,.637,.14,.158,.176),(-.06,.762,.14,.218,.205),(-.043,.858,.146,.157,.169)],plum)
body('Shirt',[(-.047,.825,.15,.168,.173),(.002,1.005,.16,.136,.161),(.105,1.206,.17,.178,.184),(.143,1.295,.16,.113,.138)],cotton)
for i in range(4):
    t=i*.035
    body('Waist wraps',[(t*.4-.028,.862+t,.154,.167,.177),(t*.4-.014,.894+t,.154,.163,.172)],linen)
for j in (-1,1):
    line('Vest',[(-.12,.95,.16+j*.125),(-.023,1.19,.16+j*.129),(.104,1.286,.16+j*.119),(.199,1.20,.16+j*.107),(.136,1.054,.16+j*.092)],
         [.062,.092,.071,.051,.026],vest)
    ball('Buckle',(.198,1.196,.16+j*.112),(.035,.028,.033),brass)
band('Neck',(.12,1.244,.16),(.214,1.45,.16),.09,skin,.073)
arm((.146,1.225,.019),(.613,1.012,.082),(.458,1.48,.167),True)
hand((.458,1.48,.167),(.433,1.532,.177),(-.092,.064,.042),(.003,-.009,.019),True)
arm((.087,1.237,.333),(-.096,.982,.452),(.076,.808,.552),True)
hand((.076,.808,.552),(.107,.764,.56),(.021,-.085,.021),(.021,.002,0),True)
head((.274,1.498,.16),True)
vi_seated=col
group('Mylo | On the couch')
leg((-.265,.757,.024),(.245,1.253,-.023),(.62,.858,.002),(.75,.86,.025),.113,vest)
leg((-.278,.728,.273),(.372,.787,.332),(1.012,.883,.354),(1.1,.94,.37),.115,vest)
ball('Seat',(-.29,.75,.14),(.226,.169,.207),vest)
line('Jacket',[(-.27,.746,.14),(-.6,.797,.14),(-.89,.947,.12),(-1.004,1.012,.12)],
     [.158,.155,.194,.133],hide,11)
band('Belt',(-.38,.771,.14),(-.46,.783,.14),.174,ink)
ball('Buckle',(-.41,.908,.221),(.044,.029,.048),brass)
band('Neck',(-.94,.987,.12),(-1.08,1.17,.12),.086,bronze)
band('Collar',(-.95,.989,.12),(-1.01,1.052,.12),.144,coal)
mylo_head((-1.067,1.186,.12),-.44)
for j in (-1,1):
    a,b,w=map(V,[(-.924,.99,.12+j*.163),(-.65,.831,.12+j*.264),(-.404,1.002,.145+j*.087)])
    ball('Cap',a,(.093,)*3,vest)
    line('Sleeve',[a,a.lerp(b,.56),b],[.088,.085,.067],vest)
    band('Hem',b,b.lerp(a,.19),.078,ink)
    band('Forearm',b,w,.067,bronze,.044)
    band('Bracer',b.lerp(w,.48),w,.069,coal,.052)
    band('Trim',b.lerp(w,.81),b.lerp(w,.87),.06,brass)
    ball('Glove',w,(.071,.051,.057),ink)
    for k in range(4):
        q=w+V((.035,.025-.016*k,-j*.025))
        line('Finger',[q,q+V((.049,.018,-.041*j)),q+V((.066,.005,-.065*j))],[.013,.011,.008],bronze,6)
parts={}
for c,name,x,z,a in [(powder,'Powder',-.93,4.17,1.06),(vi_seated,'Vi',1.68,-1.85,-.48),(col,'Mylo',-2,-1.32,.4)]:
    asset(c,name+' | Unheard')
    rows=[]
    for ob in c.objects:
        ob.rotation_euler.z=a
        ob.location=(x,-z,0)
        ob.update_tag()
    B.context.view_layer.update()
    for ob in c.objects:
        m=ob.data
        m.calc_loop_triangles()
        colors=[np.maximum(mat.diffuse_color[:3],0)**.455 for mat in m.materials]
        for tri in m.loop_triangles:
            for i in tri.vertices:
                X,Y,Z=ob.matrix_world@m.vertices[i].co
                rows.append((X,Z,-Y,*colors[tri.material_index],0,0,-2 if ob.name.startswith('Hex') else -1))
    parts[name]=np.asarray(rows,'f4')
np.savez_compressed(here/'childhood.npz',**parts)
for area in B.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.region_3d.view_location=(.3,-1,1)
        area.spaces.active.region_3d.view_distance=5
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(out/'Childhood.blend'))
