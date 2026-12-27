"""GPU regression: fixed-time drags, reverse and oscillate across the peaks."""
import glfw as g
import numpy as np
from PIL import Image, ImageDraw


def sweep(win,player,capture,out,label):
    folder=out/'orbit'
    folder.mkdir(exist_ok=True)
    for sec in (0,8.66,12.8,16):
        player.seek(sec/16)
        player.key(win,g.KEY_1,0,g.PRESS,0)
        player.mouse(win,g.PRESS,.1,.42)
        def frame(a):
            player.move(.1+a/138)
            assert not player.play and player.t==sec/16
            return capture().crop((0,42,960,472))
        angles=np.arange(361)*.25
        prev=None
        scores=[]
        checks={}
        grid=Image.new('RGB',(1200,9*134))
        for i,a in enumerate(angles):
            im=frame(a)
            if i%10==0 and i<360:
                grid.paste(im.resize((300,134)),(i//10%4*300,i//40*134))
            arr=np.asarray(im)[::2,::2].astype('int16')
            checks[i]=arr.astype(np.uint8)
            if prev is not None:
                scores.append((np.mean(np.max(abs(arr-prev),axis=2)>36)*100,a))
            prev=arr
        mismatches=[]
        def compare(im,i):
            delta=np.abs(np.asarray(im)[::2,::2].astype('int16')-checks[i]).max(axis=2)
            if delta.any():
                mismatches.append((i/4,int(np.count_nonzero(delta)),int(delta.max())))
        for i in range(360,-1,-1):
            compare(frame(angles[i]),i)
        peaks=[]
        for score,a in sorted(scores,reverse=True):
            if all(abs(a-b)>3 for b in peaks):peaks.append(a)
            if len(peaks)==6:break
        base=folder/('before_'+str(sec)+'.txt')

        critical=list(map(float,base.read_text().split())) if base.exists() else peaks
        sheet=Image.new('RGB',(960,6*158))
        for j,a in enumerate(critical):
            for delta in (-.25,0,-.25,0):
                shot=frame(a+delta)
                compare(shot,round((a+delta)*4))
                tile=shot.resize((480,215)).crop((0,25,480,183))
                ImageDraw.Draw(tile).text((4,3),str(a+delta),'white')
                sheet.paste(tile,(0 if delta else 480,j*158))
        # Re-cross new peaks as well as the original problem angles.
        for a in peaks:
            for step in (0,-1,0,-1):
                i=round(a*4)+step
                compare(frame(i/4),i)
        player.mouse(win,g.RELEASE,0,0)
        print(sec,"differences",len(mismatches),sorted(mismatches,key=lambda d:-d[1])[:5],flush=True)
        assert not mismatches, mismatches[:5]
        prefix=folder/(label+'_'+str(sec))
        sheet.save(str(prefix)+'.jpg',quality=92)
        grid.save(str(prefix)+'_grid.jpg',quality=90)
        np.savetxt(str(prefix)+'.csv',scores,fmt='%.5f',delimiter=',',header='percent_changed,end_angle')
