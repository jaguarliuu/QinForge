"""Bake five actual poses of CH_SOL_001 into a single instanced mesh.
Extra UV pairs hold cm deltas and midpoints for a two-arm, two-flag lift.
No pose polling, cloth simulation or ticking Actor per rank is needed at runtime."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
import bmesh,numpy as np
source=Path(__file__).resolve().parents[3]/'QinEngine'/'03_Exports'/'CH_SOL_001'/'CH_SOL_001_Game.blend'
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
s.frame_set(1)
m=bpy.data.objects['SK_SOL_001']
rig=m.parent
armature=m.modifiers[0]
group={g.index:g.name for g in m.vertex_groups}
# The array has its own narrower banners and grip-to-finial distance.
remove={v.index for v in m.data.vertices if any(group[g.group].startswith(('fly_','flag_'))and g.weight>.25 for g in v.groups)}
bm=bmesh.new();bm.from_mesh(m.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[j]for j in remove],context='VERTS')
bm.to_mesh(m.data);bm.free()
def reduce(ob,ratio,keep):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    dec=ob.modifiers.new('Foreground cluster','DECIMATE')
    dec.ratio=ratio
    dec.use_collapse_triangulate=True
    bpy.ops.object.modifier_move_up(modifier=dec.name)
    bpy.ops.object.modifier_apply(modifier=dec.name)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.material_index!=keep],context='FACES')
    loose=[v for v in bm.verts if not v.link_faces]
    if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.to_mesh(ob.data);bm.free()
    print('QIN_DECIMATE',keep,len(ob.data.polygons))
skin=m.copy();skin.data=m.data.copy()
bpy.context.collection.objects.link(skin)
reduce(skin,1.,0)
reduce(m,.144,1)
skin.select_set(True)
bpy.ops.object.join()
group={g.index:g.name for g in m.vertex_groups}
me=m.data
faces=[tuple(p.vertices)for p in me.polygons]
slots=[p.material_index for p in me.polygons]
smooth=[p.material_index==0 or p.use_smooth for p in me.polygons]
uv0=[tuple(v.uv)for v in me.uv_layers.active.data]
channels=[]
for v in me.vertices:
    tokens={group[z.group]:z.weight for z in v.groups}
    def fraction(tags):
        return min(1.,sum(w for k,w in tokens.items()if k.startswith(tags)))
    head=fraction(('head','eye','lid','neck'))
    body=fraction(('chest','spine','upperarm','forearm','clavicle','pad','hand','finger'))
    channels.append((head,body))
N=len(me.vertices)
def actor(frame):
    s.frame_set(frame)
    bpy.context.view_layer.update()
    ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert len(ev.data.vertices)==N
    xyz=[v.co.copy()for v in ev.data.vertices]
    for sign,k in [(1,'L'),(-1,'R')]:
        pose=0 if not ((frame in [56,74] and k=='L')or(frame in [117,132]and k=='R'))else (1 if frame in [56,117]else 2)
        axis=rig.pose.bones['flag_'+k]
        H=axis.head.copy()
        # The lower flag is kept edge on, tilting down along the row; no pole
        # floats away from its hand. The raised flag reaches 2.51 metres.
        direction=axis.tail-H
        if pose==0:direction=V((3.6*sign,-62.45,33.4))
        if pose==1:direction=V((-.96*sign,-20.1,77.9))
        if pose==2:direction*=.967
        u=direction.normalized()
        E=H+direction
        rear=H-13.8*u
        facing=V((1.,0,0))
        low=V((0,-u.z,u.y)).normalized()
        v=low if pose==0 else facing if pose==2 else (.64*facing+.68*low).normalized()
        v=(v-u*v.dot(u)).normalized()
        w=u.cross(v).normalized()
        def add(pt,typ,flap=0.):
            if frame==1:channels.append((typ,flap))
            xyz.append(pt)
            return len(xyz)-1
        def strip(a,b,y0,y1,wrap=True):
            if frame!=1:return
            end=len(a) if wrap else len(a)-1
            for j in range(end):
                l=(j+1)%len(a)
                faces.append((a[j],a[l],b[l],b[j]))
                uv0.extend(((j/end,y0),((j+1)/end,y0),((j+1)/end,y1),(j/end,y1)))
                slots.append(2);smooth.append(True)
        old=None
        for j,(t,r) in enumerate([(0.,.3),(.004,1.68),(.016,1.68),(.02,1.15),(.95,1.07),(.972,1.42),(.989,1.33),(1.,.14)]):
            a=rear.lerp(E,t)
            ring=[]
            for h in range(8):
                theta=tau*h/8.
                ring.append(add(a+r*(v*cos(theta)+w*sin(theta)),sign*2.,t))
            if old:strip(old,ring,t0,t)
            t0=t;old=ring
        last=None
        for j in range(9):
            row=[]
            c=j/8.
            for i in range(12):
                a=i/11.
                wide=(36.52 if not pose else 41.32)*a
                p=E-u*(5.12+37.91*c)+v*wide
                # A curved leading fold and a gently falling seam.
                p+=w*(1.67*sin(a*9.52+c*1.2)+1.01*cos(a*12.3-c))*a
                p+=V((0,0,-(1.38+4.4*float(pose==0))*a*a))
                row.append(add(p,sign*3.,a))
            if last:strip(last,row,1.-(j-1)/8,1.-c,False)
            last=row
    return np.asarray(xyz,dtype=np.float32)
rest,midL,flagL,midR,flagR=(actor(f)for f in (1,56,74,117,132))
basis=[flagL-rest,flagR-rest,midL-.5*(rest+flagL),midR-.5*(rest+flagR)]
# Unreal's imported axes are X, -Y, Z. Width/height and heading are per instance.
buf=np.concatenate([d*np.array([1,-1,1]) for d in basis],axis=1).astype('f')
assert len(faces)==len(slots) and len(channels)==len(rest)
bits=np.array(channels,dtype='f')
for label,a in zip(['rest','half L','black','half R','white'],[rest,midL,flagL,midR,flagR]):
    print('QIN_MOTION',label,len(a),np.round(a.min(axis=0),2),np.round(a.max(axis=0),2))
# Closest soldier in each laterally adjacent file. Report edge clearance at the grips.
for side in (-1,1):
    cloth=bits[:,0]==3*side
    p=rest[cloth]
    assert np.max(abs(p[:,0]))<40. and p[:,1].min()>-107.
    goal=(flagL if side==1 else flagR)[cloth]
    assert goal[:,2].max()>238. and p[:,2].max()<144.
data=bpy.data.meshes.new('SM_Bearer')
data.from_pydata(rest.tolist(),[],faces)
data.update()
for name in ['Flesh','Cuirass','Ensign']:data.materials.append(material(name))
data.polygons.foreach_set('use_smooth',smooth)
data.polygons.foreach_set('material_index',slots)
indexes=np.empty(len(data.loops),dtype=np.int32)
data.loops.foreach_get('vertex_index',indexes)
assert len(uv0)==len(indexes)
for i in range(8):
    layer=data.uv_layers.new(name=['Atlas','Signal','Black X Y','Black Z White X','White Y Z','Arc left X Y','Arc LZ RX','Arc RY RZ'][i])
    if i==0:field=np.array(uv0,dtype='f')
    else:
        field=(bits if i==1 else buf[:,2*i-4:2*i-2])[indexes].copy()
        field[:,1]=1.-field[:,1]
    layer.data.foreach_set('uv',field.ravel())
data.uv_layers.active_index=0
# Remove back-to-back slivers created by the reduction of hair cards.
print('QIN_CLEAN',data.validate(clean_customdata=False))
data.update()
positive=sum(v.normal.length<.01 for v in data.vertices)
print('QIN_ZERO_NORMALS',positive)
assert len(data.uv_layers)==8

obj=bpy.data.objects.new('SM_Bearer',data)
bpy.context.collection.objects.link(obj)
obj.matrix_world=Matrix.Identity(4)
for o in list(s.objects):
    if o!=obj:bpy.data.objects.remove(o,do_unlink=True)
exchange(obj)
save("Vanguard")

