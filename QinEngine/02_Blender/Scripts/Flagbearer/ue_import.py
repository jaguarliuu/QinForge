"""Import only into the dedicated signalman package. Run once in QinEngine."""
import unreal as u
from pathlib import Path
import json
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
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
docs={}
for name in ['SkeletalMeshEditorSubsystem.list_bones','SkeletalMeshComponent.override_animation_data','AnimSequence.get_anim_pose_at_time','AnimPoseExtensions.get_bone_pose','LevelEditorSubsystem.new_level','MaterialEditingLibrary.set_material_usage','SkeletalMeshEditorSubsystem.get_lod_properties']:
    cl,fn=name.split('.');docs[name]=getattr(getattr(u,cl),fn).__doc__
(root/'_work'/'methods.json').write_text(json.dumps(docs,indent=2),encoding='utf8')
