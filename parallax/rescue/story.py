from parallax.projection import compose
"""Local staging axes: right, up, toward the audience. Interior faces +X."""
from math import cos,sin,pi
import numpy as np
from PIL import Image,ImageDraw

N=96
UNIT=.034
MID=N*UNIT/2
HIT=.70
def ease(t,a,b):
    f=max(0,min(1,(t-a)/(b-a)))
    return f*f*(3-2*f)

def targets():
    img=Image.new('L',(N,N))
    d=ImageDraw.Draw(img)
    def disc(x,y,r,k=255):
        d.ellipse((x-r,y-r,x+r,y+r),k)
    d.rectangle((36,0,59,9),255)
    d.rectangle((29,7,66,11),255)
    for x in (21,74):
        disc(x,29,10);disc(x,29,6,0)
    d.rounded_rectangle((23,10,72,45),14,255)
    for x in (36,59):
        disc(x,24,8,0);disc(x,24,4);disc(x,24,2,0)
    d.polygon([(44,30),(51,30),(48,26)],0)
    d.rounded_rectangle((29,34,66,41),3,0)
    for x in range(32,65,6):d.rectangle((x,34,x+3,38),255)
    d.rectangle((42,44,53,50),255)
    d.rounded_rectangle((30,49,65,89),13,255)
    for sign in (-1,1):
        x=48+sign*26
        d.line((48,56,x,63),255,5)
        d.ellipse((x-5,46,x+5,81),255)
        d.line((x,51,x,76),0,2)
        x=48+sign*12
        d.rounded_rectangle((x-8,85,x+8,95),4,255)
    d.polygon([(48,54),(61,67),(48,82),(34,67)],0)
    d.polygon([(48,60),(55,67),(48,76),(41,67)],255)
    # Each course has independent jagged outer and inner edges.
    wall=np.zeros((N,N),bool)
    for j,(left,right) in enumerate([(48,48),(48,48),(40,59),(29,66),(31,72),(25,69),
          (22,74),(26,70),(18,73),(23,77),(20,71),(23,73),(17,77),(21,71),(16,75),(12,82)]):
        row=wall[j*6:j*6+6]
        row[:,(j*7)%10:left]=True
        row[:,right:96-(j*3)%8]=True
        if j:
            row[0,10:86]=False
        row[1:,12+j%4::21]=False
    return np.asarray(img)>0,wall

def fragments():
    a,b=targets()
    # Avoid projecting the entire cloud onto a diagonal sheet.
    v=compose(a,b,'scatter',seed=19)
    y,x,z=np.nonzero(v)
    return np.column_stack([x+.5-N/2,N-y-.5,N/2-z-.5]).astype('f4')*UNIT

def positions(points,t):
    # Analytic, reversible trajectories; no camera argument.
    f=ease(t,.585,HIT)
    h=max(0,(t-HIT)/.3)
    start=np.array([0,.38,2.4])
    seed=np.sin(points*37+points[:,[1,2,0]]*87)
    pos=start+(points-start)*f+seed*(f*(1-f)*1.35)
    pos+=h*((points-[0,1,0])*1.55+seed*1.9)
    pos[:,1]+=h*1.5-5*h*h
    if h>0:pos[:,1]=np.maximum(pos[:,1],.015+.055*h*abs(seed[:,0]))
    return pos.astype('f4')

def caption(t,inside):
    if t>=.82:return '出口被掩埋' if inside else '她只看见蓝光吞没了厂房'
    if t>=.585:return '冲击波穿过了逃生路线' if inside else '猴子响了。'
    if inside:
        if t<.37:return 'Mylo 在解锁，Claggor 在破墙'
        if t<.51:return '锁已松开，最后几块砖还在落下'
        return 'Vander 已脱锁，缺口已经能通行'
    return '她想帮姐姐救出 Vander' if t<.22 else '她放出了猴子。墙后发生了什么，她看不见。'

