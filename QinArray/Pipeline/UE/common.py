import unreal as u
from pathlib import Path
import sys,json,os
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert project.name=='QinArray',project
work=Path(os.environ.get('QIN_BULK','D:/QinForge'))
library=work/'Art/Library'
exchange=work/'Art/Exchange'
result=work/'Work/Measurements'
base='/Game/Qin'
els=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
edit=u.MaterialEditingLibrary
reg=u.AssetRegistryHelpers.get_asset_registry()
reg.search_all_assets(True)
def prop(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
    return o
def load(name):
    obj=els.load_asset(name if name.startswith('/') else base+'/'+name)
    assert obj,name
    return obj
def task(path,dest,name=None,factory=None,options=None):
    op=prop(u.AssetImportTask(),filename=str(path),destination_path=base+'/'+dest,destination_name=name or path.stem,automated=True,save=True,replace_existing=True,replace_existing_settings=True)
    if factory:prop(op,factory=factory)
    if options:prop(op,options=options)
    tools.import_asset_tasks([op])
    files=op.get_objects()
    print('QIN_IMPORT',path.name,op.imported_object_paths)
    assert files,path
    return files[0]
def save(a):
    assert els.save_loaded_asset(a,False),a
    return a
