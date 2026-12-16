import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
import numpy as np
s=fresh()
archive=np.load(blend/'Hinterland.npz')
xs=archive['xs'];ys=archive['ys'];z=archive['z'];colors=archive['c']
N=len(xs)
def rock():
    x,y=np.meshgrid(xs-2800.,ys)
    xyz=np.stack([x,-y,z],axis=2).reshape(-1,3)*100.
    p=np.arange(N*N,dtype=np.int32).reshape(N,N)
    # Cross each patch along the shallower diagonal.
    a,b,c,d=p[:-1,:-1],p[:-1,1:],p[1:,1:],p[1:,:-1]
    allow=np.max(np.stack([z[:-1,:-1],z[:-1,1:],z[1:,1:],z[1:,:-1]]),axis=0)>-8
    up=np.abs(z[:-1,:-1]-z[1:,1:])<np.abs(z[1:,:-1]-z[:-1,1:])
    abc=np.where(up[:,:,None],np.stack((a,c,b,a,d,c),axis=2),np.stack((a,d,b,d,c,b),axis=2))
    faces=abc[allow].reshape(-1,3)
    data=bpy.data.meshes.new('SM_Hinterland')
    data.vertices.add(len(xyz));data.vertices.foreach_set('co',xyz.astype('f').ravel())
    data.loops.add(faces.size)
    data.loops.foreach_set('vertex_index',faces.ravel())
    data.polygons.add(len(faces))
    data.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype=np.int32))
    data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    data.update(calc_edges=True)
    data.materials.append(material('Cliffs'))
    ca=data.color_attributes.new(name='Dye',type='FLOAT_COLOR',domain='POINT')
    c=np.ones((N*N,4),dtype='f')
    c[:,:3]=colors.reshape(-1,3)
    ca.data.foreach_set('color',c.ravel())
    uv=data.uv_layers.new(name='Strata')
    pair=np.stack((x/4700.,y/4700.),axis=-1).reshape(-1,2)
    uv.data.foreach_set('uv',pair[faces.ravel(),:].astype('f').ravel())
    data.update()
    obj=bpy.data.objects.new(data.name,data)
    bpy.context.collection.objects.link(obj)
    print('QIN_HINTERLAND',len(data.vertices),len(data.polygons),flush=True)
    return obj
exchange(rock(),loc=(2800.,0.,0.))
save('Hinterland')
