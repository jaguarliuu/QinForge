"""Create a reusable UE5.9 one-dimensional blend space with synchronized motion samples."""
import unreal as u, json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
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
(root/'00_Documentation'/'CH_SOL_001'/'ue_commands.json').write_text(json.dumps(samples,indent=2))
print('QIN_BLEND',bs.get_name(),len(samples))
