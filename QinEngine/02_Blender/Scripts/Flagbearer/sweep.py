"""Export only the studio's curved screen to the review level in centimetres."""
import bpy
from pathlib import Path
o=bpy.data.objects['Seamless sweep']
bpy.ops.object.select_all(action='DESELECT')
o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
out=Path(__file__).resolve().parents[3]/'03_Exports'/'CH_SOL_001'/'Studio'
out.mkdir(parents=True,exist_ok=True)
# Use normalized UVs and a smooth, single surface.
for x in o.data.uv_layers[0].data:
    x.uv.x/=35;x.uv.y/=15
o.name='SM_Review_Cove'
bpy.ops.export_scene.fbx(filepath=str(out/'SM_Review_Cove.fbx'),use_selection=True,object_types={'MESH'},
        apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
        mesh_smooth_type='FACE',use_tspace=True,bake_anim=False)
