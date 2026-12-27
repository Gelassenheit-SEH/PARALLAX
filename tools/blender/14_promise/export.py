"""blender -b --factory-startup -P export.py"""
from pathlib import Path
import bpy,numpy as np
here=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(here.parents[1]/'output/12_embrace/v4/Embrace.blend'))
parts={}
for name in ['Vi','Jinx']:
    rows=[]
    for o in bpy.data.collections[name+' • embrace'].objects:
        m=o.data
        if name=='Jinx' and o.name.startswith('Upper arm'):
            from mathutils import Vector
            a,b=[sum((v.co for v in list(m.vertices)[i:i+10]),Vector())/10 for i in (0,20)]
            axis=(b-a).normalized()
            u=Vector((0,1,0))
            u=(u-axis*u.dot(axis)).normalized()
            v=axis.cross(u)
            for i,p in enumerate(m.vertices):
                j=i//10
                t=2*np.pi*(i%10)/10
                p.co=a.lerp(b,(0,.56,1)[j])+(.044,.038,.036)[j]*(u*np.cos(t)+v*np.sin(t))
            print('straightened',o.name)
        m.calc_loop_triangles()
        colors=[np.maximum(mat.diffuse_color[:3],0)**.455 for mat in m.materials]
        offsets=np.zeros((len(m.vertices),12),'f4')
        if m.shape_keys:
            for k,key in enumerate(list(m.shape_keys.key_blocks)[1:]):
                for i,v in enumerate(m.vertices):
                    x,y,z=key.data[i].co-v.co
                    offsets[i,3*k:3*k+3]=(x,z,-y)
        for tri in m.loop_triangles:
            for i in tri.vertices:
                x,y,z=o.matrix_world@m.vertices[i].co
                rows.append((x,z,-y,*colors[tri.material_index],*offsets[i]))
    parts[name]=np.array(rows,'f4')
    print(name,len(rows))
np.savez_compressed(here/'embrace.npz',**parts)

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here.parents[1]/'output/14_promise/Embrace.blend'))
