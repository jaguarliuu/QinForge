import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *

source=Path(__file__).resolve().parents[3]/'QinEngine'/'03_Exports'/'CH_SOL_001'/'CH_SOL_001_Game.blend'
bpy.ops.wm.open_mainfile(filepath=str(source))
b=bpy.data.objects['Armature']
print('QIN_OBJ',[(o.name,o.type, len(o.data.vertices) if o.type=='MESH' else 0)for o in bpy.data.objects][:25])
print('QIN_ACTIONS',[(a.name,str(a.frame_range)) for a in bpy.data.actions][:17])
m=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
print('QIN_GROUPS',list(m.vertex_groups.keys()))
print('QIN_FRAME',m.name,m.matrix_world,list(m.data.uv_layers.keys()))
for f in (1,30,65,74,105,125,135,150,184,210,240):
    bpy.context.scene.frame_set(f)
    print('QIN_FLAG',f,[[round(q,1)for q in b.pose.bones[name].head]for name in ['fly_L_1_01','fly_R_1_01','hand_L','hand_R']])
