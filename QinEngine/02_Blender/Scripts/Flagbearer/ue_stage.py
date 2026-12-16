import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
assert root.name=='QinEngine'
base='/Game/Qin/CH_SOL_001'
el=u.EditorAssetLibrary
lev=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
V=u.Vector;Rot=u.Rotator
def prop(o,**kwargs):
    for k,v in kwargs.items():o.set_editor_property(k,v)
    return o
def aim(p,t):return u.MathLibrary.find_look_at_rotation(V(*p),V(*t))
map_path='/Game/Qin/Review/L_Signalman'
if el.does_asset_exist(map_path):
    if not lev.load_level(map_path):
        assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Signalman'
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith('QIN | '):actors.destroy_actor(a)
else:assert lev.new_level(map_path)
def spawn(cls,name,pos,rot=Rot()):
    actor=actors.spawn_actor_from_class(cls,V(*pos),rot)
    assert actor
    actor.set_actor_label('QIN | '+name)
    return actor
mesh=el.load_asset(base+'/SK_SOL_001')
seq=el.load_asset(base+'/AN_SOL_001_Signals')
assert seq.get_skeleton()==mesh.skeleton
assert all(x.material_interface for x in mesh.materials)
man=spawn(u.SkeletalMeshActor,'CH_SOL_001',(0,0,0))
c=man.skeletal_mesh_component
c.set_skeletal_mesh_asset(mesh)
c.override_animation_data(seq,True,True,0.0,1.)
c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
c.set_update_animation_in_editor(True)
print('QIN_CHARACTER', c.get_animation_mode(), c.get_editor_property('animation_data'))
cove='/Game/Qin/Review/SM_Review_Cove'
if not el.does_asset_exist(cove):
    t=u.AssetImportTask();t.filename=str(root/'03_Exports'/'CH_SOL_001'/'Studio'/'SM_Review_Cove.fbx')
    t.destination_path='/Game/Qin/Review';t.destination_name='SM_Review_Cove';t.automated=True;t.save=True
    t.factory=u.FbxFactory()
    p=u.FbxImportUI();p.automated_import_should_detect_type=False;p.import_as_skeletal=False;p.import_mesh=True
    p.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;p.original_import_type=u.FBXImportType.FBXIT_STATIC_MESH
    p.import_animations=False;p.import_materials=False;p.import_textures=False
    prop(p.static_mesh_import_data,convert_scene_unit=True,convert_scene=True,auto_generate_collision=False,
         generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS)
    t.options=p;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    print('QIN_SCREEN',t.imported_object_paths)
a=spawn(u.StaticMeshActor,'Seamless sweep',(0,0,.045))
comp=a.static_mesh_component
shape=el.load_asset(cove)
assert shape
print('QIN_SET',shape.get_bounds())
comp.set_static_mesh(shape)
comp.set_material(0,el.load_asset(base+'/Materials/M_Screen_Wall'))
def soft(name,p,t,watts,w,h,kelvin):
    a=spawn(u.RectLight,name,p,aim(p,t))
    l=a.get_component_by_class(u.RectLightComponent)
    l.set_mobility(u.ComponentMobility.MOVABLE)
    l.set_intensity_units(u.LightUnits.LUMENS)
    l.set_intensity(watts);l.set_attenuation_radius(940)
    l.set_source_width(w);l.set_source_height(h)
    prop(l,use_temperature=True,temperature=kelvin)
soft('Key',(-190,231,278),(0,0,128),5900,178,210,4950)
soft('Fill',(162,201,161),(0,0,128),2480,180,186,7250)
soft('Rim',(104,-165,219),(0,0,145),6000,82,163,4200)
soft('Sweep',(-120,-125,242),(0,-295,128),2320,196,195,5900)
pos=(86,654,150);target=(5,43,128)
cam=spawn(u.CameraActor,'Review camera',pos,aim(pos,target))
prop(cam,tags=[u.Name('QinReviewCamera')])
prop(cam,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
camera=cam.camera_component
prop(camera,field_of_view=48.,constrain_aspect_ratio=False)
pp=camera.get_editor_property('post_process_settings')
for k,value in [('auto_exposure_min_brightness',6.1),('auto_exposure_max_brightness',6.1),('auto_exposure_bias',0.),('motion_blur_amount',.08),('vignette_intensity',.28),('bloom_intensity',.12)]:
    pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,value)
prop(camera,post_process_settings=pp)
start=spawn(u.PlayerStart,'Player Start',(0,820,110),Rot(0,0,-90))
# Viewport supplied by the level camera in Play.
assert lev.save_current_level()
print('QIN_SAVED',map_path, [a.get_actor_label() for a in actors.get_all_level_actors()])
