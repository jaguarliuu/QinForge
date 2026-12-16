import unreal as u, json
from pathlib import Path
parent=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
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
(parent/'00_Documentation'/'CH_SOL_001'/'ue_bones.json').write_text(json.dumps(data,indent=2))
