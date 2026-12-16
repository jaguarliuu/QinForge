import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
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
for nm,col in [('Floor',(.136,.113,.09)),('Wall',(.09,.079,.067))]:
    m=mat('M_Screen_'+nm)
    a=ml.create_material_expression(m,u.MaterialExpressionConstant3Vector,-380,0)
    setp(a,constant=u.LinearColor(*col,1));ml.connect_material_property(a,'',u.MaterialProperty.MP_BASE_COLOR)
    d=ml.create_material_expression(m,u.MaterialExpressionConstant,-320,200)
    setp(d,r=.89);ml.connect_material_property(d,'',u.MaterialProperty.MP_ROUGHNESS)
    ml.recompile_material(m);el.save_loaded_asset(m,False)
