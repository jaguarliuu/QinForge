"""Read-only UE level, material binding and provenance checks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from common import *
from levels import *
prepare([])
scene=[];unbound=[];materials=set();paths=[]
for a in actors.get_all_level_actors():
    label=a.get_actor_label()
    if not label.startswith("TS | "):continue
    info=dict(name=label,kind=a.get_class().get_name(),tags=[str(t)for t in a.tags],position=list(a.get_actor_location().to_tuple()))
    if isinstance(a,u.StaticMeshActor):
        c=a.static_mesh_component
        shape=c.static_mesh
        info['asset']=shape.get_path_name()
        info['mat']=[]
        for i in range(c.get_num_materials()):
            mat=c.get_material(i)
            if not mat or mat.get_name().startswith('WorldGrid'):unbound.append([label,i])
            else:materials.add(mat.get_path_name())
            info['mat'].append(mat.get_name() if mat else 'None')
    scene.append(info)
    print('QIN_ACTOR',label)
for a in els.list_assets(base,recursive=True,include_folder=False):
    paths.append(a)
for asset in ['SM_Vanguard','SM_Bearer']:
    ref=base+'/Geometry/'+asset
    if els.does_asset_exist(ref):
        print('QIN_REF',ref,[str(p)for p in els.find_package_referencers_for_asset(ref,True)])
for mat in materials:
    m=els.load_asset(mat)
    if isinstance(m,u.Material)and m.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE:
        if edit.get_num_material_expressions(m)<2:print('QIN_MATERIAL_EMPTY',mat)
info=dict(scene=sorted(scene,key=lambda o:o['name']),unbound=unbound,materials=sorted(materials),assets=sorted(paths))
(result/'level.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
print('QIN_LEVEL',len(scene),len(materials),len(paths),unbound)
assert not unbound
