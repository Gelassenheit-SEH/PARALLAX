"""Input and blocking for the tea-table trials. Time in seconds."""
import math
import numpy as np
from PIL import Image, ImageFont, ImageDraw

def ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)

def mix(a,b,t):return a+(b-a)*t

# World X,Z. The chair faces down its radial axis toward the table.
axis=np.array([math.sin(math.radians(-26)),math.cos(math.radians(-26))])
seat=-2.39*axis

def sit_travel(sit):
    # Bend the knees before transferring weight backwards over the rim.
    return math.sin(1.34*sit*ease(sit/.52))/math.sin(1.34)

stand=-1.52*axis

class Trial:
    orbit_time=10
    def __init__(self,walk=False):
        self.walk=walk
        self.angle=self.height=self.yaw=self.hold=self.age=0.
        self.side=0
        self.pos=np.zeros(2)
        self.phase=self.speed=self.sit=self.close=self.follow=0.
        self.aim=None
        self.look=0.
        self.candidate=0
        self.gaze=self.clock=self.shoulders=self.lift=self.pivot=self.touch=0.

    def drag(self,dx,dy):
        if self.side:
            if self.age>=self.orbit_time:self.look=np.clip(self.look+.12*dx,-42,56)
            return
        self.aim=None
        self.angle=np.clip(self.angle+.105*dx,-42,42)
        self.height=np.clip(self.height-.003*dy,0,1)

    def stride(self,d,dt):
        length=np.linalg.norm(d)
        self.phase+=length*math.pi/.50
        self.speed=mix(self.speed,min(1,length/max(dt,.001)),1-math.exp(-dt*12))
        if length>1e-6:
            target=math.atan2(-d[0],-d[1])
            self.turn(target,dt)

    def turn(self,yaw,dt):
        diff=math.remainder(yaw-self.yaw,2*math.pi)
        self.yaw+=diff*(1-math.exp(-dt*7))

    def update(self,dt,dx=0,forward=0):
        if self.side:
            self.age+=dt
            self.finish(dt)
            return
        if self.walk:
            old=self.pos.copy()
            self.pos+=np.array([dx,-forward])*dt*.78/max(1,math.hypot(dx,forward))
            self.pos=np.clip(self.pos,[-.93,-.89],[.93,.43])
            # Brake at the threshold even with a diagonal held. Retreat cancels.
            goal=np.array([math.copysign(.76,self.pos[0]),-.89])
            if np.linalg.norm(old-goal)<.31 and forward>=0 and dx*goal[0]>=0:
                self.pos=mix(old,goal,1-math.exp(-dt*4))
            self.stride(self.pos-old,dt)
            self.follow=ease(-self.pos[1]/.89)
            self.angle=mix(self.angle,-26*np.clip(self.pos[0]/.75,-1,1),1-math.exp(-dt*5))
            side=1 if self.pos[0]<0 else -1
            distance=np.linalg.norm(self.pos-[-side*.76,-.89])
            ready=distance<.31
            duration=.48
        else:
            if self.aim is not None:
                self.angle=mix(self.angle,self.aim,1-math.exp(-dt*5))
                self.height*=math.exp(-dt*6)
            side=1 if self.angle>0 else -1
            ready=abs(self.angle-side*26)<2.3 and self.height<.035
            duration=2.
        if self.candidate!=side or not ready:self.hold=0
        self.candidate=side
        if ready:self.hold=min(1,self.hold+dt/duration)
        if self.hold>=1-1e-8:
            self.side=side
            self.origin=self.pos.copy()
            self.initial=self.angle
            self.h0=self.height
            self.follow0=self.follow

    def finish(self,dt):
        t=self.age
        self.height=mix(self.h0,1.,ease((t-1.45)/2.65))*(1-ease((t-5.4)/3.8))
        self.follow=self.follow0*(1-ease((t-1.35)/2.8))
        self.close=ease((t-5.6)/3.9)
        self.angle=mix(mix(self.initial,26*self.side,ease(t/.8)),-14,ease((t-4.35)/4.1))
        self.angle+=self.look
        # Approach from the open aisle, turn in front of the seat, then lower.
        old=self.pos.copy()
        step=ease((t-4.45)/2.36)
        self.pos=mix(self.origin,stand,step)
        self.pos[1]+=.26*math.sin(math.pi*step)
        self.sit=ease((t-7.78)/1.46)
        # Fold back toward the seat as the thighs rotate.
        self.pos=mix(self.pos,seat,math.sin(self.sit*1.36)/math.sin(1.36))
        if t<6.82:self.stride(self.pos-old,dt)
        else:
            self.speed*=math.exp(-dt*9)
            self.turn(math.radians(154),dt)

def twist(v,amount):
    x,z=v[:,0].copy(),v[:,2].copy()
    c,s=np.cos(amount),np.sin(amount)
    v[:,0]=c*x+s*z
    v[:,2]=-s*x+c*z

def bend(v,cy,cz,angle):
    y,z=v[:,1]-cy,v[:,2]-cz
    c,s=np.cos(angle),np.sin(angle)
    v[:,1]=cy+y*c-z*s
    v[:,2]=cz+y*s+z*c

class Passage(Trial):
    """Lock the sightline first. Only crossing the threshold starts the ending."""
    def __init__(self):
        super().__init__()
        self.end_clock=1.35
        self.stroke=0.
        self.lock=0
        self.distance=self.elapsed=0.

    orbit_time=12.4

    def finish(self,dt):
        t=self.age
        def ramp(start,duration):return ease((t-start)/duration)
        self.height=mix(self.h0,1.,ramp(1.45,2.36))*(1-ramp(4.6,2.65))
        self.follow=self.follow0*(1-ramp(1.35,2.8))
        self.close=ramp(4.8,2.8)
        self.angle=mix(self.initial,24,ramp(4.35,3.1))-49*ramp(7.65,3.35)+self.look
        old=self.pos.copy()
        powder=self.side==1
        step=ramp(4.3,2.37) if powder else ramp(3.95,1.55)
        self.pos=mix(self.origin,-1.68*axis,step)
        facing=math.radians(-26)
        if powder:
            self.pos[1]+=.17*math.sin(math.pi*step)
            facing=mix(-facing,-1.64,ramp(3.94,.86))
            facing=mix(facing,math.radians(-26),ramp(5.96,.85))
        # One pivot around the chair axis. Never derive heading from the sit-back.
        self.pivot=ramp(7.95,1.38)
        self.yaw=facing+math.pi*self.pivot
        self.touch=ramp(6.42,.91)*(1-ramp(7.51,.66))
        self.sit=.79*ramp(9.15,1.34)+.21*ramp(10.02,.59)
        self.pos=mix(self.pos,seat,sit_travel(self.sit))
        length=np.linalg.norm(self.pos-old) if t<6.72 else 0.
        self.phase+=length*math.pi/.36
        self.speed=mix(self.speed,min(1.,length/(.66*dt+1e-8)),1-math.exp(-dt*10))

    def drag(self,dx,dy):
        if self.side or not self.lock:
            super().drag(dx,dy if self.side else 0)
        elif self.distance==0 and abs(dx)>0:
            saved=self.angle,self.gaze,self.shoulders,self.clock
            self.__init__()
            self.angle,self.gaze,self.shoulders,self.clock=saved
            super().drag(dx,0)

    def update(self,dt,dx=0,forward=0):
        self.clock+=dt
        # Eyes would move first. Here the head leads and the shoulders follow.
        if self.side:
            t=self.age
            self.lift=ease((t-3.03)/.58)*(1-ease((t-5.75)/.95)) if self.side==1 else 0.
            desired=-.92*ease((t-3.48)/.67)*(1-ease((t-4.12)/.68)) if self.side==1 else 0.
            desired+=.36*ease((t-7.65)/.54)*(1-ease((t-8.33)/.91))
        else:
            desired=.55*np.clip(self.angle/26,-1,1)*(1-ease(self.distance/.22))
        self.gaze=mix(self.gaze,desired,1-math.exp(-dt*5))
        self.shoulders=mix(self.shoulders,self.gaze,1-math.exp(-dt*3.6))
        if self.side:
            # Stretch only the crossing, then hold the touch pose for half a second.
            self.end_clock+=dt
            elapsed=self.end_clock
            if self.side==1:
                elapsed-=1.65*np.clip((elapsed-4.3)/4.02,0,1)
            elapsed-=.91*np.clip((elapsed-6.42)/1.82,0,1)
            self.stroke=ease((elapsed-7.48)/1.68)
            self.age=elapsed-np.clip(elapsed-7.4,0,2.05)
            self.finish(dt)
        elif not self.lock:
            super().update(dt)
            if self.side:
                self.lock,self.side=self.side,0
                self.aim=None
        else:
            self.elapsed+=dt
            self.angle=mix(self.initial,26*self.lock,ease(self.elapsed/.35))
            if self.elapsed<.35:return
            old=self.distance
            self.distance=max(0.,min(1.,old+forward*dt/3))
            if self.distance<1e-7:self.distance=0.
            path=-1.13*axis*np.array([-self.lock,1.])
            self.pos=path*self.distance
            # Step backwards facing the chair, retracing the same gait.
            self.phase=self.distance*math.pi*1.13/.36
            self.speed=mix(self.speed, float(old!=self.distance),1-math.exp(-dt*11))
            self.yaw=math.radians(26*self.lock)*ease(self.distance/.22)
            self.follow=ease(self.distance)
            if self.distance>=1-1e-7:
                self.side=self.lock
                self.origin=self.pos.copy()
                self.initial=self.angle
                self.follow0=self.follow
                self.age=1.35

class Actor:
    def __init__(self,archive):
        self.rest=archive['figure'][:,:3].copy()
        tag=archive['groups']
        f=archive['figure']
        self.fringe=(f[:,5]>1.7*f[:,3]) & (f[:,2]<-.05) & (f[:,1]>1.46)
        self.parts=[np.where(tag==i)[0] for i in range(4)]

    @staticmethod
    def arms(v,rest,state):
        # Redirect each rigid segment, blending only around the elbow and wrist.
        def segment(points,a,b,c,d):
            u=b-a
            w=d-c
            length=np.linalg.norm(u)
            u=u/length
            w=w/np.linalg.norm(w)
            k=np.cross(u,w)
            q=points-a
            rot=np.cross(k,q)
            return c+q+rot+np.cross(k,rot)/(1+u@w)+(q@u)[:,None]*(d-c-length*w)/length
        for side in (-1,1):
            amount=state.touch if side==1 else 0
            drape=ease((state.age-8.85-.12*side)/1.66)
            if not amount and not drape:continue
            mask=rest[:,0]*side>0
            q=rest[mask].astype(float)
            def point(x,y,z):return np.array([x*side,y,z])
            a,b,c,d=point(.145,1.41,0),point(.227,1.105,.02),point(.28,.845,-.072),point(.27,.711,-.08)
            if amount:
                # Follow the rising stroke of X in reverse, in chair coordinates.
                slide=state.stroke
                x=.361-.136*slide
                h=1.05+.83*(1.96+(x-.21)*.52/.34-1.05)
                A=point(.15,1.425,-.098)
                D=point(x,h,-.488)
                C=D+point(.022,-.129,.039)
                chord=C-A
                pole=point(.54,-1.,.05)
                pole-=chord*(pole@chord)/(chord@chord)
                B=A+.54*chord+pole/np.linalg.norm(pole)*math.sqrt(max(.002,.313**2-.25*(chord@chord)))
            else:
                A,B,C,D=point(.145,1.384,.078),point(.434,1.398,-.02),point(.466,1.374,-.377),point(.47,1.238,-.45)
            if amount:
                # Swing bone directions on the unit sphere, never cross-fade
                # the lowered and raised meshes (their cross sections cancel).
                def arc(u,v,t):
                    l,r=np.linalg.norm(u),np.linalg.norm(v)
                    u,v=u/l,v/r
                    theta=math.acos(np.clip(u@v,-1.,1.))
                    if theta<1e-5:return mix(u*l,v*r,t)
                    return mix(l,r,t)*(math.sin((1-t)*theta)*u+math.sin(t*theta)*v)/math.sin(theta)
                start=np.array([a,b,c,d])
                bend(start,1.455,0,-.052)
                upper=arc(start[1]-start[0],B-A,amount**1.55)
                fore=arc(start[2]-start[1],C-B,ease(amount**.77))
                palm=arc(start[3]-start[2],D-C,ease(amount**1.2))
                A=mix(start[0],A,amount)
                B=A+upper
                C=B+fore
                D=C+palm
            def joint(y):return np.clip((y+.035-q[:,1])/.07,0,1)[:,None]
            target=mix(segment(q,a,b,A,B),segment(q,b,c,B,C),joint(b[1]))
            target=mix(target,segment(q,c,d,C,D),joint(c[1]))
            if amount:
                # Apply the paint contact only near full extension.
                contact=ease((amount-.86)/.14)
                fingers=np.clip((.846-q[:,1])/.095,0,1)
                target[:,2]=mix(target[:,2],np.maximum(target[:,2],-.497),contact)
                target[:,2]=mix(target[:,2],-.501+.115*(q[:,2]+.15),fingers*contact)
                v[mask]=target
                continue
            if drape:
                target[:,1]+=(.009*math.exp(-((state.age-10.52)/.19)**2)-.064*state.sit)*np.clip((1.39-q[:,1])/.28,0,1)
                # Round the fingers over the end cap after the wrist settles.
                curl=np.clip((.795-q[:,1])/.08,0,1)
                target[:,2]+=.019*curl**2
                target[:,1]-=.014*curl
            v[mask]=mix(v[mask],target,amount+drape)

    def pose(self,state):
        p=self.rest.copy()
        sit=state.sit
        stride=state.speed
        phase=state.phase
        load=math.sin(math.pi*sit)
        linked=isinstance(state,Passage)
        t=state.age
        settle=ease((t-11.05)/1.22) if linked else ease((t-9.05)/.83)
        lean=load*.32+.09*sit+.055*stride
        sink=0.
        if linked:
            sink=-.042*sit+.009*math.exp(-((t-10.52)/.19)**2)
            upright=ease((t-3.65)/.55)*(1-ease((t-6.5)/.44)) if state.side==1 else 0.
            lean=(.052+.075*stride)*(1-upright)+.365*load-.255*sit+.14*state.touch+.104*sit*(1-settle)
        sway=.039*stride*math.sin(phase)
        bob=-stride*(.023+.019*math.sin(phase+.26)**2)
        drop=.366*sit+.023*load+sink-bob+.016*math.sin(math.pi*state.pivot)
        breath=.006*math.sin(2.3*state.clock)
        gaze=state.gaze+.065*stride*math.sin(phase)+.035*settle
        turnstep=math.sin(math.pi*ease((state.age-6.76)/.92))
        if linked:turnstep=math.sin(math.pi*state.pivot)
        for i,idx in enumerate(self.parts):
            v=p[idx]
            sign=np.sign(v[:,0])
            swing=sign*math.sin(phase)*stride
            if i==1 and linked:
                # Keep every vertex of a boot in one rigid frame. Only the shin
                # bridges the ankle and knee; the thigh pivots about the hip.
                y=v[:,1].copy()
                thigh=np.clip((.98-y)/.424,0,1)
                shin=np.clip((.55-y)/.272,0,1)
                bend(v,.98,.01,1.53*sit)
                v[:,0]+=sign*.245*thigh*sit
                v[:,2]-=.079*thigh*sit
                v[:,1]+=(.002+.009*math.exp(-((t-10.52)/.19)**2)+.011*thigh)*sit
                for side in (-1,1):
                    mask=sign==side
                    u=(phase/(2*math.pi)+(.5 if side<0 else 0))%1
                    flight=ease((u-.57)/.43)
                    offset=.72*(u-flight-.285)*stride
                    heel=.048*stride*math.sin(math.pi*flight)
                    progress=np.clip(state.pivot*2-(side<0),0,1)
                    lift=.072*math.sin(math.pi*progress)
                    boot=self.rest[idx[mask]].copy()
                    twist(boot,(progress-state.pivot)*1.18)
                    boot[:,0]+=side*.196*sit-sway-.028*turnstep
                    boot[:,1]+=drop+heel+lift
                    # Hold heels in place as the hips travel backwards.
                    boot[:,2]+=offset-.71*sit_travel(sit)+.105*sit
                    v[mask,2]+=thigh[mask]*(.46*offset-.87*heel-.055*load)
                    v[mask,1]+=thigh[mask]*(.52*heel+.4*lift)
                    # A straight tibia reaches from the bent knee to the boot cuff.
                    lower=self.rest[idx[mask]].copy()
                    lower[:,0]+=side*.245*sit
                    lower[:,1]+=drop+.083*sit+.52*heel+.4*lift
                    lower[:,2]+=.46*offset-.87*heel-.055*load-.475*sit
                    joint=np.clip((.574-y[mask])/.068,0,1)[:,None]
                    v[mask]=mix(mix(v[mask],lower,joint),boot,shin[mask,None])
                # Rest mesh has discrete trouser rings. Reorient their planes
                # from horizontal through the knee bisector to the seated thigh.
                if sit:
                    ring=np.searchsorted([.445,.515,.6,.76,.94],y)
                    angle=np.array([0,.22,.86,1.48,1.57,1.57])[ring]
                    lateral=np.array([.329,.347,.35,.303,.164,.098])[ring]
                    height=np.array([.408,.525,.624,.649,.659,.668])[ring]
                    front=np.array([.916,.887,.85,.743,.495,.358])[ring]
                    radius=self.rest[idx,2]-np.array([-.009,-.017,-.031,-.021,-.006,.006])[ring]
                    target=self.rest[idx].copy()
                    target[:,0]+=sign*(lateral-np.array([.135,.128,.125,.119,.105,.099])[ring])
                    target[:,1]=height-np.sin(angle)*radius+drop
                    target[:,2]=-front+.36+np.cos(angle)*radius
                    weight=np.clip((y-.278)/.11,0,1)*ease((sit-.32)/.68)
                    v=mix(v,target,weight[:,None])
            elif i==1:
                knee=np.clip((.63-v[:,1])/.14,0,1)
                flex=np.maximum(0,sign*math.cos(phase))*stride*.57
                bend(v,.556,-.026,(-1.39*sit-flex)*knee)
                bend(v,.98,.01,1.36*sit+.285*swing+.52*flex)
                if sit>0:
                    v[:,1]+=(.366*sit+.023*load-v[:,1].min())*np.clip((.61-self.rest[idx,1])/.42,0,1)
                v[:,1]+=(.049*turnstep*(sign>0)-.034*swing**2)*np.clip((.94-v[:,1])/.78,0,1)
                v[:,0]+=sign*sit*.026*np.clip((.93-v[:,1])/.4,0,1)
            else:
                if i==3:
                    reach=0 if linked else ease((state.age-7.48)/1.25)
                    wrist=np.clip((1.18-v[:,1])/.14,0,1)
                    bend(v,1.11,.038,(.92+.09*sign)*reach*wrist)
                    v[:,0]-=sign*.155*reach*np.clip((1.34-v[:,1])/.29,0,1)
                    v[:,0]+=sign*.06*load
                    bend(v,1.40,0,.20*sit-(.108 if linked else .225)*swing+.13*load)
                if i==2:
                    tail=np.clip((1.53-v[:,1])/1.38,0,1)
                    v[:,0]+=tail*(.055*stride*np.sin(phase-4*tail)+sign*(0 if linked else .329)*sit)
                    v[:,2]+=tail*.12*stride
                    v[:,0]+=tail*(1-sit)*(.018*np.sin(2.1*state.clock-4*tail)-.11*state.gaze+.08*turnstep)
                    if not linked:
                        v[:,1]+=np.maximum(0,1.002-v[:,1])*sit
                        v[:,2]-=.69*np.maximum(0,.96-self.rest[idx,1])*sit
                neck=np.clip((v[:,1]-1.42)/.105,0,1) if i==0 else 0
                shoulder=np.clip((v[:,1]-.98)/.39,0,1)
                if linked:
                    if i==2:
                        neck=np.clip((v[:,1]-1.35)/.20,0,1)
                        v[:,0]+=tail*(.024*np.sin(2.6*state.clock-4*tail)+.065*load)
                    if i==0:
                        lock=self.fringe[idx]
                        weight=np.clip((1.70-v[lock,1])/.20,0,1)
                        v[lock,0]+=weight*(.022*np.sin(3*state.clock-weight)+.073*sit)
                        v[lock,2]-=weight*(.021+.033*load+.012*np.sin(4*state.clock))
                        v[lock,1]-=.038*weight
                    pitch=-.19-.13*stride+.18*state.lift+(.63-.29*state.stroke)*state.touch-.36*sit+.32*settle-.12*load
                    bend(v,1.455,0,neck*pitch)
                    twist(v,.34*state.shoulders*shoulder+(gaze-.34*state.shoulders)*neck)
                    if i in (0,2):
                        v[:,0]+=(v[:,1]-1.45)*neck*.16*state.gaze
                else:
                    bend(v,1.455,0,neck*(.075*abs(gaze)-.18*load-.21*sit+.11*settle))
                    twist(v,gaze*(.31*shoulder+.69*neck))
                bend(v,.99,0,-lean)
                v[:,1]+=breath*shoulder
                if linked and i==2:
                    # Keep the original back silhouette through the entire stroke.
                    rear=self.rest[idx].copy()
                    rear[:,0]+=.018*tail*np.sin(2.1*state.clock-4*tail)
                    rear[:,2]+=.032*stride*tail
                    bend(rear,1.,0,-lean)
                    v=mix(v,rear,np.clip((1.46-rear[:,1])/.23,0,1)[:,None])
                if linked and i==2 and state.pivot>0:
                    y=self.rest[idx,1]
                    # Follow the turn close to the calves. Keep the ends in chair space as she sits.
                    dx=self.rest[idx,0]-sign*np.interp(y,[.12,.4,.85,1.3,1.55],[.111,.096,.087,.09,.067])
                    dz=self.rest[idx,2]-np.interp(y,[.12,.4,.9,1.2,1.5],[.131,.157,.213,.18,.17])
                    dz-=(sign<0)*np.interp(y,[.12,.2,.3,.4],[.066,.046,.028,0])
                    low=np.clip((.94-y)/.36,0,1)
                    tuck=ease((state.pivot-.31)/.35)
                    v[:,2]=mix(v[:,2],.116+.046*np.clip((.44-y)/.14,0,1)+dz,tuck*low)
                    if sit>0:
                        # The lower strand hangs over the lip. Rotate the cross
                        # section through the bend, flattening only under load.
                        travel=sit_travel(sit)
                        knots=[.11,.25,.43,.49,.54,.59,.68,.82,.96,1.06,1.2,1.4,1.54]
                        def line(values):return np.interp(y,knots,values)
                        x=line([.472,.478,.483,.478,.464,.451,.367,.285,.186,.114,.09,.08,.067])
                        h=line([.163,.30,.45,.512,.566,.592,.582,.58,.587,.7,.87,1.076,1.216])
                        d=line([.896,.889,.875,.868,.852,.812,.694,.51,.28,.177,.17,.168,.19])
                        pitch=line([0,0,.06,.24,.68,1.33,1.57,1.57,1.29,.19,0,0,0])
                        flat=line([1,1,1,1,.86,.65,.35,.29,.39,1,1,1,1])
                        # Blend in world space so the pelvis cannot drag the tips back.
                        free=1.07-v[:,2]
                        weight=np.clip((1.43-y)/.26,0,1)
                        target=mix(free,d-dz*np.cos(pitch),travel)
                        v[:,2]=mix(v[:,2],1.07-.71*travel-target,weight)
                        # Fan out behind the knees before the shins settle.
                        spread=ease(sit/.74)
                        v[:,0]=mix(v[:,0],sign*x+dx,mix(travel,spread,low)*weight)
                        height=mix(y,h-dz*flat*np.sin(pitch),travel)
                        v[:,1]=mix(v[:,1],height+drop,weight)
                if linked and i==3:
                    self.arms(v,self.rest[idx],state)
            p[idx]=v
        if linked:
            p[:,0]+=sway+.028*turnstep
            p[:,1]-=drop
        else:
            p[:,0]+=.026*stride*math.cos(phase)+.028*turnstep
            p[:,1]+=-.366*sit-.023*load+.012*stride*math.cos(2*phase)-.016*turnstep
        c,s=math.cos(state.yaw),math.sin(state.yaw)
        x,z=p[:,0].copy(),p[:,2].copy()
        p[:,0]=c*x+s*z+state.pos[0]
        p[:,2]=-s*x+c*z+state.pos[1]
        return p

font=ImageFont.truetype('arial.ttf',16)
large=ImageFont.truetype('georgia.ttf',26)
def caption(state):
    im=Image.new('RGBA',(800,78))
    d=ImageDraw.Draw(im)
    side=state.side or state.candidate
    ink=(255,199,125) if side==1 else (139,212,255)
    if isinstance(state,Passage) and state.lock and not state.side:
        hint='W   Approach      S   Retreat' if state.distance else 'W   Approach      Drag   Reconsider'
        d.text((400,58),hint,font=font,anchor='mm',fill=(223,218,209,229))
        if state.elapsed<2.4:
            alpha=int(255*ease(state.elapsed/.28)*(1-ease((state.elapsed-1.2)/1.2)))
            d.text((400,20),'I promise.' if state.lock==1 else "It's Jinx now.",font=large,anchor='mm',fill=(*ink,alpha))
    elif state.side and state.age<3 and not isinstance(state,Passage):
        alpha=int(255*ease(state.age/.32)*(1-ease((state.age-1.7)/1.25)))
        phrase='I promise.' if side==1 else "It's Jinx now."
        d.text((400,35),phrase,font=large,anchor='mm',fill=(*ink,alpha))
    elif not state.side:
        hint='W A S D   /   ARROWS     ·     Walk toward a chair' if state.walk else 'DRAG     ·     Align and hold for 2 seconds'
        d.text((400,24),hint,font=font,anchor='mm',fill=(226,224,220,235))
        if state.hold:
            d.line((300,51,500,51),(76,74,83),2)
            d.line((300,51,300+200*state.hold,51),ink,3)
    elif state.age>state.orbit_time:
        d.text((400,59),'DRAG   Orbit       R   Replay',font=font,anchor='mm',fill=(199,194,198,200))
    return im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
