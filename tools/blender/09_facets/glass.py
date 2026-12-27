"""Blender background build. Local coordinates follow the chair and doorway."""
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
study=here.parent/'13_character_study/study.py'
source=study.read_text(encoding='utf8')
exec(source[:source.index('v4=')]+source[source.index('draft='):source.index('if v2:exec')])
out=here.parents[1]/'output'/'09_facets'
out.mkdir(exist_ok=True,parents=True)
teal=palette('Petrol','075473')
ocean=palette('Tide','0887ac')
wine=palette('Wine','731536')
auburn=palette('Carmine','cb2147')
cotton=palette('Canvas','d6ab74')
vest=palette('Leather','49303b')
slate=palette('Slate','3a4256')
rasp=palette('Cuff','933455')
brass=palette('Pins','dc9656',.65)
boot=palette('Boot','51323a')
stone=palette('Hex','23ddff')
def P(p):
    x,h,z=p
    return V((x,-z,h))
def line(name,pts,rs,m,n=9):
    return strand(name,[P(p) for p in pts],rs,m,n)
def ball(name,p,r,m):
    return oval(name,P(p),(r[0],r[2],r[1]),m)
def band(name,a,b,r,m,end=None):
    tube(name,P(a),P(b),r,m,end,10)
def body(name,rows,m):
    loft(name,[(x,-z,h,w,d) for x,h,z,w,d in rows],m,12)

def head(center,vi,neutral=False):
    # Broad cheek and chin planes. No eyes, nose, lips or drawn expression.
    scale=1.05 if vi else .93
    R=Euler((.04,.28 if vi else .145,-.52 if vi else -.12)).to_matrix()
    if neutral:R=Euler((0,0,0)).to_matrix()
    def H(p):return P(center)+R@(scale*P(p))
    def lock(pts,rs,m,name='Fringe'):
        strand(name,[H(p) for p in pts],[scale*r for r in rs],m,8)
    def shape(name,p,r,m):
        oval(name,H(p),[v*scale for v in r],m,R.to_euler())
    flesh=skin if vi else pale
    rows=[(.076,-.153,.038,.047),(.057,-.125,.079,.078),
          (.021,-.064,.119,.117),(0,.016,.141,.131),
          (-.014,.101,.14,.128),(-.026,.155,.098,.097)]
    face=loft('Blank porcelain', [(*H((x,h,0)),a*scale,b*scale) for x,h,a,b in rows],flesh,10,R)
    for f in face.data.polygons:f.material_index=2
    for j in (-1,1):
        shape('Ear',(-.01,-.038,j*.127),(.024,.018,.039),flesh)
    shape('Crown',(-.039,.066,0),(.166,.151,.158),wine if vi else teal)
    if vi:
        # Swept crest, tapered tufts and the small tied section at the nape.
        for j in range(-3,4):
            u=j/3
            lock([(.118-.056*u*u,.105-.045*u*u+.014*sin(j*2),u*.104-.042),(.123-.04*u*u,.151-.061*u*u,u*.102-.029),(.068,.193-.089*u*u,u*.112-.012),
                  (-.035,.207-.092*u*u+.009*cos(j),u*.124+.014),(-.156,.172-.076*u*u,u*.11),
                  (-.237+.018*sin(j),.106-.07*u*u,u*.085)],[.011,.036,.051,.055,.042,.002],pink if j in (-1,2) else auburn)
        for j in (-1,1):
            for k in range(3):
                lock([(.091-.009*k,.017+.032*k,j*.102),(.019,.021+.041*k,j*.131),
                      (-.114,.014+.041*k,j*.132),(-.191,-.04+.057*k,j*.091)],
                     [.002,.021,.031,.006],wine if k==0 else auburn)
        lock([(-.145,.041,0),(-.202,-.011,0),(-.225,-.09,0),(-.26,-.125,0)],
             [.072,.055,.04,.006],auburn,'Tied hair')
        tube('Tie',H((-.197,-.004,0)),H((-.205,-.03,0)),.061,vest)
    else:
        for j in range(-3,4):
            u=j/3
            lock([(-.112,.147,.072*u),(-.026,.191-.042*u*u,.116*u),
                  (.081,.155-.026*u*u,.124*u),(.129,.089-.024*u*u,.112*u),
                  (.136,.032-.021*u,.102*u+.028)],
                 [.016,.033,.042,.029,.002],ocean if j in (-2,1) else teal)
        for j in (-1,1):
            lock([(-.073,.143,j*.083),(.037,.086,j*.136),(.061,-.016,j*.137),(.026,-.096,j*.122)],
                 [.038,.04,.028,.002],teal)
            for k in range(2):
                tube('Brass hairpin',H((-.06,.008+k*.026,j*.155)),H((.04,.032+k*.026,j*.157)),.006,brass)
        for k in range(3):
            path=[]
            for i in range(56):
                u=i/55
                a=2*pi*(3.75*u+k/3)
                path.append((-.149-.15*(1-(1-u)**3)+.025*u*u+.021*cos(2*a),.006-.52*u,.034*sin(a)))
            lock(path,[.033-.016*i/55 for i in range(56)],ocean if k==0 else teal,'Short plait')
        tube('Braid band',H((-.278,-.491,0)),H((-.274,-.523,0)),.047,brass)
        lock([(-.274,-.52,0),(-.276,-.57,0),(-.264,-.63,0)],[.022,.034,.002],teal,'Tassel')

def leg(h,k,a,toe,width,cloth):
    h,k,a,toe=map(V,(h,k,a,toe))
    line('Trousers',[h,h.lerp(k,.39),h.lerp(k,.82),k,k.lerp(a,.25),k.lerp(a,.83),a],
         [width*f for f in (1.,1.04,.83,.78,.8,.53,.48)],cloth,10)
    ball('Knee',k,(width*.81,)*3,cloth)
    band('Boot cuff',a,a.lerp(k,.35),width*.71,boot,width*.79)
    band('Ankle strap',a.lerp(k,.24),a.lerp(k,.31),width*.8,vest)
    f=(toe-a);f.y=0;f.normalize()
    s=V((-f.z,0,f.x))
    for y,r,m in [(-.81,.21,ink),(-.37,.51,boot)]:
        pts=[a+f*width*t+V((0,y*width,0)) for t in (-.58,-.27,.45,1.33,1.58)]
        vs=[]
        for i,p in enumerate(pts):
            for j in range(8):
                v=p+width*(s*cos(j*pi/4)*(.5 if i in (0,4) else .71)+V((0,r*sin(j*pi/4),0)))
                vs.append(P(v))
        mesh('Boot',vs,[(8*i+j,8*i+(j+1)%8,8*i+(j+1)%8+8,8*i+j+8) for i in range(4) for j in range(8)]+[tuple(range(8)),tuple(range(32,40))],m)
    for u in (.36,.7):
        p=a+width*(u*f+V((0,.117,0)))
        band('Laces',p-.35*width*s,p+.35*width*s,.008,cotton)

def arm(a,b,w,vi):
    a,b,w=map(V,(a,b,w))
    r=.071 if vi else .049
    m=cotton if vi else slate
    ball('Shoulder',a,(1.23*r,)*3,m)
    band('Bicep',a,b,r,skin if vi else pale,.82*r)
    band('Sleeve',a,a.lerp(b,.37),1.26*r,m,1.17*r)
    band('Hem',a.lerp(b,.34),a.lerp(b,.43),1.22*r,vest if vi else rasp)
    ball('Elbow',b,(.88*r,)*3,skin if vi else ink)
    line('Forearm',[b,b.lerp(w,.22),w],[.85*r,.94*r,.62*r],linen if vi else ink)
    for j in range(6 if vi else 2):
        u=.83-j*.142
        band('Tape',b.lerp(w,u),b.lerp(w,u+.111),r*(1.09-.43*u),linen if vi else plum,r*(1.055-.43*u))

def hand(w,p,f,side,vi):
    w,p,f,side=map(V,(w,p,f,side))
    m=skin if vi else pale
    band('Palm',w,p,.041 if vi else .03,m,.049 if vi else .037)
    for j in range(4):
        q=p+side*(j-1.5)
        line('Fingers',[q-f*.25,q+f*.52,q+f*(1-.07*abs(j-1.5))+V((0,-.012,0))],[.013,.011,.008],m,6)
    band('Thumb',p-f*.47+side*1.3,p+side*2.38+f*.26,.016,m,.01)


bronze=palette('Ochre','ae603f')
coal=palette('Jet','302236')
hide=palette('Hide','784136')
def mylo_head(center,angle=0):
    R=Euler((0,.09,angle)).to_matrix()
    def H(p):return P(center)+R@P(p)
    face=loft('Jaw',[(*H((x,y,0)),a,b) for x,y,a,b in [
        (.082,-.181,.043,.047),(.05,-.131,.089,.091),(.013,-.046,.139,.132),
        (0,.069,.148,.134),(-.015,.15,.114,.107)]],bronze,9,R)
    for f in face.data.polygons:f.material_index=2
    oval('Undercut',H((-.047,.086,0)),(.166,.152,.136),coal,R.to_euler())
    for j in (-1,1):
        oval('Ear',H((-.013,-.027,.134*j)),(.031,.021,.054),bronze)
        strand('Sideburn',[H((x,y,j*.123)) for x,y in [(-.084,.108),(.042,.067),(.035,-.046)]],[.049,.038,.003],coal)
    for j in range(-3,4):
        u=j/3
        strand('Crest',[H(p) for p in [(.105,.08,.103*u),(.034,.174-.047*u*u,.12*u),
            (-.083,.234-.071*u*u,.124*u),(-.22+.039*sin(3*u),.334-.112*u*u+.037*cos(j*3),.203*u)]],
            [.024,.066,.053,.002],coal if j%3 else vest)
