import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
fresh()
for f in sorted(blend.glob("*.blend")):
    with bpy.data.libraries.load(str(f)) as (src,dst):
        print("PART",f.name,",".join(src.objects),flush=True)
        if f.stem in ('Regent','Ranks','Assembly'):
            dst.objects=[k for k in src.objects if k.startswith('SM_')]
    for o in dst.objects:
        print("OBJECT",o.name,"UVs",list(o.data.uv_layers.keys()),"attrs",[(x.name,x.data_type)for x in o.data.color_attributes],o.location,"scale",o.scale)
g=bpy.data.node_groups.new("sample","GeometryNodeTree")
for key in ['GeometryNodeIndexSwitch','GeometryNodeCollectionInfo','GeometryNodeSwitch','GeometryNodeInputIsViewport','GeometryNodeInstanceOnPoints','FunctionNodeIntegerMath','GeometryNodeInputNamedAttribute','FunctionNodeBitMath']:
    try:
        n=g.nodes.new(key)
        print(key,list(n.inputs.keys()),list(n.outputs.keys()))
        if hasattr(n,'operation'):print([k.identifier for k in n.bl_rna.properties['operation'].enum_items])
    except RuntimeError:print('unsupported',key)
for im in bpy.data.images:print('IMG',im.name,im.size[:],bool(im.packed_file))
cy=bpy.context.preferences.addons["cycles"].preferences
cy.compute_device_type='OPTIX';cy.refresh_devices()
print([(a.type,a.name)for a in cy.devices])

