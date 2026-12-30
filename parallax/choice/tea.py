"""Banquet props and candle positions. No animation dependencies."""
from .facets import *
flames=[]
wax=V([.95,.23,.37])
copper=V([.48,.242,.135])

def candle(m,x,y,z,h,r):
    m.lathe(V([x,y,z]),[(0,r*1.62),(.012,r*1.24),(h*.32,r),(h*.94,r*.97),(h,r*.85),(h-.016,0)],wax)
    for j in range(7):
        t=j*tau/7
        depth=h*(.18+.59*sin(9*t)**2)
        p=V([x+.93*r*cos(t),y+h-depth*.5,z+.93*r*sin(t)])
        m.bead(p,(.18*r,.5*depth,.18*r),wax*1.17,n=5)
    m.lathe(V([x,y+h,z]),[(0,.004),(.028,.002)],ink,5)
    m.lathe(V([x,y+h+.009,z]),[(0,.002),(.023,.018),(.045,.012),(.094,0)],V([1.,.995,.72]),7)
    flames.append((x,y+h+.043,z))

def set_table(quad,slab):
    m=Mesh(quad)
    flames.clear()
    slab([0,.61,2.6],1.88,.108,3.33,[.235,.105,.065])
    # One continuous linen surface. Stains are sampled in world space.
    quad(*[V([x,.666,z]) for x,z in [(-.936,.94),(-.936,4.258),(.936,4.258),(.936,.94)]],
         V([.79,.765,.705]))
    for s in (-1,1):
        slab([s*.934,.616,2.6],.023,.032,3.33,brass)
        for z in (1.12,4.03):
            m.lathe(V([s*.79,0,z]),[(0,.117),(.09,.08),(.23,.057),(.445,.096),(.57,.131)],iron,8)
    def plate(x,z,r,broken=False):
        for i in range(18):
            if broken and i in (3,4):continue
            def pt(j,w,y):return V([x+r*w*cos(j*tau/18),.668+y,z+r*w*sin(j*tau/18)])
            for a,b,c,d,col in [(0,.74,.007,.009,bone),(.74,.98,.009,.034,bone*.91),(.98,1,.034,.038,rose*.83),(1,.95,.038,.012,brass)]:
                quad(pt(i,a,c),pt(i+1,a,c),pt(i+1,b,d),pt(i,b,d),col)

    def utensil(x,z,angle,fork):
        t=angle*pi/180
        def at(u,v,h=0):
            return V([x+u*cos(t)+v*sin(t),.676+h,z+u*sin(t)-v*cos(t)])
        silver=V([.87,.89,.88])
        m.wire([at(0,v) for v in (-.16,-.15,-.125,-.043,.007)],
               [.006,.013,.014,.009,.008],silver*.87,8)
        m.wire([at(0,-.052),at(0,-.042)],.011,brass)
        if fork:
            m.wire([at(0,0),at(0,.064,.003)],.006,silver)
            quad(at(-.006,.05),at(.006,.05),at(.025,.086,.006),at(-.025,.086,.006),silver)
            for u in (-.0195,-.0065,.0065,.0195):
                m.wire([at(u,.084,.006),at(u,.113),at(u,.162,.005)],[.005,.004,.001],silver)
        else:
            for side in (-1,1):
                edge=[(0,.013),(.145,.013),(.171,.007),(.181,-.006),(.18,-.016),(0,-.025)]
                for (v,u),(w,k) in zip(edge,edge[1:]+edge[:1]):
                    tip=at(0,.075,.005*side)
                    quad(at(u,v),at(k,w),tip,tip,silver*(.88+u*8))
    for args in [(-.55,3.13,73,False),(-.808,3.49,-16,True),
                 (.194,3.77,159,True),(.56,3.38,-108,False),
                 (.803,2.37,14,True),(.16,2.43,-115,False),
                 (-.592,2.733,107,True),(-.14,1.71,58,False),
                 (.133,1.415,-22,True)]:
        utensil(*args)
    for p in [(-.47,1.518,.185),(.447,1.56,.205),(.53,2.37,.195),(-.56,2.45,.19),(-.53,3.44,.218),(.52,3.66,.216),(0,3.99,.185),(-.025,2.79,.237)]:
        plate(*p,broken=p[1]==3.44)
    for x,z in [(-.12,1.42),(.71,1.93),(-.52,2.08),(.24,3.28),(-.71,3.987)]:
        m.lathe(V([x,.67,z]),[(0,.07),(.017,.07),(.028,.014),(.129,.011),(.153,.039),(.277,.081),(.285,.082),(.284,.074),(.168,.032),(.16,0)],brass)
        m.lathe(V([x,.67,z]),[(.28,.082),(.29,.082),(.29,.075)],bone)
    # Broken porcelain shard and a second tilted cup.
    for j in (3,4):
        def shard(k,r,y):
            t=k*tau/18
            return V([-.496+r*cos(t),.67+y,3.482+r*sin(t)])
        quad(shard(j,0,0),shard(j,.21,.028),shard(j+1,.21,.029),shard(j+1,0,0),bone)
    for x,z in [(.52,3.66),(-.56,2.45),(0,3.99)]:
        m.lathe(V([x,.682,z]),[(0,.078),(.028,.095),(.11,.147),(.123,.147),(.12,.134),(.02,.06),(.018,0)],bone*.73)
        m.lathe(V([x,.682,z]),[(.111,.149),(.119,.15)],brass)
    # Knocked-over hollow tumbler.
    m.lathe(V([-.22,.762,3.57]),[(0,0),(.004,.069),(.195,.092),(.20,.085),(.021,.059),(.02,0)],copper,14,(1,1,1),-1.49)
    x,z=-.025,2.79
    m.lathe(V([x,.68,z]),[(0,.058),(.081,.08),(.082,0)],wine,14)
    for j in range(4):m.bead(V([x,.774+j*.025,z]),(.084-.014*j,.027,.083-.014*j),V([.67,.35,.64]))
    m.bead(V([x,.891,z]),(.032,.034,.032),V([.09,.58,1.]))
    # Charred skull with sockets, open jaw, small teeth and recurved horns.
    c=V([.515,.766,2.385])
    horn=V([.46,.32,.231])
    m.bead(c+[0,0,-.034],(.114,.078,.101),horn)
    m.bead(c+[0,-.026,.11],(.072,.036,.099),horn)
    m.bead(c+[0,.04,.064],(.028,.045,.061),horn)
    for j in range(4):
        m.wire([c+[.093*cos(a),.085*sin(a),-.03*j] for a in np.linspace(.1,pi-.1,9)],.009,brass)
    for s in (-1,1):
        center=c+[s*.074,.023,.077]
        normal=V([s*.49,.54,.68])
        u=V([.81,0,-s*.59])
        v=np.cross(normal,u)
        rings=[[center+r*(u*cos(t)+.83*v*sin(t))+normal*d for t in np.arange(10)*tau/10]
               for r,d in [(.071,-.034),(.067,.009),(.049,.018),(.036,-.017),(0,-.024)]]
        m.join(rings[:3],horn)
        m.join(rings[2:],ink)
        m.bead(c+[s*.026,-.01,.184],(.012,.008,.021),ink)
        m.wire([c+[s*u,h,z] for u,h,z in [(.06,0,0),(.15,.055,-.04),(.18,.12,-.15),(.105,.19,-.22),(.049,.203,-.164)]],[.05,.035,.024,.013,.001],horn)
        for j in range(4):
            m.bead(c+[s*.054,-.061,.093+j*.025],(.009,.021,.011),bone)
    for x,z,h in [(-.76,1.82,.39),(.82,3.12,.31),(-.826,3.08,.27),(.77,1.22,.25)]:
        m.lathe(V([x,.666,z]),[(0,.096),(.033,.092),(.071,.047),(.14,.061),(.223,.024),(.255,.096),(.264,0)],brass)
        candle(m,x,.929,z,h,.034)
    # Stitched toys facing the table.
    def toy(u,h,d,scale,col,tilt=0):
        k=.79
        m.bead(V([-.496,.673,1.145])+k*V([u,h-.558,d-.45]),V(scale)*k,col,tilt)
    for a in np.arange(8)*pi/4:
        toy(-.23+.094*cos(a),.703,.48+.087*sin(a),(.083,.145,.083),V([.83,.31,.117]))
    toy(-.23,.864,.48,(.026,.056,.025),teal,.26)
    for s in (-1,1):
        for sign in (-1,1):toy(-.23+s*.068,.738,.642,(.059,.012,.012),ink,.82*sign)
    toy(-.23,.648,.647,(.113,.026,.017),ink)
    toy(.205,.761,.42,(.145,.202,.104),teal,.22)
    toy(.231,.999,.451,(.152,.135,.134),bone,-.14)
    for s in (-1,1):
        toy(.23+s*.158,.903,.46,(.049,.191,.05),bone,s*.24)
        toy(.23+s*.062,1.012,.576,(.019,.021,.012),ink)
        toy(.2+s*.09,.604,.55,(.07,.053,.11),bone)
    toy(.23,.979,.59,(.024,.016,.017),rose)
    toy(.225,.884,.538,(.085,.044,.034),wine)


    for i in (-1,1):
        toy(.225+i*.085,.989,.559,(.016,.003,.009),wine,i*.41)
        toy(-.23+i*.058,.642,.663,(.012,.022,.008),bone)
    x,z=-.24,3.14
    m.lathe(V([x,.67,z]),[(0,.09),(.046,.111),(.18,.047),(.224,.08),(.27,.026),(.49,.014),(.51,.06)],brass)
    for s in (-1,1):
        m.wire([(x,1.01,z),(x+s*.119,1.026,z),(x+s*.15,1.107,z)],.011,brass)
        candle(m,x+s*.15,1.106,z,.11,.033)
    candle(m,x,1.18,z,.182,.035)
    for x,z,h in [(.13,1.9,.105),(.246,2,.061),(-.11,2.14,.078),(.768,2.78,.101),(-.29,3.87,.124),(.073,3.098,.061)]:
        candle(m,x,.667,z,h,.067)

def chandelier(quad):
    m=Mesh(quad)
    center=V([0.,2.51,2.54])
    for h,r in [(0,.70),(.09,.70),(.32,.56)]:
        m.wire([center+[r*cos(t),h,r*sin(t)] for t in np.linspace(0,tau,49)],.021,brass)
    for j in range(8):
        a=tau*j/8
        radial=V([cos(a),0,sin(a)])
        mount=center+.70*radial
        m.wire([mount,mount+up*.095,center+.56*radial+up*.32],.021,iron)
        candle(m,mount[0],mount[1]+.09,mount[2],.144+.05*cos(j*7),.061)
        if j%2==0:
            for k in range(11):
                p=mount+(.052+k*.087)*(up-.59*radial)
                normal=V([-sin(a),0,cos(a)]) if k%2 else radial
                m.wire([p+.065*cos(t)*(up-.59*radial)+.036*sin(t)*normal for t in np.linspace(0,tau,11)],.008,brass,4)
    m.wire([center+up*.91,center+up*5],.027,iron)


def hall(quad,box,basis,up):
    # Window tracery leaves the centre of the auditorium in shadow.
    for a in range(-90,91,15):
        u,v=basis(a)
        def panel(x,y,w,h,color,r=10.78):
            box(-v*r+u*x+up*y,u*w/2,up*h/2,v*.025,V(color))
        panel(-1.34,2.6,.135,5.2,[.3,.27,.36])
        for s in (-1,1):
            for i in range(3):
                panel(s*(.17+i*.29),4.86,.22,2.36-i*.48,[.18,.43,.61] if s==1 else [.32,.29,.58])
            for i in range(8):
                a0=i*pi/16
                a1=(i+1)*pi/16
                def arc(t,r):return -v*10.65+s*u*r*cos(t)+up*(3.12+r*sin(t)*1.68)
                quad(arc(a0,1.24),arc(a1,1.24),arc(a1,1.31),arc(a0,1.31),brass*.52)
        if abs(a)>=30:
            for i in range(5):
                panel(-.8+.4*i,1.55,.17,.64+.45*(i%2),brass*.6)
