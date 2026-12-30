"""A little faceted metalwork kit. All dimensions are in world units."""
import numpy as np
from math import sin,cos,pi
V=np.array
tau=2*pi
up=V([0.,1.,0.])
brass=V([.65,.38,.21])
iron=V([.22,.15,.16])
bone=V([.86,.73,.58])
ink=V([.041,.024,.051])
rose=V([.87,.17,.33])

class Mesh:
    def __init__(self,quad):
        self.quad=quad

    def lathe(self,p,profile,c,n=12,scale=(1,1,1),tilt=0):
        rings=[]
        for h,r in profile:
            ring=[]
            for i in range(n):
                a=i*tau/n
                x,y,z=V([r*cos(a),h,r*sin(a)])*scale
                ring.append(p+V([x*cos(tilt)-y*sin(tilt),y*cos(tilt)+x*sin(tilt),z]))
            rings.append(ring)
        self.join(rings,c)

    def join(self,rings,c):
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            for i in range(len(a)):
                self.quad(a[i-1],a[i],b[i],b[i-1],V(c)*(.79+.075*((i*7+j*13)%5)))

    def bead(self,p,size,c,tilt=0,n=10):
        self.lathe(p,[(sin(a),cos(a)) for a in np.linspace(-pi/2,pi/2,7)],c,n,size,tilt)

    def wire(self,points,r,c,n=6):
        path=V(points,dtype=float)
        rings=[]
        axis=V([0.,0.,1.])
        for j,p in enumerate(path):
            d=path[min(len(path)-1,j+1)]-path[max(0,j-1)]
            d/=np.linalg.norm(d)+1e-12
            if abs(d@axis)>.97:axis=V([1.,0.,0.])
            u=np.cross(d,axis)
            u/=np.linalg.norm(u)+1e-12
            axis=np.cross(u,d)
            width=r if np.isscalar(r) else r[j]
            rings.append([p+width*(cos(i*tau/n)*u+sin(i*tau/n)*axis) for i in range(n)])
        self.join(rings,c)

teal=V([.14,.47,.59])
wine=V([.44,.073,.135])
