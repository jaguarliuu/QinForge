import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *
lev=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
V=u.Vector
Rot=u.Rotator
map_path='/Game/Qin/Maps/L_Tianshu'
def aim(p,t):return u.MathLibrary.find_look_at_rotation(V(*p),V(*t))
def prepare(marks):
    if els.does_asset_exist(map_path):
        if not lev.load_level(map_path):
            assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Tianshu'
        for a in actors.get_all_level_actors():
            if any(a.get_actor_label().startswith('TS | '+key) for key in marks):actors.destroy_actor(a)
    else:assert lev.new_level(map_path)
def spawn(cls,name,pos,rot=Rot(),tag=None):
    a=actors.spawn_actor_from_class(cls,V(*pos),rot)
    assert a,name
    a.set_actor_label('TS | '+name)
    if tag:prop(a,tags=[u.Name(tag)])
    return a
def mesh(name,asset,pos=(0,0,0),scale=(1,1,1),rot=Rot(),mat=None,shadow=True,tag=None):
    a=spawn(u.StaticMeshActor,name,pos,rot,tag)
    c=a.static_mesh_component
    c.set_static_mesh(load(asset))
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    c.set_cast_shadow(shadow)
    if mat:c.set_material(0,load('Shading/M_'+mat))
    a.set_actor_scale3d(V(*scale))
    return a
def light():
    a=spawn(u.DirectionalLight,"LOOK / Sun",(0,0,13200),Rot(roll=0,pitch=-8,yaw=-155),'TSSun')
    c=a.get_component_by_class(u.DirectionalLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_intensity(28.)
    c.set_light_color(u.LinearColor(1,.722,.469,1),False)
    prop(c,light_source_angle=1.4,dynamic_shadow_distance_movable_light=50000.,dynamic_shadow_cascades=4,cascade_distribution_exponent=3.,cascade_transition_fraction=.22,volumetric_scattering_intensity=.54)
    c.set_enable_light_shaft_bloom(True)
    c.set_bloom_scale(.196)
    c.set_bloom_max_brightness(4.35)
    c.set_bloom_threshold(1.28)
    prop(c,contact_shadow_length=8.0,contact_shadow_length_in_ws=True)
    a=spawn(u.SkyLight,"LOOK / Firmament",(0,0,13100),tag='TSSkylight')
    c=a.get_component_by_class(u.SkyLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    prop(c,source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=load('Surface/T_Evening'),source_cubemap_angle=74.4,lower_hemisphere_is_black=True,lower_hemisphere_color=VColor(.25,.156,.10))
    c.set_intensity(2.4)
    a=spawn(u.ExponentialHeightFog,"LOOK / Amber",(0,0,0),tag='TSHaze')
    c=a.get_component_by_class(u.ExponentialHeightFogComponent)
    prop(c,fog_density=.012,fog_height_falloff=.34,fog_inscattering_luminance=VColor(.66,.525,.43),start_distance=900.,fog_max_opacity=.96,directional_inscattering_exponent=24.,directional_inscattering_luminance=VColor(.025,.021,.018),directional_inscattering_start_distance=1800.,enable_volumetric_fog=False)
    for j,(p,target,w,bright) in enumerate([((-1710,-95,430),(-1120,0,135),720,710),((-12940,-360,11140),(-12860,-100,10910),300,175),((-495,-681,572),(435,-926,117),1893,2140)]):
        key=spawn(u.RectLight,"LOOK / Bounce "+str(j),p,aim(p,target))
        box=key.get_component_by_class(u.RectLightComponent)
        box.set_mobility(u.ComponentMobility.MOVABLE)
        box.set_intensity_units(u.LightUnits.LUMENS)
        box.set_intensity(bright)
        box.set_attenuation_radius(1250 if j<2 else 2150)
        if j==2:box.set_cast_shadows(False)
        box.set_source_width(w)
        box.set_source_height(w*.63)
        prop(box,use_temperature=True,temperature=6300)
def VColor(r,g,b):return u.LinearColor(r,g,b,1.)
def baselevel():
    sphere='/Engine/BasicShapes/Sphere'
    plane='/Engine/BasicShapes/Plane'
    mesh("LAND / Horizon",sphere,(290000.,0.,0.),(180000.,180000.,180000.),mat='Heaven',shadow=False,tag='TSDome')
    mesh("LAND / Plain",plane,(300000.,0.,-11000.),(48000.,48000.,1.),mat='Plain',shadow=False)
    for n,x,y,w,h in [('Apron',-420,0,840,7200),('Far',6350,0,700,7200),('West',3000,-3300,6000,600),('East',3000,3300,6000,600)]:
        mesh("LAND / "+n,plane,(x*100.,y*100.,-.05),(w,h,1.),mat='Plain',shadow=False)
    mesh("LAND / Army 60 x 50",plane,(300000.,0.,0.),(6000.,6000.,1.),mat='Legions',shadow=False,tag='TSField')
    cam=spawn(u.CameraActor,"CONTROL / Monarch",(-13284.,14.,10948.),Rot(roll=0,pitch=-10,yaw=0),tag='TSStandby')
    camera=cam.camera_component
    prop(camera,field_of_view=64.,constrain_aspect_ratio=False)
    pp=camera.get_editor_property('post_process_settings')
    for k,value in [('auto_exposure_min_brightness',2.),('auto_exposure_max_brightness',2.),('auto_exposure_bias',0.),('motion_blur_amount',0.),('vignette_intensity',.34),('bloom_intensity',.22)]:
        pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,value)
    prop(camera,post_process_settings=pp)
    spawn(u.PlayerStart,"CONTROL / Apex",(-13280.,100.,10990.))
def block():
    for i,(x,y,z)in enumerate([(232,300,37),(188,253,31),(142,206,28),(88,158,12)]):
        mesh("BOX / Stage "+str(i),'/Engine/BasicShapes/Cube',(-15200.,0.,(sum([37,31,28,12][:i])+z*.5)*100.),(x,y,z),mat='Plain')
    mesh("BOX / Figure",'/Engine/BasicShapes/Cylinder',(-10865.,-100.,10890.),(.55,.74,1.8),mat='Plain')
def finish():
    assert lev.save_current_level()
    print("QIN_SAVED",map_path,len(actors.get_all_level_actors()))
if __name__=='__main__':
    jobs=os.environ.get('QIN_LEVELS','LOOK,LAND,CONTROL,BOX').split(',')
    prepare(jobs)
    if 'LOOK' in jobs:light()
    if 'LAND' in jobs:baselevel()
    if 'BOX' in jobs:block()
    finish()
