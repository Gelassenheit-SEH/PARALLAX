"""Room coordinates in metres. Door hinge and collisions share the same transform."""
import math
import random
import numpy as np

HINGE = (1.28, 3.5)
LENGTH = 2.56

def build(angle):
    blocks, walls = [], []
    rng = random.Random(7)
    def box(x,y,z,w,h,d,color,yaw=0,solid=False):
        rgb = [int(color[i:i+2],16)/255 for i in (0,2,4)]
        blocks.append([x,y,z,w,h,d,yaw,*rgb])
        if solid:
            walls.append((x,z,w/2,d/2,math.cos(yaw),math.sin(yaw)))
    wood='704334'
    iron='33292b'
    brass='b87a40'
    for i in range(36):
        x = -5.25+.30*i
        for j in range(5):
            box(x,-.05,-5+3*j+(i%3)*.72,.296,.10,2.994,rng.choice(['734334','704031','60372f','684033']))
    for x,z,w,d in [(0,-4,10,.22),(-5,1.5,.25,11),(5,1.5,.25,11),(0,7,10,.22),
                    (-3.14,3.5,3.72,.23),(3.14,3.5,3.72,.23)]:
        box(x,2,z,w,4,d,'654137',solid=True)
        box(x,.16,z,w+.09,.32,d+.09,iron)
        box(x,1.1,z,w+.07,.07,d+.07,wood)
    box(0,3.4,3.5,2.56,1.2,.23,wood)
    box(0,4,1,10,.2,12,iron)
    for x in (-1.33,1.33):
        box(x,1.44,3.5,.19,2.88,.42,'482820')
        box(x,1.44,3.73,.11,2.88,.05,brass)
        for y in (.2,1,2.6):
            box(x,y,3.77,.05,.05,.04,iron)
    box(0,2.85,3.5,2.9,.14,.44,iron)
    # Pivot local coordinates around the right jamb.
    c,s = math.cos(angle), math.sin(angle)
    def door(u,y,v,w,h,d,col,solid=False):
        box(HINGE[0]-u*c+v*s,y,HINGE[1]+u*s+v*c,w,h,d,col,angle,solid)
    door(1.28,1.4,0,2.56,2.78,.11,'553229',True)
    for sign in (-1,1):
        for i in range(8):
            door(.16+i*.32,1.4,.061*sign,.31,2.74,.02,rng.choice(['734330','593526','623927']))
        for y in (.23,1.18,2.54):
            door(1.28,y,.09*sign,2.55,.125,.06,iron)
            for u in (.12,.42,2.14,2.44):
                door(u,y,.13*sign,.045,.045,.025,brass)
        for y in (.99,1.37):
            door(2.32,y,.16*sign,.09,.07,.20,brass)
        door(2.32,1.18,.27*sign,.065,.45,.065,brass)
    # Rear wall blocks, ribs, heating ducts and grate.
    for j in range(12):
        for i in range(12):
            box(-4.9+.86*i+.43*(j%2),.16+j*.32,-3.88,.852,.31,.06,
                rng.choice(['613a30','754635','663c31','744033']))
    for x in (-4,-1.7,1.7,4):
        box(x,2,-3.75,.22,4,.26,iron)
        box(x,3.75,0,.24,.28,8,wood)
    for y in (2.85,3.18):
        box(0,y,-3.54,10,.18,.18,'915737')
        for x in range(-4,5):
            box(x,y,-3.54,.08,.24,.24,iron)
    box(0,1.6,-3.77,2.1,1.76,.19,iron)
    for i in range(13):
        box(-.9+i*.15,1.6,-3.63,.046,1.55,.08,'88604a')
    # Low sofa and smaller tilted armchair.
    for x,z,yaw,width in [(-2,-1.32,.40,3.4),(1.68,-1.85,-.48,1.75)]:
        walls.append((x,z,width/2,.59,math.cos(yaw),math.sin(yaw)))
    # Rug, plank table and lamp.
    box(0,.008,-.15,4.3,.012,3.1,'58242a')
    for i in (-1,1):
        box(0,.017,-.15+i*1.41,4.11,.008,.04,brass)
        box(i*2,.017,-.15,.035,.008,2.8,brass)
    walls.append((0,0,1.14,.53,1,0))
    for i in range(5):
        box(0,.525,(i-2)*.21,2.28,.04,.204,'93563a')
    for x in (-.89,.89):
        box(x,.56,0,.07,.025,1.06,iron)

    for y,w,h,col in [(.59,.36,.08,iron),(.66,.24,.08,brass),(.805,.20,.23,'ffffdf'),(.95,.28,.055,iron),(1,.17,.05,brass)]:
        box(0,y,0,w,h,w,col)
    for x in (-.11,.11):
        box(x,.81,0,.018,.26,.018,iron)
    for x in (-.89,.89):
        for z in (-.42,.42):
            box(x,.58,z,.046,.022,.046,brass)
    for y in (.72,.90):
        box(0,y,0,.25,.022,.25,iron)
    # Inner grab rail on the left jamb.
    box(-.665,.99,3.69,.052,.59,.056,brass)
    for y in (.70,1.28):
        box(-.98,y,3.69,.68,.045,.053,iron)
    walls.append((-.93,4.17,.34,.095,math.cos(1.06),math.sin(1.06)))
    for i in range(240):
        r=rng.uniform(.003,.012)
        box(rng.uniform(-3,3),rng.uniform(.36,3.1),rng.uniform(-2,3),r,r,r,'000000')
        blocks[-1][-3]=-4
    return np.array(blocks,'f4'), walls


def free(x,z,walls):
    for a,b,w,d,c,s in walls:
        u,v = x-a,z-b
        if abs(c*u-s*v)<w+.20 and abs(s*u+c*v)<d+.20:
            return False
    return True
