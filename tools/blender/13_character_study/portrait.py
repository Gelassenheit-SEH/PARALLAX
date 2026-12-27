# Executed in study.py's geometry namespace.
from mathutils.bvhtree import BVHTree
white=palette('Opal','f2e8df',.02)
black=palette('Kohl','160f21',.01)
rose=palette('Lip','983f54',.03)
shadow=palette('Umber','633347',.03)
ice=palette('Iris','4386ac')
def features(face,vi,mood):
    sad=mood=='Reunion'
    tense=mood=='Alarm'
    tree=BVHTree.FromPolygons([v.co for v in face.data.vertices],[p.vertices[:] for p in face.data.polygons])
    def pt(y,z,d=0):
        x=tree.ray_cast((.3,y,z),(-1,0,0))[0].x
        return V((x+d,y,z))
    for j in [-1,1]:
        worry=sad or (vi and tense)
        gaze=(-.005 if vi else .006) if sad else (-.004 if vi else .008) if tense else (-.002 if vi else .003)
        width=.025 if vi else .028
        def eye(t,v):
            y=j*(.044+width*t)
            a=max(0,1-t*t)**.85
            tilt=-.002 if worry else .007 if tense else .004
            top=(.010 if vi else .012)-(.003 if tense and not vi else 0)
            bottom=.007 if worry else .007 if vi else .011
            z=-.005+t*tilt+a*v*(top*(1-.29*t) if v>0 else bottom*(1+.12*t))
            return pt(y,z,.001+.006*a*(1-.44*v*v))
        vs=[];fs=[];ids=[]
        for i in range(41):
            for k in range(17):
                p=eye(i/20-1,k/8-1)
                vs.append(p)
                if i*k:
                    n=len(vs)-1
                    f=(n-18,n-1,n,n-17)
                    fs.append(f if j>0 else f[::-1])
                    q=sum((vs[l] for l in f),V())/4
                    r=math.hypot(q.y-j*.043-gaze,q.z+(.005 if vi else .002))
                    ids.append((4 if k>12 else 0) if r>.0124 else 1 if r>.011 or r<.0077 else 2 if q.z<-.005 else 3)
        o=mesh('Inlaid eye',vs,fs,[white[1],black[2],ice[2],iron[1],white[0]])
        for p,i in zip(o.data.polygons,ids):p.material_index=i
        oval('Catchlight',eye((j*(gaze-.004)-.001)/width,.32)+V((.001,0,0)),(.0014,.002,.0018),white)
        strand('Lash wing',[eye(.62,1),eye(.94,1),pt(.077*j,eye(1,1).z+.004,.001)],[.002,.002,.0002],black)
        if not vi:
            strand('Lower lid',[eye(i/8,-1)+V((0,0,-.003)) for i in range(-5,8)],[.002*sin(pi*i/12)+.00015 for i in range(13)],shadow)
        for v in [-1,1]:
            path=[eye(i/8-1,v) for i in range(17)]
            strand('Eyelid',path,[.0006+sin(pi*i/16)**.6*(.0024 if v>0 else .00065) for i in range(17)],black if v>0 else shadow)
        strand('Brow',[pt(j*y,h+(.003*j if worry else 0),.002) for y,h in zip([.014,.023,.052,.067,.079],
            [.032,.031,.022,.023,.018] if sad else [.009,.011,.026,.029,.024] if tense and not vi else [.027,.029,.025,.023,.014] if tense else ([.014,.016,.024,.025,.021] if vi else [.019,.021,.034,.032,.021]))],[.001,.007 if vi else .0055,.005,.003,.0003],black)
        oval('Nostril',pt(.011*j,-.043,.001),(.002,.004,.0017),shadow)
    for s in [-1,1]:
        path=[]
        for i in range(-8,9):
            t=i/8
            z=-.073-.002*t*t+(.002 if sad else 0)*s*(1-t*t)
            if s>0:z+=.003*math.sin(abs(t)*pi)
            path.append(pt(.032*t,z+.003*s,.003))
        strand('Lip',path,[.0004+(.005 if s>0 else .006)*(1-(i/8)**2) for i in range(-8,9)],rose)
    strand('Lip seam',[pt(.004*i,-.073-.002*(i/8)**2,.006) for i in range(-8,9)],[.0002+(.002 if sad else .0009)*(1-(i/8)**2) for i in range(-8,9)],black)
    if sad and not vi:
        strand('Tear',[pt(-.051,-.014-i*.004,.002) for i in range(10)],[.0011]*10,ice)
    if vi:
        strand('Nose ring',[pt(-.014-.004*cos(i*.35),-.037+.006*sin(i*.35),.002) for i in range(13)],[.0014]*13,iron)
        swept_hair()

def swept_hair():
    # Layered curved locks, widening at the crown and tapering beyond the temple.
    for i in range(6):
        u=i/5
        ctrl=[V(p) for p in [(-.052,-.064,.115),(.08,-.077,.173-.057*u),(.18,.037,.137-.094*u),(.098,.108,.074-.089*u),((.018,.044,.03,.072,.041,.067)[i],(.089,.118,.128,.101,.156,.14)[i],(.121,.102,.069,.041,.003,-.018)[i])]]
        def curve(t):
            q=ctrl
            while len(q)>1:q=[a.lerp(b,t) for a,b in zip(q,q[1:])]
            return q[0]
        strand('Silk',[curve(k/15) for k in range(16)],[.0006+.035*(1-k/15)**.63*(1+.54*sin(k*pi/10)) for k in range(16)],red if i==4 else pink,9)
    strand('Side lock',[(.089,.057,.085),(.111,.084,.043),(.091,.102,-.012),(.075,.107,-.066),(.089,.097,-.106)],[.026,.024,.014,.009,.0003],red)
def proportion(body,vi):
    lift=.105 if vi else .122
    for o in body.objects:
        if o.type=='EMPTY':
            o.location.z+=lift-(.041 if vi else .021)
            o.scale*=.91
        else:
            leg=o.name.startswith(('Boot','Trouser leg','Pinstripe','Knee','Buckle','Sole','Laces','Calf'))
            for v in o.data.vertices:
                if v4 and not vi and not leg and not o.name.startswith(('Woven','Ferrule','Tassel','Neck','Choker')):
                    # Narrow the shoulder girdle, with space for wrists beside the hips.
                    t=min(1,max(0,(v.co.z-.93)/.36))
                    if o.name.startswith(('Upper arm','Shoulder','Cloud scroll','Glove','Wrap')):
                        v.co.y*=.745+.255*min(1,max(0,(1.32-v.co.z)/.51))
                    else:v.co.y*=1-.255*t*t*(3-2*t)
                    v.co.z-=.019*t*min(1,abs(v.co.y)/.15)
                if vi and not leg:
                    # Relax outward below the elbows while drawing the shoulders inward.
                    v.co.y*=.692+.254*min(1,max(0,(1.36-v.co.z)/.55))
                    if o.name.startswith(('Lapel','Hood')):v.co.z-=.021
                    if o.name.startswith(('Upper arm','Shoulder','Stud')):
                        v.co.z-=.032*min(1,max(0,(v.co.z-1.2)/.15))
                    if o.name.startswith('Shoulder'):v.co.y*=.97
                if o.name.startswith('Neck'):v.co.y*=.85
                v.co.z+=lift*(min(1,max(0,(v.co.z-.15)/.666)) if leg or o.name.startswith(('Woven','Ferrule','Tassel')) else 1)
                if o.name.startswith(('Woven','Ferrule','Tassel')):v.co.y*=.68



def collapsed_hood():
    # Drape over the already fitted jacket. Sample its back at each fold.
    coat=next(o for o in col.objects if o.name=='Jacket')
    tree=BVHTree.FromPolygons([v.co for v in coat.data.vertices],[p.vertices[:] for p in coat.data.polygons])
    rows=[]; faces=[]
    for i,(z,width,sag,depth) in enumerate([
            (1.516,.093,.028,.007),(1.503,.104,.035,.019),
            (1.475,.102,.046,.008),(1.437,.087,.048,.015),
            (1.393,.063,.034,.011),(1.348,.018,.008,.004)]):
        row=[]
        for k in range(13):
            u=k/6-1
            y=width*u
            h=z-sag*(1-abs(u)**1.6)
            hit=tree.ray_cast((-.4,y,h),(1,0,0))[0]
            x=hit.x if hit else -.088
            row.append((x-.004-depth*(1-.55*abs(u))-.003*cos(3*pi*u),y,h))
            if i and k:
                a=i*13+k
                faces.extend([(a-14,a-13,a),(a-14,a,a-1)])
        rows.append(row)
    cloth=mesh('Hood | folded cloth',sum(rows,[]),faces,ink)
    for f in cloth.data.polygons:f.material_index=2
    strand('Hood | bound edge',rows[0],[.005]*13,ink)
    for k in [0,-1]:
        strand('Hood | side seam',[row[k] for row in rows],[.004]*6,ink)
