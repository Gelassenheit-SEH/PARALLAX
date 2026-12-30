"""Two seats. The wooden one only exists along the calibrated sightline."""
from .facets import *

SPANS=[(.42,.66),(.63,.54),(.84,.37),(.77,.22),
       (.67,.085),(.55,-.03),(.44,-.15),(.28,-.20)]

def wing_root(j):
    h=1.83-.078*j
    d=.46-.54*cos(1.63)
    h,d=crest(h,d)
    return V([.83*sin(1.63),h,d])

def crest(h,d):
    u=min(1.,(h-1.05)/.87)
    d+=.44*u*u*(3-2*u)*max(0.,1.-max(0.,d-.14)*1.9)
    return 1.05+.83*(h-1.05),d

def build(quad,box,x,z,broken):
    m=Mesh(quad)
    eye=7*z+1.32*up
    origin=-2.75*z
    def at(u,h,d=0,k=1):
        if not broken and h>1.05:
            # Curve the crest forward into reach, preserving the seat and arms.
            h,d=crest(h,d)
        return eye+k*(origin+x*u+up*h+z*d-eye)
    def rail(path,r,c):
        m.wire([at(*p) for p in path],r,c)
    def block(u,h,d,w,b,l,c,k=1):
        box(at(u,h,d,k),x*w*k/2,up*b*k/2,z*l*k/2,c)
    # Painted strokes have a unique colour signature for independent illumination.
    def paint(paths,color,k=1,depth=.069,width=.022):
        for line in paths:
            for i,((a,b),(e,f)) in enumerate(zip(line,line[1:])):
                d=V([e-a,f-b])
                t=d/(np.linalg.norm(d)+1e-8)
                u=width*(x*t[0]+up*t[1])
                v=width*(x*t[1]-up*t[0])
                p=at(a,b,depth,k)-.52*u
                q=at(e,f,depth,k)+.46*u
                quad(p+v,p-v,q-v*.85,q+v*.85,color)

    if not broken:
        # A plum velvet cushion within a bowed, fan-shaped cast iron frame.
        def oval(h,r,t):
            return (1.12*r*cos(t),h,.414+.89*r*sin(t))
        profile=[(.365,0),(.38,.44),(.46,.50),(.535,.47),(.56,.37),(.565,0)]
        m.join([[at(*oval(h,r,i*tau/32)) for i in range(32)] for h,r in profile],
               V([.45,.19,.30]))
        for h,r in [(.39,.458),(.514,.482)]:
            rail([oval(h,r,t) for t in np.linspace(0,tau,33)],.012,brass)
        for s in (-1,1):
            # Palm rests terminate just behind the relaxed, hanging fingers.
            rail([(s*.41,.46,.2),(s*.435,.903,.38),(s*.46,.89,.675),(s*.46,.85,.71),(s*.42,.46,.63)],
                 [.032,.041,.038,.025,.032],iron)
            rail([(s*.435,.935,.38),(s*.46,.923,.675)],.012,brass)
            for dz in (.16,.65):
                rail([(s*.43,0,dz),(s*.39,.11,dz),(s*.36,.30,dz),(s*.38,.45,dz)], [.041,.026,.046,.05],iron)
                m.bead(at(s*.43,.044,dz),(.048,.035,.048),brass)
            def fan(t,h):
                return (s*.83*sin(t),h,.46-.54*cos(t))
            rail([fan(t,.455) for t in np.linspace(.49,.84,12)],.032,iron)
            rail([(s*.49,.43,.214),fan(.84,.455),fan(.91,.56)],.028,brass)
            rail([fan(t,2.48-.59*(t/1.7)**1.65) for t in np.linspace(0,1.7,28)],.042,brass)
            rail([fan(t,2.42-.59*(t/1.7)**1.65) for t in np.linspace(0,1.7,28)],.013,iron)
            for j in range(5):
                u=j/4
                rail([fan(.49+.35*u+.86*u*v+.18*sin(pi*v),.455+v*(1.94-.53*u)) for v in np.linspace(0,1,19)],.023 if j in (0,4) else .013,brass if j%2==0 else iron)
            for j in range(2):
                rail([fan(.92+.29*(1-t*.84)*cos(t*8),1.04+.6*j+.30*(1-t*.84)*sin(t*8)) for t in np.linspace(0,1,29)],.012,brass)
            # Nested tracery, with pointed lancets and small cast bosses.
            for j in range(2):
                h=1.04+.60*j
                for side in (-1,1):
                    rail([fan(.92+side*.345*sin(t)**1.35,h+.36*cos(t))
                          for t in np.linspace(0,pi,23)],.009,iron)
                m.bead(at(*fan(.92,h+.36)),(.027,.05,.026),brass)
            # Curl each inner brace back into the arch.
            for j in range(3):
                h=.83+.44*j
                rail([(s*(.327+.119*(1-t*.86)*sin(7*t)),h+.186*(1-t*.86)*cos(7*t),.055)
                      for t in np.linspace(0,1,28)],.009,brass)
            for side in (-1,1):
                rail([(s*(.315+side*.047*sin(t)),.55+1.4*t/pi,.02+.02*sin(t))
                      for t in np.linspace(0,pi,24)],.011,brass)
            # Folded flight feathers. Split the vanes at a raised central ridge.
            def feather(a,b,w,tone):
                axis=b-a
                v=up*abs(axis@x)-s*x*(axis@up)
                v/=np.linalg.norm(v)
                def ridge(t):return a+axis*t+v*w*.48*sin(pi*t)
                for side in (-1,1):
                    last=None
                    for t,k in [(0,0),(.29,.78),(.48,1),(.56,.56),(.57,.88),(.74,.61),(1,0)]:
                        mid=ridge(t)
                        edge=mid+side*v*w*k-z*w*.68*k
                        if last is not None:
                            quad(*last,edge,mid,tone*(1.16 if side==1 else .73)*(.7+.45*t))
                        last=(mid,edge)
                m.wire([ridge(t)+z*.002 for t in (0,.25,.5,.75,1)],
                       [.009,.008,.006,.004,.001],V([.48,.405,.55]))
            for j,(span,rise) in enumerate(SPANS):
                u,h,d=wing_root(j)
                a=origin+s*x*u+up*h+z*d
                b=a+x*s*span+up*rise-z*(.27+.075*sin(j))
                feather(a,b,.083,V([.27,.277,.336])*(1+.13*cos(j*4)))
                feather(a+z*.047,a+.56*(b-a)+z*.07-up*.036,.061,V([.39,.306,.272]))
                m.bead(a+z*.048,(.023,.023,.016),brass)
            rail([(s*.36,.46,.02),(s*.33,1.59,0),(s*.29,1.94,0),(s*.16,2.045,0),(0,2.07,0)],.033,brass)
        for i in range(-10,10):
            def edge(j,h):return at(j*.044,h-.19*(j/10)**2,.123)
            quad(edge(i,2.08),edge(i+1,2.08),edge(i+1,2.48),edge(i,2.48),iron)
        # Oblique magenta brushwork.
        letters=[[(-.58,2.39),(-.26,2.32),(-.31,2.02),(-.43,2.00),(-.5,2.11)],
                 [(-.21,2.29),(-.13,2.00)],[(-.235,2.42),(-.219,2.39)],
                 [(-.05,2.01),(-.105,2.37),(.16,2.06),(.12,2.43)],
                 [(.2,2.37),(.51,2.02)],[(.21,1.96),(.55,2.48)]]
        paint(letters,[.88,.011,.83],depth=.132,width=.044)
        for u,h in [(-.34,2.02),(-.08,2.11),(.25,2.03),(.47,2.08)]:
            paint([[(u,h),(u-.014,h-.11)]],[.88,.011,.83],depth=.13,width=.007)
        return

    rng=np.random.default_rng(71)
    wooden=V([.415,.278,.187])
    for s in (-1,1):
        for d,top in [(0,2.23),(.72,.55)]:
            for i in range(5):
                block(s*.49,(i+.5)*top/5,d,.092,top/5,.09,wooden*.72,1+rng.uniform(-.05,.05))
        for j in range(2):
            k=1+rng.uniform(-.06,.06)
            h=1.21+.38*j
            block(s*.25,h,0,.5,.165,.076,wooden*(.69+.10*j),k)
            block(s*.25,h+.077,.037,.5,.012,.011,wooden*.96,k)
            m.bead(at(s*.422,h,.044,k),(.021,.021,.013),iron)
    for i,delta in enumerate([-.87,.69,-.56,.90,-.77]):
        block((i-2)*.22,.475,.35,.22,.17,.91,wooden,1+delta/9.75)
    # Slice the sign into six depths, cutting a real heart out above W.
    def plank(a,b,k,lo,hi):
        def face(t,d):return [at(a,lo(a),d,t),at(b,lo(b),d,t),at(b,hi(b),d,t),at(a,hi(a),d,t)]
        front,back=face(k,.045),face(k,-.045)
        quad(*front,wooden)
        quad(*back,wooden*.55)
        for i in (0,2):quad(front[i],front[i+1],back[i+1],back[i],wooden*.63)
    def low(x):return 2.01-.12*x*x
    def high(x):return 2.69-.66*x*x
    def bottom(x):return 2.31+abs(x+.115)*1.08
    def top(x):return 2.476+.062*sin(abs(x+.115)*pi/.111)
    pink=[1.,.012,.58]
    strokes=[
        [[(-.538,1.98),(-.555,2.337)],[(-.593,2.29),(-.477,2.38),(-.426,2.34),(-.418,2.24),(-.465,2.18),(-.55,2.17)]],
        [[(-.342,2.39),(-.38,2.32),(-.37,2.15),(-.335,2.09),(-.282,2.11),(-.25,2.21),(-.266,2.35),(-.342,2.39)]],
        [[(-.233,2.37),(-.167,2.105),(-.105,2.19),(-.054,2.077),(.027,2.325)]],
        [[(.077,2.1),(.091,2.44)],[(.085,2.4),(.186,2.35),(.201,2.229),(.152,2.13),(.077,2.1)]],
        [[(.396,2.316),(.269,2.36),(.242,2.082),(.37,2.033)],[(.26,2.202),(.36,2.187)]],
        [[(.447,2.0),(.478,2.303),(.563,2.299),(.588,2.236),(.545,2.171),(.464,2.161),(.574,1.989)]]]
    edges=[-.66,-.408,-.24,.05,.222,.412,.66]
    for i,lines in enumerate(strokes):
        k=1+((i-2.5)*.087-.23)/9.75
        for a,b in zip(np.linspace(edges[i],edges[i+1],33),np.linspace(edges[i],edges[i+1],33)[1:]):
            if abs((a+b)/2+.115)<.11:
                plank(a,b,k,low,bottom)
                plank(a,b,k,top,high)
            else:plank(a,b,k,low,high)
        # Split grain crosses several boards at the alignment angle.
        for j in range(2):
            path=[]
            for u in np.linspace(edges[i],edges[i+1],13):
                h=2.122+.214*j-.118*u*u+.011*sin(u*15+j)+.004*cos(53*u)
                if i==2 and j==1:h=min(h,bottom(u)-.013)
                path.append((u,h))
            paint([path],wooden*.33,k,.047,.004 if j==0 else .007)
        paint(lines,pink,k,width=.014)
        if i==1:
            paint([[(-.348,2.264),(-.345,2.304)],[(-.307,2.263),(-.309,2.304)],
                   [(-.346,2.2),(-.324,2.172),(-.299,2.18),(-.285,2.211)]],pink,k,width=.009)
        if i in (0,5):
            for h in (2.087,2.26):m.bead(at(-.62 if i==0 else .62,h,.052,k),(.018,.018,.014),iron)

class Mantle:
    """Paired articulated ribs. Each knuckle carries the next length of steel."""
    def __init__(self,quad,x,z):
        self.x,self.z=x,z
        self.bones=[]
        verts=[]
        zero=np.zeros(3)
        def face(a,b,c,d,color):
            verts.extend((a,b,c,a,c,d))
            quad(zero,zero,zero,zero,color)
        for side in (-1,1):
            for row in range(13):
                f=row/12
                gap=row//2
                w=.35 if row%2==0 else .65
                base=(1-w)*wing_root(gap)+w*wing_root(gap+1)
                span,rise=(1-w)*V(SPANS[gap])+w*V(SPANS[gap+1])
                last=None
                for j,length in enumerate((.155,.21,.27,.33,.42,.48,.84)):
                    width=(.033+.006*j)*(1-.22*f)
                    steel=V([.391,.417,.51])*(1+.1*cos(row*4))
                    bronze=V([.79,.46,.22])
                    # Flared knuckles, recessed black joint, polished cutting bevel.
                    prev=None
                    profile=[(0,.62),(.055,.88),(.115,.88),(.14,.6),(.24,.64),
                             (.42,1),(.82,.26 if j==6 else .50),(1,.008 if j==6 else .42)]
                    for i,(t,r) in enumerate(profile):
                        ring=[(t,width*r*h,width*r*d) for h,d in
                              [(1,0),(.65,.38),(.05,.62),(-.77,.27),(-1,0),(-.69,-.28),(.16,-.48),(.69,-.32)]]
                        if prev:
                            for k in range(8):
                                tint=bronze if i==2 else steel*(.29 if i==3 else 1.52 if k in (1,4) else .85)
                                face(prev[k-1],prev[k],ring[k],ring[k-1],tint)
                        prev=ring
                    # Backswept quill on the outside of the knuckle.
                    spur=(.28,.44,.56,.63,.46,.29,.14)[j]
                    tip=(.04,width*2.3*spur,spur*length)
                    root=(.15,0,0)
                    for sign in (-1,1):
                        edge=(.36,width*sign*.76,spur*length*.37)
                        face(root,edge,tip,tip,steel*(1.38 if sign>0 else .72))
                        face(edge,(.64,0,0),tip,tip,steel*.58)
                    self.bones.append((side,f,j,length,last,base,rise/span,side*(-1)**row))
                    last=len(self.bones)-1
        self.local=np.array(verts).reshape(len(self.bones),-1,3)
        self.size=len(verts)

    def pose(self,time):
        frames=[]
        ends=[]
        for side,f,j,length,last,base,tilt,weave in self.bones:
            local=1.25*time-.45*f
            u=min(1,max(0,(local-.34*j)/.63))
            u=u*u*(3-2*u)
            origin=ends[last] if last is not None else base
            # The bend and half-roll belong to the path, not the clock.
            # Keep the horizontal reach so even the lowest tips cross.
            angle=(-1.69,-1.03,-.38,.22,.82,1.23,1.57)[j]
            slope=(max(.22,tilt),.78-.53*f,.51-.41*f,.08-.25*f,
                   -.18-.29*f,-.31-.32*f,-.39-.24*f)[j]
            if j==6:
                angle+=.155*weave
                slope+=.13*weave
            tangent=V([-sin(angle),slope,cos(angle)])
            normal=V([cos(angle),0,sin(angle)])
            vertical=np.cross(tangent,normal)/np.hypot(1,slope)
            roll=pi*(0,.025,.14,.43,.76,.96,1)[j]
            vertical,normal=(vertical*cos(roll)+normal*sin(roll),
                             normal*cos(roll)-vertical*sin(roll))
            delta=tangent*length*u*(.89+.13*sin(f*3.14))
            ends.append(origin+delta)
            pts=self.local[len(frames)]@V([delta,vertical*u,normal*u])+origin
            pts[:,0]*=side
            frames.append(pts)
        q=np.vstack(frames)
        return q[:,0,None]*self.x+q[:,1,None]*up+(q[:,2,None]-2.75)*self.z
