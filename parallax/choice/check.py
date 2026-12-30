"""Run from the repository root with python -B -m parallax.choice.check."""
from pathlib import Path
import numpy as np
from .choice import Trial,seat

for hz in (24,60,120):
    for side in (1,-1):
        dt=1/hz
        trial=Trial()
        trial.drag(26*side/.105,0)
        for _ in range(hz*2-1):trial.update(dt)
        assert not trial.side
        trial.drag(-26*side/.105,0)
        trial.update(dt)
        assert trial.hold==0
        trial.drag(26*side/.105,0)
        for _ in range(hz*2):trial.update(dt)
        assert trial.side==side
        for x,z in [(-side,1),(0,1),(-side,0)]:
            walk=Trial(True)
            for i in range(hz*4):
                if i<hz:walk.update(dt,x,z)
                else:walk.update(dt,-side,1)
            assert walk.side==side
            high=0
            for _ in range(10*hz):
                walk.update(dt)
                high=max(high,walk.height)
            assert high==1 and walk.sit==1 and np.allclose(walk.pos,seat)
print('Hold, cancel, both walk directions, reveal and seat OK')

from .choice import Passage
for side in (-1,1):
    game=Passage()
    game.drag(side*26/.105,0)
    for _ in range(120):game.update(1/60)
    assert game.lock==side and not game.side
    for _ in range(60):game.update(1/60)
    for _ in range(132):game.update(1/60,forward=1)
    paused=game.pos.copy()
    for _ in range(180):game.update(1/60)
    assert np.array_equal(game.pos,paused) and not game.side
    for _ in range(132):game.update(1/60,forward=-1)
    assert game.follow==0 and np.all(game.pos==0) and game.angle==side*26
    game.drag(-side*52/.105,0)
    assert not game.lock
    for _ in range(360):game.update(1/60)
    assert game.lock==-side and not game.side
    for _ in range(180):game.update(1/60,forward=1)
    assert game.side==-side
    for _ in range(840):game.update(1/60)
    assert game.sit==1 and np.allclose(game.pos,seat)
print('Passage: hold, pause, retreat, reselect, approach and sit OK')

# Holding W through the Jinx threshold must not trigger a second turn.
for hz in (24,60,120):
    g=Passage()
    g.drag(-26/.105,0)
    for _ in range(6*hz):g.update(1/hz,forward=1)
    assert g.side==-1
    heading=[]
    for _ in range(12*hz):
        g.update(1/hz,forward=1)
        heading.append(g.yaw)
        if g.age<7.95:assert abs(g.yaw-np.radians(-26))<1e-7
    assert np.isclose(np.abs(np.diff(heading)).sum(),np.pi)
    assert np.isclose(g.yaw,np.radians(154))
print('Single continuous Jinx pivot at 24/60/120 Hz OK')

# Sample the armrest tubes and a conservative envelope for the cushion.
from .choice import Actor,axis
a=Actor(np.load(Path(__file__).resolve().parents[2]/'assets/models/actor.npz'))
g=Passage();g.drag(-26/.105,0)
def clearance(p):
 p=p.copy();p[:,0]=abs(p[:,0])
 d=np.ones(len(p))
 rails=[(.41,.46,.2),(.435,.903,.38),(.46,.89,.675),(.46,.85,.71),(.42,.46,.63)]
 for x,y,r in zip(rails,rails[1:],[.04,.04,.038,.03]):
  v=np.subtract(y,x)
  d=np.minimum(d,np.linalg.norm(p-x-np.clip((p-x)@v/(v@v),0,1)[:,None]*v,axis=1)-r)
 return d.min()
for i in range(480):
 g.update(1/24,forward=1)
 p=a.pose(g)
 legs=a.parts[1]
 for side in (-1,1):
  boot=legs[(a.rest[legs,1]<.278)&(a.rest[legs,0]*side>0)]
  for_frame=p[boot]-p[boot[0]]
  rest=a.rest[boot]-a.rest[boot[0]]
  assert np.allclose(np.linalg.norm(for_frame,axis=1),np.linalg.norm(rest,axis=1),atol=1e-6)
 # The long plaits stay behind her through the turn and settling.
 hair=a.parts[2]
 hair=hair[a.rest[hair,1]<.88]
 depth=(p[hair][:,[0,2]]-g.pos)@np.array([np.sin(g.yaw),np.cos(g.yaw)])
 if not g.sit:assert depth.mean()>.10
 if g.pivot>0 and g.sit<.02:
  for side in (-1,1):
   tips=hair[(a.rest[hair,1]<.16)&(a.rest[hair,0]*side>0)]
   assert p[tips,1].max()<.20, (g.age,'premature braid lift')

 if g.age<6:continue
 p[:,[0,2]]=p[:,[0,2]]@np.array([[axis[1],axis[0]],[-axis[0],axis[1]]]);p[:,2]+=2.75
 if g.sit:
  tails=p[hair[a.rest[hair,1]<.2]]
  assert tails[:,2].min()>.86 and tails[:,2].max()<1.01,g.age
  assert tails[:,1].max()<.28,g.age
  if g.sit==1:assert np.min(abs(tails[:,0]))>.435
  assert clearance(p[hair])>=0,(g.age,clearance(p[hair]))
  lower=p[np.r_[a.parts[0],legs]]
  lower=lower[lower[:,1]>.36]
  radius=np.hypot(lower[:,0]/1.12,(lower[:,2]-.414)/.89)
  gap=lower[:,1]-np.interp(radius,[0,.37,.47,.50,.501],[.565,.56,.535,.46,-1])
  assert gap.min()>=0,(g.age,gap.min())
  if g.sit==1:assert gap.min()<.006
 idx=a.parts[3]
 hand=idx[a.rest[idx,1]<.845]

 assert clearance(p[idx])>=-.001, g.age
 if g.touch==1:
  tips=p[hand[(a.rest[hand,0]>0)&(a.rest[hand,1]<.76)]]
  assert .571<tips[:,2].min()<.58
  x,h,d=tips[tips[:,1].argmax()]
  assert abs(h-(1.05+.83*(.91+(x-.21)*.52/.34)))<.046
  if g.stroke==0:begin=h
  if g.stroke==1:assert begin-h>.16
 if g.age>11:
  for side in (-1,1):
   assert clearance(p[hand[a.rest[hand,0]*side>0]])<.012
 q=p[a.parts[2]]
 inside=(q[:,0]/.56)**2+((q[:,2]-.414)/.445)**2<1
 assert not np.any(inside & (q[:,1]>.38) & (q[:,1]<.56)),g.age
assert g.sit==1
print('Armrest and cushion sampling OK')
