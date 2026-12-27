"""Measure visible Cait samples and which foreground actor covers the rest."""
import numpy as np
from PIL import Image
def sweep(inspect,out):
    seq=list(range(-13,-73,-1))
    rows=[]
    frames=[]
    for i,k in enumerate(seq+seq[::-1]):
        save=f'orbit{-k:02}' if i<len(seq) and (k%4==0 or k==-13) else None
        a,b=inspect(k/4,save)
        mask=b[:,:,0]==255
        counts=(a[mask]==255).sum(axis=0)
        rows.append([k/4,*counts,mask.sum()-counts.sum()])
        if save:
            frames.append(Image.open(out/(save+'.png')).resize((640,360)))
    assert rows[:len(seq)]==rows[len(seq):][::-1]

    assert rows[0][1]==0 and rows[len(seq)-1][1]>0
    np.savetxt(out/'coverage.csv',rows,delimiter=',',header='yaw,Cait,Vi,Jinx,stage',comments='',fmt='%.2f')
    frames[0].save(out/'reveal.gif',save_all=True,append_images=frames[1:]+frames[-2:0:-1],duration=105,loop=0)
    for k in range(0,360,10):
        inspect(k,None)



