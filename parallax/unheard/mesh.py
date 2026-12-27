"""Faceted stage models. Local x runs along each seat, z points out of it."""
from pathlib import Path

import numpy as np
from math import cos,sin,pi

def model():
    parts=[]
    material=0
    rng=np.random.default_rng(8)
    def frame(x,y,z,a):
        nonlocal origin,rot
        origin=np.array([x,y,z])
        rot=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
    origin=rot=None
    def emit(tri,col,variation=.12):
        # Furniture carries an unrotated local brush chart. Upholstery follows
        # the roll over the edge, cylindrical parts use their own axis.
        q=np.array(tri).reshape(-1,3)
        x,y,z=q.T
        chart=np.zeros_like(q)
        if material==1:
            chart[:,0]=x
            chart[:,1]=y-.55*z+.065*x*x
        elif material==2:
            chart[:,0]=x
            chart[:,1]=z-.48*y+.028*np.cos(6*x)
        elif material==3:
            chart[:,0]=z
            chart[:,1]=y+.35*abs(x)
        elif material==4:
            chart[:,0]=y
            chart[:,1]=x+z
        elif material==5:
            chart[:,0]=x
            chart[:,1]=y+.55*z
        chart[:,2]=material
        tri=np.array(tri)@rot+origin
        rgb=np.array(list(bytes.fromhex(col)))/255
        tint=rng.uniform(1-variation,1+variation,(len(tri),1))*rgb
        parts.append(np.c_[tri.reshape(-1,3),tint.repeat(3,axis=0),chart])
    def stitch(rings,col,var=.12):
        a,b=rings[:-1],rings[1:]
        c,d=np.roll(a,-1,axis=1),np.roll(b,-1,axis=1)
        emit(np.stack([a,b,c,c,b,d],axis=2).reshape(-1,3,3),col,var)
    def form(pos,radii,col,power=1.,n=8,tilt=0):
        # Superellipsoids: low exponent gives a plump cushion with rounded seams.
        f=lambda x:np.sign(x)*np.abs(x)**power
        u=np.arange(n)*2*pi/n
        v=np.linspace(-pi/2,pi/2,n//2+1)[:,None]
        y=f(np.sin(v))*np.ones_like(u)
        x,z=f(np.cos(v))*f(np.cos(u)),f(np.cos(v))*f(np.sin(u))
        q=np.stack([x,y,z],axis=-1)*radii
        q=q@np.array([[cos(tilt),sin(tilt),0],[-sin(tilt),cos(tilt),0],[0,0,1]])
        stitch(q+pos,col,.035 if n>=16 else .16)
        # Welt follows the same superellipse as the fabric, tucked into the edge.
        if n==24 and material in (1,2):
            if material==1:
                edge=np.stack([f(np.cos(u)),f(np.sin(u)),u*0+.67],axis=-1)
                edge[:,:2]*=(1-.67**(2/power))**(power/2)
            else:
                edge=np.stack([f(np.cos(u)),u*0+.52,f(np.sin(u))],axis=-1)
                edge[:,::2]*=(1-.52**(2/power))**(power/2)
            path=edge*radii+pos
            for a,b in zip(path,np.roll(path,1,axis=0)):
                link(a,b,.008,.008,'b45a40',5)
    def link(a,b,r,t,col,n=7):
        a,b=np.array(a),np.array(b)
        v=(b-a)/np.linalg.norm(b-a)
        u=np.cross(v,[0,0,1] if abs(v[2])<.9 else [0,1,0])
        u/=np.linalg.norm(u)
        phi=(np.arange(n)*2*pi/n)[:,None]
        ring=np.cos(phi)*u+np.sin(phi)*np.cross(v,u)
        stitch(np.stack([a+0*ring,a+ring*r,b+ring*t,b+0*ring]),col)
    gold='d68a4d'
    for x,z,yaw,w in [(-2,-1.32,.40,3.4),(1.68,-1.85,-.48,1.75)]:
        frame(x,0,z,yaw)
        material=1
        form((0,.28,0),(w/2,.16,.60),'59292a',.33,24)
        form((0,.89,-.44),(w/2,.57,.23),'904237',.47,24)
        for i in (-1,1):
            u=i*(w/2-.16)
            material=3
            form((u,.54,0),(.17,.34,.61),'74332c',.55,20)
            link((u,.76,-.55),(u,.76,.56),.18,.19,'ab5433',20)
            for r,depth,col in [(.184,.57,'b76241'),(.145,.58,'623031'),(.116,.585,'a45131'),(.048,.60,gold)]:
                link((u,.76,depth-.013),(u,.76,depth),r,r,col,20)
            form((u,.14,.4),(.09,.14,.09),'4f2823',.55)
            form((i*(w-.64)/4,.48,.16),((w-.65)/4,.14,.48),'ac3940' if x<0 else '92422f',.44,24)
        material=1
        if w>2:
            form((-1.125,.838,.029),(.296,.194,.337),'752736',.73,16,-.48)
        for j in range(-int(w*1.5),int(w*1.5)+1):
            form((j*.30,1.11,-.215),(.024,.024,.021),'45212a')
    material=0
    with np.load(Path(__file__).resolve().parents[2]/'assets/models/childhood.npz') as cast:
        parts.extend([cast['Powder'],cast['Vi'],cast['Mylo']])
    # Forged brass lantern, turned legs and carved table apron.
    frame(0,0,0,0)
    material=4
    for x in (-.89,.89):
        for z in (-.4,.4):
            link((x,.05,z),(x,.45,z),.055,.084,'492026',12)
            for y in (.09,.33,.39):
                form((x,y,z),(.094,.042,.094),'8d4530',.76,12)
    material=5
    form((0,.455,0),(1.15,.077,.54),'73372a',.24,32)
    for y,r,col in [(.58,.196,'673524'),(.63,.142,'cb8646'),(.94,.157,'89452d'),(.98,.099,'452130')]:
        link((0,y-.024,0),(0,y+.024,0),r,r*.86,col,16)
    return np.concatenate(parts).astype('f4')
