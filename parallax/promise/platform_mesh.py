"""Encounter deck adapted from 11_signal with a fully supported stair arch."""
from parallax.rescue.stage import Stage
from parallax.rescue.poses import mix,up

from math import sin,cos,pi
import numpy as np
V=np.array
gold='dea659'
steel='355270'
dark='15253c'
light='86edff'

def arc(s,fn,start,end,n,r,c):
    a=fn(start)
    for t in np.linspace(start,end,n+1)[1:]:
        b=fn(t)
        s.rod(a,b,r,c)
        a=b





def scene():
    s=Stage()
    s.inside=False
    b,r=s.box,s.rod
    rng=np.random.default_rng(34)
    # Receding tiers of industrial skyline
    for row in range(3):
        for i in range(-17,18):
            if i>4+row*2:continue
            x,z=i*2.4,-8-row*5+rng.uniform(-1,1)
            y=rng.uniform(-3,3)+row*2
            b(x,y-9,z,2.23,18,2,dark)
            b(x,y,z,2.4,.14,2.2,steel)
            s.shape((x,y,z),(.94,.84,.94),'27435a',10)
            r((x+.75,y,z),(x+.75,y+2,z),.14,dark)
            for j in range(8):
                b(x+rng.uniform(-.85,.85),y-rng.uniform(.4,6),z+1.02,.13,.32,.05,rng.choice(['8fba87','dda362','508587']))
    for x in (17,23):
        for z in range(-6,6,3):
            h=rng.uniform(0,6)
            b(x,h-8,z,2,16,2.8,dark)
            for j in range(7):b(x-1.01,h-j*.74,z+.5,.05,.23,.45,'8cba8f')
    for x in (-3,3):
        for z in (-1,1):
            b(x,-3.13,z,.34,5.74,.34,dark)
            r((x,-3,z),(0,-.22,z),.13,steel)
    for i in range(-19,20):
        x=i*.22
        d=5.6*(1-(x/4.46)**2)**.5
        b(x,-.13,0,.219,.26,d,('364960','40556a','394b63')[i%3])
        for sign in (-1,1):
            b(x,-.17,sign*d/2,.221,.36,.09,dark)
            if i%2==0:b(x,.006,sign*(d/2-.14),.054,.015,.054,gold)
    def rim(a,y):return V([4.24*cos(a),y,2.69*sin(a)])
    for i in range(-19,19):
        a=i*pi/22
        p,q=rim(a,0),rim(a+pi/22,0)
        r(p,p+.83*up,.024,steel)
        for y in (.16,.79,.84):r(p+y*up,q+y*up,.018,steel if y<.8 else '708594')
        arc(s,lambda t:mix(p,q,.5+.34*sin(t))+up*(.46+.29*cos(t)),0,2*pi,10,.013,steel)
        r(p+.15*up,q+.16*up,.02,dark)
    for k in range(19):
        b(-4.4-.26*k,-.26-.18*k,0,.27,.16,1.84,steel)
        for j in (-1,1):
            p=V([-4.4-.26*k,-.18*(k+1),.9*j])
            if k%3==0:r(p,p+.8*up,.032,dark)
            r(p+.8*up,p+V([.26,.98,0]),.031,'6992a6')
    # Pipework beneath the deck and across the distant roofs
    for x in (-2.8,2.8):
        r((x,-3.9,.44),(x,-.32,.44),.14,steel)
        for y in (-.6,-1.9,-3.1):b(x,y,.44,.39,.09,.39,gold)
    for z in (-.7,.7):
        r((-3,-.69,z),(3,-.69,z),.095,steel)
        for i in range(-3,3):
            r((i,-.69,z),(i+.5,-.16,z),.044,steel)
            r((i+1,-.69,z),(i+.5,-.16,z),.044,steel)
    # Covered lower stair. Occlusion is geometric from every angle.
    for j in (-1,1):
        r((-9,-3.67,.78*j),(-4.25,-.35,.78*j),.105,dark)
        for k in range(7,19):
            x=-4.4-.26*k
            y=-.18*(k+1)
            b(x,y+1,j*1.01,.264,2.35,.12,dark)
            b(x,y+2.15,0,.27,.14,2.2,steel)
            b(x,y+1,j*1.09,.033,2.31,.043,steel)
    b(-9.19,-2.35,0,.15,2.38,2.13,dark)
    # Curved overhead gantry set behind the stair opening
    # Both ribs stand on deck planks inside the elliptical railing.
    for x in (-3.43,-3.04):
        for rad in (1.26,1.53):
            arc(s,lambda a:(x,2+rad*sin(a),-rad*cos(a)),0,pi,32,.047,steel)
            for j in (-1,1):
                b(x,1,j*rad,.094,2,.094,dark)
                b(x,.093,j*rad,.166,.186,.162,steel)
                b(x,.182,j*rad,.174,.026,.169,gold)
        for a in np.linspace(0,pi,17):
            r((x,2+1.26*sin(a),-1.26*cos(a)),(x,2+1.53*sin(a),-1.53*cos(a)),.019,gold)
    for a in np.linspace(0,pi,17):
        b(-3.235,2+1.53*sin(a),-1.53*cos(a),.39,.061,.061,dark)
    for j in (-1,1):
        for h in (.38,1.15,1.93):
            b(-3.235,h,j*1.53,.39,.048,.07,steel)
    for x in (-3.65,3.65):
        for j in (-1,1):
            b(x,-.34,j*.93,.24,.09,.45,'efbb76')
    return np.concatenate(s.parts)



