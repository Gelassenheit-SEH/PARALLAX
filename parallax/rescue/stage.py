from . import poses
from functools import lru_cache
from math import sin,cos,pi
import numpy as np
from .story import ease,HIT

iron='34404c'
bronze='bb7641'
ink='211e30'
skin='dc926b'
blue='1388be'

@lru_cache(None)
def rgb(s):
    return np.array(list(bytes.fromhex(s)))/255

@lru_cache(None)
def unit(n):
    if n==0:
        # Chamfered masonry, identical mesh before and after release.
        ring=np.array([[-1,-.73],[-.77,-1],[.68,-1],[1,-.64],
                       [1,.78],[.75,1],[-.72,1],[-1,.65]])
        n=8
        levels=[(-1,.82),(-.69,1),(.74,1),(1,.87)]
    elif n==4:
        ring=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
        levels=[(-1,1),(1,1)]
    else:
        a=np.arange(n)*2*pi/n
        ring=np.c_[np.cos(a),np.sin(a)]
        levels=[(-1,.31),(-.35,1),(.38,1),(1,.35)]
    pts=[np.array([(x*r,y,z*r) for x,z in ring]) for y,r in levels]
    out=[]
    for a,b in zip(pts,pts[1:]):
        for i in range(n):out.extend([a[i-1],a[i],b[i],a[i-1],b[i],b[i-1]])
    for p in (pts[0],pts[-1]):
        for i in range(1,n-1):out.extend([p[0],p[i],p[i+1]])
    return np.array(out)

class Stage:
    def __init__(self):
        self.parts=[]
        self.depth_offset=0.
    def shape(self,p,r,col,n=8,m=None):
        xyz=unit(n)*r
        if m is not None:xyz=xyz@m
        xyz=xyz+p
        if self.depth_offset:xyz[:,2]+=self.depth_offset
        if self.inside:xyz=xyz[:,[2,1,0]]*[1,1,-1]
        data=np.empty((len(xyz),6),'f4')
        data[:,:3]=xyz
        data[:,3:]=rgb(col)
        self.parts.append(data)
    def box(self,x,y,z,w,h,d,c):
        self.shape((x,y,z),(.5*w,.5*h,.5*d),c,4)
    def rod(self,a,b,r,c):
        v=np.subtract(b,a)
        h=np.linalg.norm(v)
        if h<.0001:return
        v=v/h
        u=np.array([v[1],-v[0],0]) if abs(v[2])<.95 else np.array([0,v[2],-v[1]])
        u=u/np.linalg.norm(u)
        self.shape(np.add(a,b)/2,(r,h/2,r),c,4,np.stack([u,v,np.cross(u,v)]))
    def arch(self,x,y,z,r,col):
        for j in range(16):
            a,b=j*pi/16,(j+1)*pi/16
            self.rod((x+r*cos(a),y+r*sin(a),z),(x+r*cos(b),y+r*sin(b),z),.082,col)
    def rail(self,x,z,length,y):
        for h in (.48,.84):self.box(x,y+h,z,length,.048,.06,'60767b')
        for a in np.linspace(x-length/2,x+length/2,1+int(length/.44)):
            self.box(a,y+.42,z,.06,.9,.085,iron)
            self.box(a,y+.82,z,.093,.085,.10,bronze)
    def factory(self):
        B=self.box
        for inside in (False,True):
            self.inside=inside
            B(0,-.145-.006*inside,1.6,12,.28,8,iron)
            for i in range(18):
                B(i*.56-4.8,-.039-.004*inside,2,.55,.077,6,'51403c' if inside else '324154')
            for side in (-1,1):
                x=side*3.34
                # On the exterior these wings screen the rescue on the right.
                z=-2.23 if inside else (4.32 if side<0 else 6.26)
                B(x,1.96,z,3.35,4.2,.26,'343445' if inside else '273448')
                for j in range(4):
                    u=side*(1.79+j*.76)
                    B(u,2.08,z+.17,.115,4.32,.18,'54616a')
                    for y in (.25,2.85,3.5):B(u,y,z+.29,.19,.12,.09,bronze)
                B(x,2.12,z+.15,1.23,2.53,.14,ink)
                for a in (-.38,0,.38):
                    B(x+a,2.17,z+.233,.18,1.99,.04,('73be93' if side<0 else '9967c7') if inside else '548197')
                self.arch(x,3.1,z+.25,.65,iron)
                for y in (1.45,2.14,2.8):B(x,y,z+.3,1.25,.08,.09,iron)
                if inside or side>0:self.rail(x,z+.62,2.7,0)
                else:self.rail(-4.32,z+.62,.83,0)
                self.rail(x,z+.62,2.7,3.18)
                B(x,3.15,z+.48,3.3,.13,.6,iron)
                self.rod((side*1.7,3.4,z+.42),(side*2.6,2.55,z+.42),.085,bronze)
            B(0,3.82,2.3,11,.20,.37,iron)
            for j in range(-5,6):B(j,3.97,1,.14,.21,6,bronze)
            for x in (-2.13,2.13):
                B(x,3.48,2.56,.024,.75,.024,iron)
                B(x,3.07,2.56,.19,.21,.16,'9675de' if inside else 'ffd17b')
                B(x,3.21,2.56,.32,.07,.26,iron)
        self.inside=False
        # Support the projecting bay beyond the main walkway.
        B(3.34,-.145,6.34,3.45,.28,1.5,iron)
        B(3.34,3.83,5.91,3.45,.14,1.42,iron)
        self.screen_start=sum(map(len,self.parts))
        B(0,1.92,2.17,3.39,4.1,.052,'182334')
        self.screen_end=sum(map(len,self.parts))
        self.arch(0,1.79,2.25,1.58,'586472')
        for x in (-1.54,1.54):B(x,.88,2.25,.14,1.82,.102,bronze)
        
        # Fixed return at the right jamb, behind the chair from inside.
        B(1.68,1.89,3.82,.1,3.9,3.32,'25303f')
        self.inside=True
        B(-3.43,2.06,1.75,1.36,2.54,.042,ink)
        for a in (-.4,0,.4):
            B(-3.43+a,2.08,1.788,.19,2.02,.046,'73be93')
        for y in (1.39,2.06,2.73):
            B(-3.43,y,1.83,1.39,.08,.08,iron)
        for a in (-4.23,-2.63,-2.22):
            B(a,1.94,1.79,.11,3.88,.136,'475566')
        self.arch(-3.43,3.09,1.8,.68,iron)
        self.rail(-3.58,1.977,2.71,0)
        self.inside=False
        # Far side of the open factory, edge-on in the rescue view.
        B(1.28,1.9,-4.99,7.15,3.88,.14,'242335')
        for x in (-2.,-.6,.8,2.2,3.6,4.8):
            B(x,1.92,-4.865,.125,3.86,.14,iron)
            B(x,2.89,-4.786,.164,.123,.058,bronze)
        for y in (.46,2.98,3.56):
            B(1.28,y,-4.78,7.16,.094,.12,iron)
        # Catwalk terminating at the bomb.
        for j in range(15):
            B(0,-.044,1.65+j*.232,2.64,.096,.221,'634238' if j%2 else '55392e')
        for x in (-1.35,1.35):
            B(x,.43,3.64,.045,.05,3.6,iron)
            for z in (2.1,3,4,5):B(x,.21,z,.052,.45,.06,iron)
        self.inside=True
        B(-.5,3.837,.39,2.22,.138,.145,iron)
        # Green service gallery beyond the breach, receding behind the brick lip.
        for i in range(8):
            B(0,.08*i,-2.97+.095*i,2.2,.054,.12,'53725a')
        for side in (-1,1):
            for j in range(3):
                B(side*(.68+.2*j),1.48,-2.45-.21*j,.07,3,.10,'17262b')

        B(0,1.83,-3.45,3.9,4,.18,'265346')
        for i in range(3):
            self.rod((-.99,1.75+.16*i,-3.014),(.94,2.66+.16*i,-3.014),.055,'1b3432')
        for x in (-.56,-.435):
            B(x,1.48,-2.891,.071,2.94,.102,'25443b')
            for y in (.65,1.64,2.45):
                B(x,y,-2.881,.091,.078,.13,'4a6650')
        for x in (-1.25,-.92,.92,1.25): B(x,1.7,-3.15,.13,3.6,.2,'416951')

    def chair(self):
        """Riveted restraint chair, kept in the same cutaway layer as Vander."""
        B,R,S=self.box,self.rod,self.shape
        x=-2.84
        leather='653a31'
        trim='a87947'
        B(x,.467,2.839,1.09,.097,.79,'352932')
        B(x,.551,2.858,.938,.128,.737,leather)
        B(x,.503,3.239,.97,.038,.034,trim)
        B(x,1.003,2.439,.935,1.051,.127,'492d2b')
        for i in (-1,0,1):
            B(x+.286*i,1.056,2.528,.277,.857,.098,leather)
        B(x,1.05,2.351,1,.092,.058,iron)
        B(x,1.389,2.351,1,.092,.058,iron)
        B(x,1.537,2.447,1.079,.084,.164,trim)
        for sign in (-1,1):
            a=x+.5*sign
            B(a,.799,2.456,.106,1.545,.155,iron)
            B(a,.534,3.137,.092,1.04,.105,iron)
            B(a,.203,2.81,.06,.064,.68,iron)
            B(a,1.006,2.808,.155,.083,.84,iron)
            B(a,1.057,2.873,.184,.051,.736,'864832')
            B(a,1.054,3.155,.192,.065,.073,trim)
            R((a,.514,3.117),(a,.971,2.655),.038,iron)
            for z in (2.456,3.137):
                B(a,.045,z,.17,.09,.191,ink)
            for y,z in ((.495,3.137),(1.011,3.137),(1.008,2.45),(1.518,2.455)):
                S((a+sign*.067,y,z),(.034,.046,.046),trim,6)
                S((a,y,z+.084),(.035,.035,.024),trim,6)
        B(x,.166,2.466,1,.081,.073,iron)

    def story(self,t):
        self.inside=False
        x,y,z=poses.outside(self,t)
        if t<.585:
            S=self.shape
            S((x,y,z),(.165,.21,.143),ink)
            S((x,y+.28,z),(.173,.135,.135),'f8d798')
            S((x,y+.402,z),(.14,.068,.104),ink)
            for i in [-1,1]:
                S((x+i*.178,y+.28,z),(.061,.071,.055),bronze)
                S((x+i*.079,y+.30,z+.128),(.042,.039,.022),'cd1938')
                u=x+i*(.237-.143*ease(t,.5,.585))
                self.rod((x,y+.08,z),(u,y,z+.124),.026,bronze)
                S((u,y,z+.15),(.038,.154,.13),'ffc860')
                S((x+i*.092,y-.19,z),(.073,.071,.126),bronze)
            S((x,y,z+.15),(.084,.098,.085),'12ddff',6)
        self.exterior_count=sum(map(len,self.parts))
        self.inside=True
        self.chair()
        poses.rescue(self,t)
        poses.hammer(self,t)
        poses.fracture(self,t)
        self.box(0,3.36,poses.WALL_Z,3.62,.48,.29,iron)
        h=ease(t,.704,.96)
        for i in (-1,1):
            self.rod((1.38*i,3.42,poses.WALL_FACE+.26),
                     (i*(.4-h*1.46),3.46-h*3.11,poses.WALL_FACE+.26+.35*h),.114,'704538')
        # Ceiling seats bear on the jambs. Narrow ribs meet the roof grid.
        for x in (-2.97,-1.41,0,1.41,2.97):
            self.box(x,3.873,.555,.096,.106,4.26,iron)
        for z in (-1.45,.39,2.48):
            self.box(0,3.865,z,6.13,.101,.099,iron)
        self.ceiling(t)

    def ceiling(self,t):
        for origin,landing,start,duration,spin,color in roof_blocks():
            u=max(0.,min(1.,(t-start)/duration))
            # The seat yields slightly before each block breaks free.
            sag=.039*ease(t,start-.022,start)*(1-u)
            p=origin+(landing-origin)*u
            p[1]=origin[1]+(landing[1]-origin[1])*u*u-sag
            # A short settling bounce, also analytic when scrubbing backwards.
            bounce=max(0.,min(1.,(t-start-duration)/.015))
            p[1]+=.067*4*bounce*(1-bounce)
            self.shape(p,(.194,.184,.159),color,0,poses.axes(spin*u,spin*.64*u+sag*115))


@lru_cache(None)
def roof_blocks():
    """Pair 13 bays of 12 stones with nearby debris targets, once per run."""
    rng=np.random.default_rng(17)
    targets=[]
    for i in range(32):
        x=rng.uniform(-1.17,1.17)
        y=rng.uniform(.17,1.25)
        depth=poses.WALL_FACE+rng.uniform(.31,1.51)
        targets.append((x,y,depth,.745+.059*y+.033*rng.random(),.107,'5c4a46'))
    for side,center in ((-1,-1.51),(1,1.523)):
        for j in range(26):
            layer=j//6
            x=center+((j%6-2.5) if layer<4 else (j%6-.5))*.307+rng.uniform(-.05,.05)
            y=.167+.289*layer+rng.uniform(-.035,.035)
            depth=(.73 if side>0 else -.31)-.095*layer
            start=.769+.022*layer+.019*rng.random()+(.043 if side<0 else 0)
            color=rng.choice(['4c4555','453847','595064','38414b'])
            targets.append((x,y,depth,start,.076,color))
    for j in range(5):
        targets.append((1.09+.215*j,1.048+.124*sin(j),.16+.09*cos(j),.887+j*.004,.076,'53445a'))
    for i in range(67):
        x=rng.uniform(-2.1,2.25)
        z=rng.uniform(poses.WALL_FACE+.28,.26)
        y=rng.uniform(.16,.78)
        targets.append((x,y,z,.805+.081*y+rng.uniform(0,.032),.083,'514856'))
    targets.sort()
    blocks=[]
    for bay in range(13):
        column=sorted(targets[12*bay:12*bay+12],key=lambda dest:dest[2])
        for row,(x,y,z,start,duration,color) in enumerate(column):
            # Leave a channel along the beam carrying the pipe.
            depth=-1.365+.32*row+(.32 if row>=5 else 0)
            # In room coordinates -X points out through the projection pane.
            # Keep a full tumbling block radius behind its inner face (-2.144).
            origin=np.array([-1.80+bay*.39,3.682,depth])
            if x < -1.38:
                x=-1.38+.42*np.tanh((x+1.38)/.42)
            blocks.append((origin,np.array([x,y,z]),start,duration,rng.uniform(-152,152),color))
    return blocks
