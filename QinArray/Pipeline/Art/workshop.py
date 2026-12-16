"""Modular, reproducible Blender mesh shop. Coordinates in UE metres (north, east, up)."""
import bpy,math,os,json,random,sys
from math import pi,cos,sin,sqrt,atan2,exp
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(os.environ.get("QIN_BULK","D:/QinForge"))
out=root/'Art/Exchange'
blend=root/'Art/Blender'
for path in (out,blend):path.mkdir(exist_ok=True,parents=True)
V=Vector
tau=pi*2
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system='METRIC'
    s.unit_settings.scale_length=.01
    s.unit_settings.length_unit='METERS'
    s.render.fps=24
    s.render.engine='CYCLES'
    s.cycles.samples=64
    s.world=bpy.data.worlds.new('Copper sky')
    s.world.color=(.33,.31,.28)
    return s
def s2l(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def rgb(value):
    if type(value)!=str:return value
    return tuple(s2l(int(value[k:k+2],16)/255.)for k in (0,2,4))
def mix(a,b,t):return a+(b-a)*t
def ramp(t,a,b):return min(1,max(0,(t-a)/(b-a)))
def ease(t):return t*t*(3-2*t)
def tint(v,a):return tuple(min(max(0,c*a),1.)for c in rgb(v))
def unreal(q):return (q[0]*100,-q[1]*100,q[2]*100)
def material(name):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    vc=m.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Dye'
    vc.location=(-400,150)
    m.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.71
    if name in ('Bronze','Gilt','Metal','Lacquer'):
        bs.inputs['Metallic'].default_value=.76
        bs.inputs['Roughness'].default_value=.32
    return m
class Model:
    def __init__(self,name,slot='Base'):
        self.name=name
        self.xyz=[];self.colors=[];self.uv=[];self.fx=[]
        self.fs=[];self.smooth=[];self.ids=[];self.slots=[]
        self.use(slot)
        self.origin=V((0,0,0))
        self.mat=Matrix.Identity(3)
        self.shade=1.
        self.defaultfx=(0.,0.)
        self.uvscale=1.
    def use(self,slot):
        if slot not in self.slots:self.slots.append(slot)
        self.id=self.slots.index(slot);return self
    def origin_at(self,p,yaw=0):
        self.origin=V(p);self.mat=Matrix.Rotation(yaw,3,'Z')
    def vert(self,p,col,uv=(0.,0.),fx=None):
        q=self.origin+self.mat@V(p)
        self.xyz.append(unreal(q))
        c=rgb(col)
        self.colors.append((c[0]*self.shade,c[1]*self.shade,c[2]*self.shade,1.))
        self.uv.append(uv)
        self.fx.append(self.defaultfx if fx==None else fx)
        return len(self.xyz)-1
    def face(self,verts,sm=False,rev=False):
        self.fs.append(tuple(verts) if rev else tuple(reversed(verts)))
        self.smooth.append(sm);self.ids.append(self.id)
    def poly(self,points,col,uv=None,fx=None,rev=False,sm=False):
        if uv==None:
            n=(V(points[1])-V(points[0])).cross(V(points[-1])-V(points[0]))
            i=max(range(3),key=lambda k:abs(n[k]))
            uv=[(p[(i+1)%3]/self.uvscale,p[(i+2)%3]/self.uvscale)for p in points]
        self.face([self.vert(p,col,uv[j],fx[j]if fx else None)for j,p in enumerate(points)],sm,rev)
    def quad(self,a,b,c,d,col,uv=None,fx=None,rev=False):
        self.poly([a,b,c,d],col,uv,fx,rev)
    def strip(self,r1,r2,wrap=True,sm=True,rev=False):
        n=len(r1)
        for j in range(n if wrap else n-1):
            k=(j+1)%n
            self.face((r1[j],r1[k],r2[k],r2[j]),sm,rev)
    def rings(self,rows,color,N=10,sm=True,caps=True,phase=0,warp=None,mask=None):
        prev=None
        for i,row in enumerate(rows):
            x,y,z,dx,dy=row[:5]
            ring=[]
            for j in range(N):
                t=phase+tau*j/N
                p=V((x+dx*cos(t),y+dy*sin(t),z))
                if warp:p=warp(p,t,i)
                c=color(p,t,i) if callable(color) else color
                ring.append(self.vert(p,c,(j/N,z/self.uvscale),mask(p,t,i) if mask else None))
            if prev:self.strip(prev,ring,True,sm)
            elif caps:self.face(ring,rev=True)
            prev=ring
        if caps:self.face(prev)
    def box(self,p,size,col,rot=None,fx=None):
        a,b,c=[q*.5 for q in size]
        r=rot if rot!=None else Matrix.Identity(3)
        v=[V(p)+r@V((x,y,z))for z in (-c,c)for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.poly([v[j] for j in face],col,fx=fx)
    def rod(self,p1,p2,r,col,n=8,top=None,sm=True,caps=True,fx=None):
        p1,p2=V(p1),V(p2)
        axis=(p2-p1).normalized()
        i=axis.orthogonal().normalized()
        j=axis.cross(i)
        r2=r if top==None else top
        L=(p2-p1).length
        loops=[]
        for k,(p,rad) in enumerate(((p1,r),(p2,r2))):
            ring=[]
            for t in range(n):
                theta=tau*t/n
                pos=p+rad*(i*cos(theta)+j*sin(theta))
                ring.append(self.vert(pos,col,(t/n,k*L/self.uvscale),fx[k] if fx else None))
            loops.append(ring)
        self.strip(*loops,sm=sm)
        if caps:
            self.face(loops[0],rev=True);self.face(loops[1])
    def ball(self,pos,rr,c,N=10,M=7,rot=None,fx=None):
        if type(rr)in (float,int):rr=(rr,rr,rr)
        prev=None
        for i in range(M+1):
            t=pi*((i+.07)/(M+.14)-.5)
            row=[]
            for j in range(N):
                u=tau*j/N
                p=V((rr[0]*cos(t)*cos(u),rr[1]*cos(t)*sin(u),rr[2]*sin(t)))
                p=V(pos)+(rot@p if rot else p)
                row.append(self.vert(p,c,(j/N,i/M),fx))
            if prev:self.strip(prev,row,True,True)
            else:self.face(row,rev=True)
            prev=row
        self.face(prev)
    def create(self):
        data=bpy.data.meshes.new(self.name)
        data.from_pydata(self.xyz,[],self.fs)
        data.update()
        for slot in self.slots:data.materials.append(material(slot))
        data.polygons.foreach_set('use_smooth',self.smooth)
        data.polygons.foreach_set('material_index',self.ids)
        import numpy as np
        colors=data.color_attributes.new(name='Dye',type='FLOAT_COLOR',domain='POINT')
        colors.data.foreach_set('color',np.asarray(self.colors,dtype='f').ravel())
        ids=np.zeros(len(data.loops),dtype=np.int32)
        data.loops.foreach_get('vertex_index',ids)
        for name,attr in [('Fabric',self.uv),('Motion',self.fx)]:
            layer=data.uv_layers.new(name=name)
            a=np.asarray(attr,dtype='f')[ids]
            if name=='Fabric':
                # The end faces of turned pieces need their own planar islands.
                # Retain per-loop seams without touching the secondary animation channels.
                data.calc_loop_triangles()
                T=np.empty(len(data.loop_triangles)*3,dtype=np.int32)
                data.loop_triangles.foreach_get('loops',T)
                T=T.reshape(-1,3)
                e=a[T[:,1]]-a[T[:,0]]; f=a[T[:,2]]-a[T[:,0]]
                bad=np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])<1.e-10
                if np.any(bad):
                    poly=np.empty(len(T),dtype=np.int32)
                    data.loop_triangles.foreach_get('polygon_index',poly)
                    pos=np.asarray(self.xyz,dtype='f')
                    for idx in np.unique(poly[bad]):
                        face=data.polygons[int(idx)]
                        n=face.normal
                        d=max(range(3),key=lambda k:abs(n[k]))
                        ix=slice(face.loop_start,face.loop_start+face.loop_total)
                        points=pos[ids[ix]][:,[ (d+1)%3,(d+2)%3 ]]
                        a[ix]=(points-points[0])*.015
                    print('QIN_UV',self.name,int(bad.sum()),flush=True)
            a[:,1]=1.-a[:,1]
            layer.data.foreach_set('uv',a.ravel())
        data.uv_layers.active_index=0
        data.update()
        obj=bpy.data.objects.new(self.name,data)
        bpy.context.collection.objects.link(obj)
        print('QIN_MODEL',self.name,len(data.vertices),sum(len(p)-2 for p in self.fs),self.slots,flush=True)
        return obj
def exchange(obj,name=None,loc=(0,0,0),tags=None):
    name=name or obj.name
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
        apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
        mesh_smooth_type='FACE',use_tspace=False,use_mesh_modifiers=True,bake_anim=False,
        colors_type='SRGB',prioritize_active_color=True,path_mode='STRIP')
    obj.location=unreal(loc)
    record=dict(name=name,location=loc,slots=[s.name for s in obj.material_slots],tags=tags or [],
          verts=len(obj.data.vertices),triangles=sum(len(p.vertices)-2 for p in obj.data.polygons))
    (out/(name+'.json')).write_text(json.dumps(record,indent=2),encoding='utf8')
    return obj
def save(name):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(blend/(name+'.blend')))
