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
        def eye(t,v):
            y=j*(.044+.026*t)
            a=max(0,1-t*t)**.78
            z=-.005+t*(.006 if tense and not vi else .002)+a*((.009 if vi else .012)*v+.001)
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
                    r=math.hypot(q.y-j*.042-(.004 if tense and not vi else 0),q.z+.003)
                    ids.append(0 if r>.012 else 1 if r>.0107 or r<.0074 else 2 if q.z<-.004 else 3)
        o=mesh('Inlaid eye',vs,fs,[white[2],black[2],ice[3],iron[2],white[1]])
        for p,i in zip(o.data.polygons,ids):p.material_index=i
        oval('Catchlight',eye(-.16*j+(.15*j if tense and not vi else 0),.45)+V((.001,0,0)),(.0016,.0024,.0024),white)
        for v in [-1,1]:
            path=[eye(i/8-1,v) for i in range(17)]
            strand('Eyelid',path,[.0006+sin(pi*i/16)**.6*(.0022 if v>0 else .00065) for i in range(17)],black if v>0 else shadow)
        strand('Brow',[pt(j*y,h,.002) for y,h in zip([.014,.023,.052,.067,.079],
            [.032,.031,.022,.023,.018] if sad else [.009,.011,.026,.029,.024] if tense and not vi else [.027,.029,.025,.023,.014] if tense else [.019,.021,.031,.029,.021])],[.001,.006,.005,.003,.0003],black)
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
        for i in range(3):
            strand('Windswept',[ (.066,-.062,.122),(.119,-.019,.113-i*.008),(.139,.048,.082-i*.013),(.108,.112,.062-i*.022),(.067,.16+.014*i,.072-i*.029)],[.018,.032,.032,.019,.0006],pink if i!=1 else red)
def proportion(body,vi):
    lift=.105 if vi else .122
    for o in body.objects:
        if o.type=='EMPTY':
            o.location.z+=lift-(.041 if vi else .021)
            o.scale*=.91
        else:
            leg=o.name.startswith(('Boot','Trouser leg','Pinstripe','Knee','Buckle','Sole','Laces','Calf'))
            for v in o.data.vertices:
                if o.name.startswith('Neck'):v.co.y*=.85
                v.co.z+=lift*(min(1,max(0,(v.co.z-.15)/.666)) if leg or o.name.startswith(('Woven','Ferrule','Tassel')) else 1)
                if o.name.startswith(('Woven','Ferrule','Tassel')):v.co.y*=.68
