"""Run in Blender with Characters.blend open."""
import bpy, numpy as np
from pathlib import Path
rows=[]
groups=[]
def group(name):
    if name.startswith(('Boot','Trouser leg','Pinstripe','Buckle','Sole','Laces','Calf')): return 1
    if name.startswith(('Woven','Ferrule','Tassel')): return 2
    if name.startswith(('Upper arm','Shoulder','Cloud','Glove','Wrap','Wrist','Palm','Finger','Polish','Thumb')):return 3
    return 0
for o in bpy.data.collections['Jinx | Standing'].objects:
    for part in ([o] if o.type=='MESH' else o.instance_collection.objects):
        if part.type!='MESH': continue
        m=part.data
        m.calc_loop_triangles()
        for tri in m.loop_triangles:
            color=np.array(m.materials[tri.material_index].diffuse_color[:3])**.455
            for i in tri.vertices:
                v=m.vertices[i].co
                if part!=o: v=o.matrix_world@v
                x,y,z=v
                groups.append(group(part.name) if part==o else 0)
                rows.append((y,z,-x,*color))
a=np.array(rows,'f4')
print(a.min(0),a.max(0))
np.savez_compressed(Path(__file__).with_name('actor.npz'),figure=a,groups=np.array(groups,'u1'))
