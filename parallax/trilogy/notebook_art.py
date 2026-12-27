"""Sketch pages. RGB is ink transmission, alpha the time each stroke is written."""
from pathlib import Path
from math import sin,cos,tau,hypot
import random
from PIL import Image,ImageDraw,ImageFont

FONTS=Path(__file__).resolve().parents[2]/'assets/fonts'
INK='#49332d'
LIGHT='#ae927c'
BLUE='#0677dc'
RED='#bb3855'

def page(act):
    im=Image.new('RGBA',(1920,1080),(255,255,255,0))
    d=ImageDraw.Draw(im)
    rng=random.Random(35)
    def line(points,c=INK,w=1.8,t=.12,duration=.09):
        path=[]
        for (x,y),(a,b) in zip(points,points[1:]):
            n=max(1,round(hypot(a-x,b-y)/6))
            for k in range(n):
                path.append((round(2*(x+(a-x)*k/n+rng.uniform(-.6,.6))),round(2*(y+(b-y)*k/n+rng.uniform(-.6,.6)))))
        path.append(tuple(round(2*x) for x in points[-1]))
        for i,(a,b) in enumerate(zip(path,path[1:])):
            d.line([a,b],c+f'{int(255*(t+duration*i/len(path))):02x}',max(1,round(2*w+rng.uniform(-.8,.8))))
    def ring(x,y,r,c=INK,w=1.6,t=.14,ratio=1):
        line([(x+r*cos(k*tau/52),y+ratio*r*sin(k*tau/52)) for k in range(54)],c,w,t)
    def text(x,y,s,size,c,t,span=.11,script=False):
        font=ImageFont.truetype(str(FONTS/('ReenieBeanie.ttf' if script else 'NanumPenScript.ttf')),size*2)
        for i,ch in enumerate(s):
            d.text((round(x*2),round(2*y+2*sin(i*1.71))),ch,font=font,anchor='ls',
                   fill=c+f'{int(255*(t+span*i/len(s))):02x}')
            x+=font.getlength(ch)/2
    def arrow(pts,t):
        line(pts,INK,1.25,t)
        (x,y),(a,b)=pts[-2:]
        dx,dy=a-x,b-y
        r=hypot(dx,dy)
        line([(a-(dx*11+dy*5)/r,b-(dy*11-dx*5)/r),(a,b),(a-(dx*11-dy*5)/r,b-(dy*11+dx*5)/r)],INK,1.5,t+.08,.015)
    # Construction marks and dry graphite hatching.
    for x,y in [(85,90),(875,90),(85,450),(875,450)]:
        line([(x-10,y),(x+10,y)],LIGHT,1)
        line([(x,y-10),(x,y+10)],LIGHT,1)
    if act==0:
        for y in (153,222,340,398):line([(113,y),(538,y-2)],LIGHT,.7)
        line([(332,48),(333,423)],LIGHT,.8)
        ring(332,163,106,LIGHT,.7)
        for j in [-1,1]:
            def mirror(pts):return [(332+j*x,y) for x,y in pts]
            ring(332+j*79,154,23)
            ring(332+j*79,154,15,LIGHT)
            line(mirror([(0,69),(36,73),(62,94),(73,129),(68,185),(48,208),(22,219),(0,219)]),INK,2.6)
            line(mirror([(0,112),(33,103),(54,116),(60,146),(42,168),(49,185),(28,202),(0,204)]))
            ring(332+j*29,141,13,RED,2.7,.24)
            ring(332+j*29,141,6,RED,4,.27)
            line(mirror([(0,189),(22,187),(33,177)]))
            line(mirror([(30,219),(57,244),(66,333),(51,354),(0,357)]),INK,2.6,.18)
            ring(332+j*61,246,12,INK,2,.22)
            line(mirror([(71,241),(114,265),(150,231),(162,241),(117,288),(62,259)]),INK,2,.22)
            line(mirror([(129,206),(141,201),(184,257),(175,265),(129,206)]),INK,2.6,.24)
            line(mirror([(170,195),(191,174)]),RED,2,.31)
            line(mirror([(184,213),(208,204)]),RED,2,.32)
            line(mirror([(19,358),(24,379),(16,396),(84,396),(81,380),(55,369),(48,355)]),INK,2.3,.22)
            for k in range(6):line(mirror([(41+k*4,100),(35+k*4,88+k)]),INK,.8,.2)
        ring(332,288,45,INK,2,.27)
        ring(332,288,40,LIGHT,1,.3)
        line([(300,283),(318,258),(351,262),(367,287),(341,321),(309,306),(300,283),(350,262),(341,321),(318,258)],BLUE,3,.32)
        arrow([(600,135),(550,146),(502,181)],.28)
        text(609,140,'clap twice!',37,RED,.32)
        arrow([(595,252),(501,290),(387,286)],.33)
        text(602,250,'power source',34,INK,.37)
        ring(755,336,49,LIGHT,1,.23)
        for r in [36,22,9]:ring(755,336,r,INK,1.4,.29)
        for i in range(12):
            a=i*tau/12
            line([(755+r*cos(a+u),336+r*sin(a+u)) for r,u in [(36,0),(45,0),(45,.22),(36,.22)]],INK,1.5,.31)
        text(242,476,"This time, it'll work.",61,BLUE,.43,.19)
        line([(488,485),(651,478),(701,480),(550,489)],BLUE,2,.62,.06)
    else:
        # Flare in local axial coordinates, muzzle at (411,156).
        def pt(x,y):return (411+.8*x-.6*y,156+.6*x+.8*y)
        def rod(points,c=INK,w=2,t=.14):line([pt(*q) for q in points],c,w,t)
        rod([(0,-56),(0,380)],LIGHT,.8)
        for j in [-1,1]:
            rod([(j*x,y) for x,y in [(0,0),(45,0),(49,20),(40,27),(34,244),(44,250),(44,269),(0,269)]],INK,2.6)
            rod([(j*26,32),(j*22,240)],LIGHT,1)
            for y in [63,126,189]:
                rod([(j*14,y-14),(j*20,y),(j*13,y+17),(j*9,y),(j*14,y-14)],INK,1.7,.2)
        for y in (15,27,237,248,256):rod([(-40,y),(40,y)])
        for y in range(36,224,9):rod([(-36,y),(-27,y+6)],INK,.9,.23)
        rod([(-11,270),(-10,297),(10,297),(11,270)])
        ring(*pt(0,319),23,INK,2.4,.25)
        ring(*pt(0,319),18,LIGHT,1,.26)
        text(107,264,'pull',34,INK,.24)
        arrow([(161,275),(177,324),(204,384)],.26)
        text(548,197,'Light it up.',56,INK,.18,.11,True)
        text(504,270,"And I'll find you.",54,INK,.3,.13,True)
        text(553,363,'I promise.',71,RED,.43,.13,True)
        line([(552,377),(684,371),(807,374),(611,382)],RED,1.9,.55,.045)
        line([(565,380),(680,375),(796,378),(717,383),(586,388),(498,376),(450,345),(427,300),(426,245),(444,189),(411,156)],BLUE,2.8,.585,.112)
        line([(411,156),(420,132),(418,108),(441,83),(445,62),(460,52)],BLUE,4,.69,.055)
        line([(414,157),(435,133),(439,115),(453,100)],BLUE,2,.69,.05)
    return im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
