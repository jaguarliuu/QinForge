import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

def cast(name):
    src=exchange/(name+'.fbx')
    p=prop(u.FbxImportUI(),automated_import_should_detect_type=False,import_as_skeletal=False,import_mesh=True,
        mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,original_import_type=u.FBXImportType.FBXIT_STATIC_MESH,
        import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,override_full_name=True)
    prop(p.static_mesh_import_data,convert_scene_unit=True,convert_scene=True,auto_generate_collision=False,combine_meshes=True,
         vertex_color_import_option=u.VertexColorImportOption.REPLACE,generate_lightmap_u_vs=False,build_nanite=False,
         normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    model=task(src,'Geometry',name,u.FbxFactory(),p)
    assert isinstance(model,u.StaticMesh),model
    meta=json.loads((exchange/(name+'.json')).read_text(encoding='utf8'))
    for k,n in enumerate([t.material_slot_name for t in model.get_editor_property("static_materials")]):
        key=str(n)
        if key not in meta['slots']:key=meta['slots'][k]
        path=base+'/Shading/M_'+key
        if key in ('M_SOL_Face','M_SOL_Kit'):path=base+'/CH_SOL_001/Materials/'+key
        if els.does_asset_exist(path):model.set_material(k,load(path))
        else: print('QIN_UNBOUND',name,k,n,key)
    if name in ['SM_File','SM_Company','SM_Guard','SM_Distant']:
        prop(model,positive_bounds_extension=u.Vector(50,20,25),negative_bounds_extension=u.Vector(20,25,0))
    save(model)
    print('QIN_MESH',model.get_name(),model.get_bounds(),[t.material_slot_name for t in model.get_editor_property("static_materials")])
    return model
if __name__=='__main__':
    for stem in os.environ.get('QIN_IMPORT','SM_Guard,SM_Company,SM_File,SM_Distant').split(','):cast(stem)
