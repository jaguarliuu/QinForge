"""Import only into the dedicated signalman package. Rebuild from the sibling QinEngine FBX assets."""
import unreal as u
from pathlib import Path
import os
work_measure=Path(os.environ.get('QIN_BULK','D:/QinForge'))/'Work/Measurements'
work_measure.mkdir(exist_ok=True,parents=True)
import json
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent/'QinEngine'
base='/Game/Qin/CH_SOL_001'
source=root/'03_Exports'/'CH_SOL_001'
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
reg=u.AssetRegistryHelpers.get_asset_registry()
reg.search_all_assets(True)
assert root.name=='QinEngine' and (source/'SK_SOL_001.fbx').is_file()
def setp(o,**props):
    for k,v in props.items():o.set_editor_property(k,v)
    return o
def run(path,dest,opts=None):
    task=setp(u.AssetImportTask(),filename=str(path),destination_path=dest,automated=True,save=True,replace_existing=bool(opts))
    if opts:
        setp(task,factory=u.FbxFactory(),options=opts)
    tools.import_asset_tasks([task])
    print('QIN_TASK',path.name,task.get_editor_property('imported_object_paths'))
    return task.get_objects()
if not lib.does_asset_exist(base+'/AN_SOL_001_Signals'):
    p=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_as_skeletal=True,import_mesh=True,
           mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,original_import_type=u.FBXImportType.FBXIT_SKELETAL_MESH,
           import_animations=True,import_materials=False,import_textures=False,create_physics_asset=False,
           override_full_name=True,override_animation_name='AN_SOL_001_Signals')
    setp(p.skeletal_mesh_import_data,convert_scene=True,convert_scene_unit=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS)
    setp(p.anim_sequence_import_data,convert_scene=True,convert_scene_unit=True)
    result=run(source/'SK_SOL_001.fbx',base,p)
for path in sorted((source/'Textures').glob('T_SOL_*.png')):
    tp=base+'/Textures/'+path.stem
    if not lib.does_asset_exist(tp):run(path,base+'/Textures')
    tex=lib.load_asset(tp)
    if 'ORM' in path.name:setp(tex,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
    elif 'Normal' in path.name:setp(tex,srgb=False,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,flip_green_channel=True)
    else:setp(tex,srgb=True,compression_settings=u.TextureCompressionSettings.TC_DEFAULT)
    lib.save_loaded_asset(tex,False)
for ad in reg.get_assets_by_path(base,recursive=False):
    obj=ad.get_asset()
    print('QIN_SAVING',obj.get_path_name(),lib.save_loaded_asset(obj,False))
    if isinstance(obj,u.SkeletalMesh):
        print('QIN_BOUNDS',obj.get_bounds(),[str(m.material_slot_name) for m in obj.materials])
    if isinstance(obj,u.AnimSequence):
        print('QIN_ANIMATION',obj.get_name(),obj.get_play_length(),u.AnimationLibrary.get_num_frames(obj))

import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent/'QinEngine'
assert root.name=='QinEngine'
base='/Game/Qin/CH_SOL_001'
el=u.EditorAssetLibrary
tool=u.AssetToolsHelpers.get_asset_tools()
ml=u.MaterialEditingLibrary
def setp(o,**props):
    for k,v in props.items():o.set_editor_property(k,v)
    return o
def mat(n):
    path=base+'/Materials'
    exists=el.does_asset_exist(path+'/'+n)
    m=el.load_asset(path+'/'+n) if exists else tool.create_asset(n,path,u.Material,u.MaterialFactoryNew())
    if exists:ml.delete_all_material_expressions(m)
    return m
def link_material(m,key):
    setp(m,two_sided=key=='Kit')
    if hasattr(ml,'set_base_material_usage'):ml.set_base_material_usage(m,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    else:ml.set_material_usage(m,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    def sample(k,y,st):
        tex=el.load_asset(base+'/Textures/T_SOL_'+key+'_'+k)
        return setp(ml.create_material_expression(m,u.MaterialExpressionTextureSample,-570,y),texture=tex,sampler_type=st)
    st=u.MaterialSamplerType;mp=u.MaterialProperty
    al=sample('BaseColor',-310,st.SAMPLERTYPE_COLOR)
    nor=sample('Normal',300,st.SAMPLERTYPE_NORMAL)
    masks=sample('ORM',0,st.SAMPLERTYPE_MASKS)
    for n,p,q in [(al,'RGB',mp.MP_BASE_COLOR),(nor,'RGB',mp.MP_NORMAL),(masks,'R',mp.MP_AMBIENT_OCCLUSION),(masks,'G',mp.MP_ROUGHNESS),(masks,'B',mp.MP_METALLIC)]:
        assert ml.connect_material_property(n,p,q),(n,p,q)
    ml.recompile_material(m);el.save_loaded_asset(m,False)
    print('QIN_MAT',m.get_name(),ml.get_num_material_expressions(m))
mesh=el.load_asset(base+'/SK_SOL_001')
slots=list(mesh.materials)
for i,key in enumerate(['Face','Kit']):
    m=mat('M_SOL_'+key);link_material(m,key)
    assert str(slots[i].material_slot_name)==m.get_name()
    setp(slots[i],material_interface=m)
setp(mesh,materials=slots,positive_bounds_extension=u.Vector(12,50,86),negative_bounds_extension=u.Vector(25,15,3))
el.save_loaded_asset(mesh,False)
print('QIN_READY',mesh.get_bounds())

import unreal as u, json
from pathlib import Path
parent=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent/'QinEngine'
src=parent/'03_Exports'/'CH_SOL_001'/'SK_SOL_001.fbx'
base='/Game/Qin/CH_SOL_001'
e=u.EditorAssetLibrary
assert src.exists() and parent.name=='QinEngine'
mesh=e.load_asset(base+'/SK_SOL_001')
print('QIN_SKEL',mesh.skeleton)
if not e.does_asset_exist(base+'/AN_SOL_001_Signals'):
    task=u.AssetImportTask();task.filename=str(src);task.destination_path=base
    task.destination_name='AN_SOL_001_Signals';task.automated=True;task.save=True
    task.factory=u.FbxFactory()
    p=u.FbxImportUI();p.automated_import_should_detect_type=False;p.import_as_skeletal=True;p.import_mesh=False
    p.mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION;p.original_import_type=u.FBXImportType.FBXIT_ANIMATION
    p.skeleton=mesh.skeleton;p.import_animations=True;p.override_full_name=True;p.override_animation_name='AN_SOL_001_Signals'
    p.import_materials=False;p.import_textures=False
    p.anim_sequence_import_data.convert_scene_unit=True;p.anim_sequence_import_data.convert_scene=True
    task.options=p
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    print('QIN_RESULT',task.imported_object_paths)
    for x in task.get_objects():e.save_loaded_asset(x,False)
seq=e.load_asset(base+'/AN_SOL_001_Signals')
assert seq.get_skeleton()==mesh.skeleton
ss=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
bones=ss.list_bones(mesh)
print('QIN_STATS',len(bones),bones[0],seq.get_play_length())
data={}
for f in [1,73,136,190,240]:
    pose=seq.get_anim_pose_at_time((f-1)/30,u.AnimPoseEvaluationOptions())
    data[str(f)]={}
    for key in ['head','foot_L','hand_L','flag_L','fly_L_1_01','fly_R_1_01','fly_L_1_07','fly_R_1_07']:
        b=u.AnimPoseExtensions.get_bone_pose(pose,key,u.AnimPoseSpaces.WORLD)
        p=b.translation
        data[str(f)][key]=[round(n,2) for n in (p.x,p.y,p.z)]
    print('QIN_POSE',f,data[str(f)]['fly_L_1_01'],data[str(f)]['fly_R_1_01'])
(work_measure/'ue_bones.json').write_text(json.dumps(data,indent=2))

"""Create a reusable UE5.9 one-dimensional blend space with synchronized motion samples."""
import unreal as u, json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent/'QinEngine'
src=root/'03_Exports'/'CH_SOL_001'/'Commands'
base='/Game/Qin/CH_SOL_001'
path=base+'/Commands'
el=u.EditorAssetLibrary;at=u.AssetToolsHelpers.get_asset_tools()
mesh=el.load_asset(base+'/SK_SOL_001')
assert root.name=='QinEngine' and mesh
def sequence(name):
    if not el.does_asset_exist(path+'/'+name):
        t=u.AssetImportTask();t.filename=str(src/(name+'.fbx'));t.destination_path=path
        t.destination_name=name;t.automated=True;t.save=True
        t.factory=u.FbxFactory()
        p=u.FbxImportUI();p.automated_import_should_detect_type=False;p.import_as_skeletal=True;p.import_mesh=False
        p.mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION;p.original_import_type=u.FBXImportType.FBXIT_ANIMATION
        p.skeleton=mesh.skeleton;p.import_animations=True;p.override_full_name=True;p.override_animation_name=name
        p.import_materials=False;p.import_textures=False
        p.anim_sequence_import_data.convert_scene_unit=True;p.anim_sequence_import_data.convert_scene=True
        t.options=p
        at.import_asset_tasks([t])
        print('QIN_IMPORT',t.imported_object_paths)
        for asset in t.get_objects():el.save_loaded_asset(asset,False)
    clip=el.load_asset(path+'/'+name)
    assert clip.get_skeleton()==mesh.skeleton and abs(clip.get_play_length()-4)<.0001
    return clip
data=json.loads((src/'samples.json').read_text())
seq=[(sample,sequence(sample['name'])) for sample in data['clips']]
name='BS_SOL_001_Commands'
if el.does_asset_exist(base+'/'+name):
    bs=el.load_asset(base+'/'+name)
    bs.get_controller().clear_samples(False)
else:
    factory=u.BlendSpaceFactory1D()
    factory.set_editor_property('target_skeleton',mesh.skeleton)
    factory.set_editor_property('preview_skeletal_mesh',mesh)
    bs=at.create_asset(name,base,u.BlendSpace1D,factory)
ctl=bs.get_controller()
par=u.BlendParameter()
for k,v in dict(display_name='Signal (Black -1  /  Wait 0  /  Ivory +1)',min=-1.,max=1.,grid_num=8,snap_to_grid=True).items():par.set_editor_property(k,v)
print('QIN_AXIS',ctl.set_axis_parameter(0,par,False))
samples=[]
for i,(ref,clip) in enumerate(seq):
    axis=ref['axis']
    idx=ctl.add_animation_sample(clip,u.Vector(axis,0,0),False)
    assert idx==i,(idx,i)
    gaps=[]
    for frame,z in zip(data['frames'],ref['upper_corner_z_cm']):
        pose=clip.get_anim_pose_at_time((frame-1)/30,u.AnimPoseEvaluationOptions())
        pos=[u.AnimPoseExtensions.get_bone_pose(pose,'fly_'+s+'_1_01',u.AnimPoseSpaces.WORLD).translation.z for s in ('L','R')]
        gaps.extend(abs(a-b) for a,b in zip(pos,z))
    samples.append(dict(name=clip.get_name(),axis=axis,duration=clip.get_play_length(),max_z_error_cm=round(max(gaps),5)))
    print('QIN_POSE',idx,axis,clip.get_name(),max(gaps))
    assert max(gaps)<.3
assert el.save_loaded_asset(bs,False)
for ref,clip in seq:
    weights=bs.get_sample_weights_at_position(u.Vector(ref['axis'],0,0))
    assert len(weights)>0
    print('QIN_WEIGHT',ref['axis'],str(weights)[:220])
(work_measure/'ue_commands.json').write_text(json.dumps(samples,indent=2))
print('QIN_BLEND',bs.get_name(),len(samples))
