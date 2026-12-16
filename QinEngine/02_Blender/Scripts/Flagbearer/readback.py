"""Open serialized master, runtime .blend and GLB, compare animated anchors in physical units."""
from pathlib import Path
import json,bpy,numpy as np
root=Path(__file__).resolve().parents[3]
folder=root/'03_Exports'/'CH_SOL_001';doc=root/'00_Documentation'/'CH_SOL_001'
bpy.ops.wm.open_mainfile(filepath=str(root/'02_Blender'/'Characters'/'CH_SOL_001'/'CH_SOL_001.blend'))
frames=(1,73,136,190,240)
anchors=['head','foot_L','foot_R','hand_L','hand_R','flag_L','flag_R','fly_L_1_01','fly_R_1_01','fly_L_1_07','fly_R_1_07']
def sample(rootframe=1):
    s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE')
    scale=s.unit_settings.scale_length*100
    assert len(r.data.bones)==60
    print('ARM',r.name,r.animation_data.action.name,r.animation_data.action.frame_range[:],s.render.fps,scale)
    def anchor(n):
        return np.array((r.matrix_world@r.pose.bones[n].head)[:])*scale
    result={}
    for f in frames:
        s.frame_set(f+rootframe-1)
        result[f]={n:anchor(n) for n in anchors}
    print('f73 left',result[73]['fly_L_1_01'],'f136 right',result[136]['fly_R_1_01'])
    return result
ref=sample()
def deviation(other,flip=False):
    errors=[float(np.linalg.norm(ref[int(f)][name]-np.array(v)*([1,-1,1] if flip else [1,1,1]))) for f,frame in other.items() for name,v in frame.items()]
    return round(max(errors),6)
result={'frames':frames,'bones':anchors,'master_action_count':len(bpy.data.actions)}
result['ue_max_error_cm']=deviation(json.loads((doc/'ue_bones.json').read_text()),True)
bpy.ops.wm.open_mainfile(filepath=str(folder/'CH_SOL_001_Game.blend'))
obj=bpy.data.objects['SK_SOL_001'];me=obj.data
me.calc_tangents()
result['runtime_mesh']=dict(vertices=len(me.vertices),triangles=len(me.polygons),max_weights=max(len(v.groups) for v in me.vertices),max_weight_error=max(abs(sum(g.weight for g in v.groups)-1) for v in me.vertices),missing_tangents=sum(1 for v in me.loops if v.tangent.length<.999),packed_in_blend=[i.name for i in bpy.data.images if i.source=='FILE' and i.packed_file])
assert not result['runtime_mesh']['missing_tangents']
assert result['runtime_mesh']['max_weight_error']<1.e-5
result['runtime_blend_max_error_cm']=deviation(sample())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(folder/'CH_SOL_001.glb'),bone_heuristic='BLENDER')
a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
offset=int(round(a.animation_data.action.frame_range[0]))
result['glb_frame_start']=offset
result['glb_max_error_cm']=deviation(sample(offset))
s=bpy.context.scene
extents=[]
for f in frames:
    s.frame_set(f+offset-1)
    dg=bpy.context.evaluated_depsgraph_get()
    allpts=[]
    for obj in s.objects:
        if obj.type!='MESH' or obj.find_armature()!=a:continue
        ev=obj.evaluated_get(dg)
        coords=np.array([v.co[:] for v in ev.data.vertices])
        mat=np.array(ev.matrix_world)
        coords=coords@mat[:3,:3].T+mat[:3,3]
        allpts.append(coords)
    xyz=np.concatenate(allpts,axis=0)
    extents.append([f,xyz.min(0).round(5).tolist(),xyz.max(0).round(5).tolist()])
result['glb_bounds_m']=extents
print('READBACK',json.dumps(result))
assert 1.82<extents[0][2][2]<1.85
assert all(-.002<p[1][2]<.002 for p in extents)
assert 2.49<extents[1][2][2]<2.62 and 2.49<extents[2][2][2]<2.62
assert max(result[k] for k in ['glb_max_error_cm','runtime_blend_max_error_cm','ue_max_error_cm'])<.1
(doc/'roundtrip.json').write_text(json.dumps(result,indent=2))
