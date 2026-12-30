"""Blocking in the local coordinates of each side. Yaw zero faces +Z."""
from math import sin,cos,radians,pi
import numpy as np
from pathlib import Path
from .story import ease

V=np.array
up=V([0.,1.,0.])
boot='211c29'
brass='d89043'
skin='d99468'
wrap='e4c9a0'


def mix(a,b,u):
    return V(a)*(1-u)+V(b)*u


def normal(a):
    return a/max(np.linalg.norm(a),1e-7)


def axes(yaw,pitch=0):
    a,b=radians(yaw),radians(pitch)
    r=V([cos(a),0,-sin(a)])
    f=V([sin(a),0,cos(a)])
    return r,up*cos(b)+f*sin(b),f*cos(b)-up*sin(b)


def bend(a,b,pole,length):
    # Equal-length links. Blend toward straight extension at full reach.
    d=b-a
    v=normal(d)
    return (a+b)/2+normal(pole-v*(pole@v))*max(0,length**2-d@d/4)**.5


def segment(s,a,b,w,c):
    v=normal(b-a)
    u=normal(np.cross(v,up if abs(v[1])<.96 else V([1.,0,0])))
    s.shape((a+b)/2,(w,np.linalg.norm(b-a)/2+w*.48,w*.94),c,7,V([u,v,np.cross(u,v)]))


# Joint-local +X faces forward, Y runs from parent to child.
with np.load(Path(__file__).resolve().parents[2]/'assets/models/company.npz') as data:
    company=dict(data)
# half shoulders, upper arm, thigh, head scale
cast={'Powder':(.205,.332,.38,1.), 'Vander':(.36,.44,.538,1.17),
      'Mylo':(.215,.351,.441,.91), 'Claggor':(.32,.397,.46,1.07),
      'Vi':(.243,.36,.472,1.)}


def actor(s,name,hip,chest,yaw,look,nod,hands,feet,knees=None,*,glasses=True):
    w,arm,leg,size=cast[name]
    hip,chest=V(hip),V(chest)
    r,_,f=axes(yaw)
    spine=normal(chest-hip)
    side=normal(np.cross(spine,f))
    front=np.cross(side,spine)
    def place(key,origin,x,y,z):
        part=company[name+'_'+key].copy()
        xyz=part[:,:3]
        xyz[:]=xyz@np.asarray([x,y,z],dtype='f4')+np.asarray(origin,dtype='f4')
        if key=='braid':
            # Deflect the loose end along the floor after the blast.
            below=np.minimum(xyz[:,1]-.048,0)
            xyz[:,0]+=below
            xyz[:,1]-=below
        xyz[:,2]+=s.depth_offset
        if s.inside:
            xyz[:,0],xyz[:,2]=xyz[:,2].copy(),-xyz[:,0]
        s.parts.append(part)

    def limb(key,a,b):
        axis=normal(b-a)
        transverse=normal(np.cross(axis,front if abs(axis@front)<.96 else side))
        place(key,a,np.cross(transverse,axis),b-a,transverse)

    place('body',hip,front,chest-hip,-side)
    R,U,F=axes(look,nod)
    center=chest+.105*spine+size*.194*U
    limb('neck',chest,center)
    place('head',center,F,U,-R)
    if name=='Powder':
        # Hold the nape fixed while the plait hangs under gravity.
        _,vertical,forward=axes(look,nod*.21)
        root=center-.168*(F-forward)
        place('braid',root,forward,vertical,-R)
    if name=='Claggor' and glasses:
        place('glasses',center,F,U,-R)
    for i,j in enumerate((-1,1)):
        shoulder=chest+side*w*j
        hand=V(hands[i])
        pole=-up+.67*j*r-.45*f
        if name=="Vander":pole=V([-.09,-.94,-.69]) if i==0 else V([.2,-.91,.72])
        if name=="Claggor":
            swing=V([.81,.079,.58] if i==0 else [-.606,-.046,.794])
            pole=mix(swing,V([-j*.48,-1,.56]),ease(yaw,-136,-46))
        elbow=bend(shoulder,hand,pole,arm)
        elbow[1]=max(w*.34,elbow[1])
        limb('upper',shoulder,elbow)
        limb('lower',elbow,hand)
        base=hip+r*j*w*.52
        heel=V(feet[i])
        knee_pole=f+j*r*.42+up*.86
        if name=="Mylo":
            knee_pole=mix(knee_pole,[-.57,.93,.83*j],ease(yaw,-103,-26))
        knee=V(knees[i]) if knees is not None else bend(base,heel,knee_pole,leg)
        knee[1]=max(knee[1],w*.39)
        limb('thigh',base,knee)
        limb('shin',knee,heel)
        toe=normal(f+.27*j*r)
        place('shoe',heel,toe,up,np.cross(toe,up))


def outside(s,t):
    E=lambda a,b:ease(t,a,b)
    reach=E(.12,.218)
    drop=E(.215,.48)
    wait=E(.232,.332)
    peek=E(.444,.564)
    hit=E(.595,.668)
    sink=E(.733,.845)
    flight=max(0,min(1,(t-.606)/.236))
    lift=4*flight*(1-flight)
    spread=E(.61,.698)-E(.745,.853)
    x=-2.39+.202*reach+2.188*E(.215,.391)
    y=.991+.126*reach-.816*drop+.19*sin(pi*drop)
    z=5.19-2.79*E(.314,.48)
    s.box(-2.66,.21,5.12,1.88,.39,1.19,'34404c')
    hip=V([-3.12+.102*reach-.102*wait-.51*E(.608,.813),
           .552+1.34*lift-.399*sink,5.01+1.24*E(.6,.757)])
    chest=hip+V([.214+.187*reach-.218*wait+.191*peek-.795*hit+.118*sink,
                 .448-.044*reach-.029*wait+.071*peek-.298*hit-.123*sink,.078])
    look=65+12*wait+21*peek-61*hit
    nod=24+33*wait-48*E(.427,.514)+12*E(.533,.581)-54*hit+41*sink
    R,U,_=axes(look,nod)
    head=chest+.105*normal(chest-hip)+.194*U
    hands=[]
    for i in (-1,1):
        a=V([-2.39+.202*reach,.991+.126*reach+.142-i*.092+.044*sin(45*t),5.23-i*.17])
        ear=head+.18*i*R-.014*U
        # The near hand comes away first, then she leans past her knees.
        guard=mix(ear,hip+[.555,.283,-i*.22],E(.448+.027*i,.552+.022*i))
        guard=mix(guard,chest+[.48,.273,-i*.17],hit)
        guard=mix(guard,chest+[i*.413,.135-i*.193,-i*.218],spread)
        hands.append(mix(mix(a,guard,wait),hip+[-.161+i*.222,-.078,-i*.21],sink))
    feet=[]
    knees=[]
    for i in (-1,1):
        foot=V([.493+i*.088,-.058,.145-i*.295])
        knee=V([.259+i*.056,.269-i*.046,.081-i*.271])
        knee+=wait*V([.065,.059,0])
        knees.append(hip+mix(mix(knee,[.343,i*.21,-i*.123],hit),[.329,.075-i*.078,-i*.161],sink))
        feet.append(hip+mix(mix(foot,[.587,.06+i*.339,-i*.143],hit),[.588,-.064,-i*.193],sink))
    actor(s,'Powder',hip,chest,68-48*hit,look,nod,hands,feet,knees)
    return x,y,z

def rescue(s,t):
    E=lambda a,b:ease(t,a,b)
    free=E(.29,.372)
    lean=E(.34,.43)
    rise=E(.432,.569)
    # Forearm rises first. The other palm stays planted as the seat takes his weight.
    guard=E(.596,.641)
    flinch=guard-E(.675,.79)
    slump=E(.62,.768)
    settle=E(.78,.927)
    hip=V([-2.91+.138*rise*(1-slump),.746+.257*rise*(1-slump),2.87+.18*rise*(1-slump)])
    chest=hip+[.19+.202*lean-.159*rise-.355*slump+.227*settle-.124*flinch,
               .625-.141*lean+.108*rise-.096*flinch+.046*slump-.105*settle,
               .153+.141*lean-.244*slump+.184*settle]
    cuff=V([-2.324,1.051,3.335])
    hands=[mix(cuff,[-3.297,1.116,3.096],E(.31,.434)),
           mix(cuff+[-.021,.015,-.149],[-2.35,1.119,3.113],free)]
    hands[0][1]+=.125*sin(pi*E(.31,.434))
    hands[1]=mix(hands[1],chest+[.084,.276,.395],guard)
    hands[1]=mix(hands[1],[-2.754,.829,3.471],E(.709,.867))
    actor(s,'Vander',hip,chest,36-21*free-18*flinch,54-25*rise+21*settle-57*flinch,42-32*rise+44*settle+33*flinch,hands,
          [(-2.828,.089,3.588),(-2.324,.089,3.384)])
    # Brass band and pick share the actual wrist until the catch gives way.
    lock=cuff+V([.123*free,-.922*free,.055+.365*free])
    for i in range(10):
        a=i*pi/5
        b=a+pi/5
        s.rod(lock+[.122*cos(a),.118*sin(a),.062],
              lock+[.122*cos(b),.118*sin(b),.062],.023,brass)
    s.box(*(lock+[.008,-.049,.113]),.135,.104,.05,'ffbe53')
    s.box(*(lock+[.008,-.049,.144]),.026,.051,.01,boot)
    for j in range(10):
        p=mix(lock,[-2.34,.61-.57*free,3.137],j/9)
        s.box(*p,.039+j%2*.026,.049,.047,'ab7541')

    recoil=E(.585,.627)
    duck=recoil-E(.649,.735)
    # Local -Z leads to the surviving left pier of the breached wall.
    travel=min(1,max(0,(t-.606)/.143))
    arc=4*travel*(1-travel)
    twist=E(.61,.706)
    impact=E(.733,.749)-E(.749,.771)
    sink=E(.749,.791)
    pinned=E(.793,.831)
    back=E(.28,.43)
    h=V([-1.431-.04*back+.39*arc-.032*twist,
         .701+.075*back+.753*arc-.064*twist-.51*sink,
         3.47-4.61*travel+.164*sink])
    c=h+[-.266+.093*back+.164*twist-.069*pinned,
         .451+.047*back-.085*duck-.034*sink,
         -.095-.26*arc-.061*twist-.064*impact-.098*sink]
    # Near hand turns the pick about its tip. The far hand steadies the band.
    tip=cuff+[.008,-.049,.205]
    pick=tip+[.297,.065+.063*sin(43*t),.057]
    pick=mix(pick,[-1.891,1.121,3.596],back)
    pick=mix(pick,c+[-.171,.208,.286],recoil)
    loose=E(.607,.704)
    tool=mix(pick,[-2.016,.054,3.777],loose)
    end=mix(tip,tool+[-.195,-.081*(1-loose),-.03],back)
    s.rod(end,tool,.018,'ffdf87')
    s.rod(mix(end,tool,.62),tool,.032,'784429')
    steady=mix(cuff+[.087,.118,-.048],[-1.913,1.31,3.172],back)
    steady=mix(steady,c+[-.242,-.253,-.172],recoil)
    trail=E(.614,.693)
    hands=[mix(steady,c+[-.466,.074,.34],trail),mix(pick,c+[.413,.223,.327],trail)]
    feet=[]
    for i,j in enumerate((-1,1)):
        hands[i]=mix(hands[i],h+[j*.299,-.053,.086],E(.722+i*.013,.814+i*.012))
        foot=V([-1.297,.089,3.196]) if i==0 else V([-1.713,.089,3.761])
        target=h+[j*.256-.27*arc,-.498+.097*j*arc,.445+.101*j*arc]
        foot=mix(foot+up*.36*arc,target,E(.606,.632))
        foot[1]=max(.089,foot[1])
        feet.append(foot)
    actor(s,'Mylo',h,c,-103+111*twist,-107+85*back+52*duck+46*twist-51*pinned,
          41-35*back-24*arc+38*impact+52*pinned,hands,feet)
    # Small chips mark the impact before the pipe reaches the pier.
    if .749<t<.824:
        u=(t-.749)/.075
        for i in range(12):
            a=i*2.4
            chip=V([-1.51+.49*cos(a)*u,1.15+.61*u*sin(a)-1.63*u*u,-1.47+.55*u])
            if chip[1]>.03:s.shape(chip,(.047,.072,.051),'b6a18e',5)
    roof_pipe(s,t)
    # A battered pier behind Vi supports her shoulder as her knees give.
    s.box(3.53,1.36,2.132,1.33,2.72,.337,'39303a')
    for x in (2.912,4.123):
        s.box(x,1.36,2.308,.076,2.72,.085,'655044')
    brace=E(.074,.24)
    turn=E(.394,.51)
    shock=E(.589,.646)
    shield=E(.588,.621)-E(.669,.753)
    slide=E(.632,.841)
    curl=E(.75,.94)
    h=V([3.144+.157*shock,.779-.078*brace-.467*slide-.061*shock,2.612+.211*slide])
    c=h+[-.239+.115*turn+.212*shock-.371*curl+.091*shield,.507+.043*turn-.188*curl-.11*shield,-.132-.165*slide+.267*curl]
    actor(s,'Vi',h,c,-53,-86+49*turn-22*shock+52*shield,7+11*brace-14*shock+53*curl+39*shield,
          [mix(c+[-.482+.238*shield,.095-.157*brace+.245*shock+.133*shield,.257+.083*shield], [3.037,.084,3.129],E(.746,.919)),
           mix(c+[-.064,.008+.171*turn,.385],c+[-.212,.204,.175],shock)],
          [(2.851,.089,3.112),(3.354,.089,2.698)])


WALL_Z=-1.72
WALL_FACE=WALL_Z+.155


def pipe_pose(t,mount):
    # The first clamp tears free. Pivot about the surviving hanger, then
    # carry its angular velocity into a ballistic flight of the centre.
    hinge=np.clip((t-.711)/.04,0.,1.)**2
    flight=np.clip((t-.751)/.052,0.,1.)
    def direction(yaw,pitch):
        return V([-cos(yaw)*cos(pitch),-sin(pitch),-sin(yaw)*cos(pitch)])
    start=direction(.208,.089)
    final=normal([-.69,-.245,-.91])
    yaw=.208*hinge+(np.arctan2(.91,.69)-.208)*flight
    pitch=.089*hinge+(np.arcsin(-final[1])-.089)*flight
    axis=direction(yaw,pitch)
    pivot=mount+V([1.29,0,0])
    launch=pivot+.495*start
    stop=V([-1.791,.503,WALL_FACE-.031])-.795*final
    centre=pivot+.495*axis if t<.751 else mix(launch,stop,flight)
    centre[1]+=(launch[1]-stop[1]-.116)*flight*(1-flight)
    return centre-.795*axis,centre+.795*axis,axis


def roof_pipe(s,t):
    # The wall-facing end drops first. Both ends belong to one rigid segment.
    mount=V([-1.29,3.492,.39])
    for offset in (.29,1.29):
        x,y,z=mount+[offset,0,0]
        s.box(x,3.725,z,.052,.47,.065,'566275')
        s.box(x,y+.087,z,.138,.056,.156,'956947')
    tail,end,axis=pipe_pose(t,mount)
    s.rod(tail,end,.055,'71839b')
    s.rod(tail+.051*up,end+.051*up,.009,'b8dae3')
    for offset in (.29,1.29,1.59):
        p=end-offset*axis
        s.rod(p,p+.073*axis,.069,'85959b')
    s.rod(tail-.006*axis,tail,.045,boot)


# Time, impact center on the wall, horizontal and vertical crack radii.
BLOWS=((.138,.036,1.166,.455,.331),
       (.286,-.178,1.684,.711,.481),
       (.442,.221,.648,.761,.474))
STRIKES=tuple(hit[0] for hit in BLOWS)


def hammer(s,t):
    # The rig uses the hammer head center at full extension as its depth datum.
    contact=2.583-.214-.594*.868
    s.depth_offset=WALL_FACE+.089-contact
    _hammer_pose(s,t)
    s.depth_offset=0.


def _hammer_pose(s,t):
    E=lambda a,b:ease(t,a,b)
    ready=drive=dx=dy=0
    for beat,x,y,_,_ in BLOWS:
        ready+=E(beat-.12,beat-.052)-E(beat-.05,beat)
        swing=E(beat-.047,beat)-E(beat+.005,beat+.064)
        drive+=swing
        dx+=swing*(x+.594*.497-.357)
        dy+=swing*(y-1.245)
    turn=E(.46,.568)
    shock=E(.605,.675)
    stagger=E(.601,.642)-E(.684,.769)
    down=E(.678,.867)
    brace=E(.744,.909)
    yaw=-142+101*turn+17*shock
    h=V([.794+.11*ready-.104*drive+.526*turn+.308*shock,.837-.086*ready-.091*drive-.557*down-.155*drive*E(.323,.38),2.936+.184*shock])
    c=h+V([-.111-.177*drive+.5*(dx+.105*drive)+.214*ready+.287*shock+.064*stagger-.559*brace,
           .574-.143*stagger-.105*drive-.29*brace-.121*drive*E(.323,.38),-.132-.154*drive+.203*turn+.137*down])
    grip=V([.357+.364*ready+dx,1.245+.448*ready+dy,2.583+.207*ready-.214*drive])
    grip=mix(grip,[.913,.927,3.251],turn)
    grip=mix(grip,[1.582,1.558,3.575],shock)
    grip+=stagger*V([-.047,-.254,-.053])
    grip=mix(grip,[1.799,.116,3.644],down)
    angle=1.017+.98*ready-1.017*drive+.18*turn-.95*shock-.247*down
    direction=V([-.497*cos(angle),sin(angle),-.868*cos(angle)])
    direction=normal(mix(direction,[-.998,0,.061],down))
    tip=grip+.594*direction
    s.rod(grip-.273*direction,tip,.037,'ca8441')
    crossbar=V([.497*sin(angle),cos(angle),.868*sin(angle)])
    segment(s,tip-.137*crossbar,tip+.137*crossbar,.118,'859399')
    shield=E(.59,.633)-E(.709,.785)
    crush=E(.718,.776)-E(.795,.898)
    c+=V([-.13,-.164,.041])*crush
    look=-148+129*turn-47*brace+56*stagger
    nod=16-24*ready+15*drive+39*brace+24*stagger+29*crush
    guard=mix(grip+.133*direction,c+[-.108,.346,.371],shield)
    actor(s,'Claggor',h,c,yaw,look,nod,
          [mix(grip-.142*direction,[1.248,.102,3.309],E(.727,.892)),guard],
          [(1.093,.089,2.698),(.601,.089,3.186)] if not turn else
          [mix([1.093,.089,2.698],[1.153,.089,2.821],turn)+up*.151*sin(pi*turn),
           mix([.601,.089,3.186],[1.798,.089,3.353],E(.493,.545))+up*.099*sin(pi*E(.493,.545))],glasses=t<.729)
    _,U,F=axes(look,nod)
    face=c+.105*normal(c-h)+1.07*(.206*U+.184*F)
    # Loose block below the lintel. Convert from wall space into the hammer rig.
    mount=V([1.56,3.259,WALL_FACE+.252-s.depth_offset])
    u=E(.665,.729)
    rock=mix(mount,face+[-.19,.201,-.194],u*u)
    rock=mix(rock,[2.238,.215,3.594],E(.729,.809))
    s.shape(rock,(.286,.254,.27),'6c626d',0,axes(142*down,37*u))
    if t>=.729:
        goggles(s,face,t)


def goggles(s,face,t):
    # Drift through the apex at constant scale, independent of the falling head.
    u=min(1,(t-.729)/.163)
    apex=V([.39,2.14,4.37])
    p=mix(face,apex,1-max(0,1-u/.42)**2)
    p+=V([-.61,.023,.027])*ease(u,.26,.77)
    p[1]-=(apex[1]+.023-.084)*(max(0,u-.56)/.44)**2
    a=-.72+u*2.21
    r=V([cos(a),sin(a),0])
    v=V([-sin(a),cos(a),0])
    f=V([0.,0.,1.])
    m=V([r,v,f])
    k=1.07
    s.rod(p-.11*k*r,p+.11*k*r,.022*k,boot)
    for i in (-1,1):
        q=p+i*.101*r*k
        for z,col,w in [(0,boot,.101),(.021,'ae945a',.089),(.039,'46a8bd',.073)]:
            s.shape(q+z*k*f,k*V([w,w*.897,.029]),col,10,m)
        # Brass retaining lugs and a loose dark strap trailing behind the glass.
        for a in range(0,360,60):
            lug=cos(radians(a))*r+.9*sin(radians(a))*v
            s.shape(q+k*(.087*lug+.033*f),k*V([.008,.008,.007]),'ccac67',6,m)
        buckle=q+i*.089*k*r
        tail=buckle+k*(i*.061*r-.122*v-.089*f)
        s.rod(buckle,tail,.013*k,boot)
        s.rod(tail,p-k*(.229*v+.136*f),.012*k,boot)
        stains=[(-.032,.006,.013),(-.016,.013,.019),(.017,-.015,.009),(.031,.019,.005)]
        if i>0:stains=[(.024,.018,.008),(.003,.015,.005),(.037,.002,.011),(-.029,-.006,.004)]
        for x,y,d in stains:
            s.shape(q+k*(x*r+i*y*v+.07*f),k*V([d*1.31,d,.004]),'671e38',6,m)
        if i<0:
            for x,y in [(-.06,.032),(-.013,-.058),(.016,.058)]:
                s.rod(q+.071*k*f,q+k*(x*r+y*v+.071*f),.0017*k,'29354a')
        s.rod(q+k*(.041*v-.043*r+.068*f),q+k*(.057*v+.017*r+.068*f),.004*k,'bcf4ed')



def break_time(x,y):
    # Local damage first. The upper courses fall as the second hit removes
    # their support. The last blow takes out the weakened lower courses.
    for beat,cx,cy,rx,ry in BLOWS:
        distance=(((x-cx)/rx)**2+((y-cy)/ry)**2)**.5
        if distance<=1:
            return beat+.009*distance,cx
    upper=y>1.23 and (y>1.7 or abs(x+.17)<.61)
    beat,cx,cy,_,_=BLOWS[1 if upper else 2]
    return beat+.012+.016*abs(y-cy)+.012*abs(x-cx),cx


def fracture(s,t):
    # The intact courses and their breakable centers share one wall plane.
    rng=np.random.default_rng(67)
    edges=[(1.16,1.04),(.84,.98),(1.06,.81),(.89,1.07),(.78,.92),
           (1.04,.84),(.87,1.17),(.94,.78),(.64,.92),(.81,.58),(.49,.29),(.22,.11)]
    for j,(l,r) in enumerate(edges):
        y=.13+.259*j
        for a,b in [(-1.83,-l),(r,1.83)]:
            x=a
            while x<b-.001:
                end=min(x+rng.uniform(.39,.68),b)
                if b-end<.19:end=b
                s.box((x+end)/2,y,WALL_Z+rng.uniform(-.052,.052),end-x-.005,.257,.31,
                      rng.choice(['51403f','63504a','473b42','40323a']))
                x=end
            edge=b if a<0 else a
            release,_=break_time(edge-np.sign(edge)*(r+l)*.1,y)
            exposed=ease(t,release,release+.026)
            s.shape((edge+.075*np.sign(edge),y-.046,WALL_Z-.044+.158*exposed),
                    (rng.uniform(.103,.236),.117,.134),'483739',5,axes(0,rng.uniform(-42,42)))
        for k in range(5):
            x=-l+(r+l)*(k+.5)/5
            start,cx=break_time(x,y)
            # Scatter in depth and settle on earlier fragments, leaving a low sill.
            floor=.102+rng.uniform(0,.045)+.067*(j%3)
            duration=.017+.027*y**.5
            u=min(1,max(0,(t-start)/duration))
            drift=(x-cx)*.086+rng.uniform(-.064,.064)
            dz=.264+.207*(j//3)+rng.uniform(-.042,.042)
            p=[x+drift*u,y+(min(y,floor)-y)*u*u+.042*4*u*(1-u),WALL_Z+dz*u]
            s.shape(p,[(r+l)*.1,.128,.155],'614943' if (j+k)%3 else '47393a',4,
                    axes(u*rng.uniform(-67,67),u*rng.uniform(-76,76)))
    # Chips fly from the actual contact before the loosened bricks drop.
    for beat,x,y,_,_ in BLOWS:
        for i in range(13):
            u=(t-beat)/(.034+.005*(i%5))
            if 0<u<1:
                a=i*2.4
                py=y+.57*sin(a)*u-1.48*u*u
                if py>.035:
                    size=.044*(1-u)
                    s.shape((x+.59*cos(a)*u,py,WALL_FACE+.54*u),
                            (size,size*1.6,size),'ba916d',5,axes(i*31,365*u))
