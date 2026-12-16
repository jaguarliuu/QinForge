import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
import numpy as np
fresh()
source=Path(__file__).resolve().parents[3]/'QinEngine'/'03_Exports'/'CH_SOL_001'/'CH_SOL_001_Game.blend'
with bpy.data.libraries.load(str(source),link=False) as (src,dst):
    dst.objects=['SK_SOL_001']
o=dst.objects[0]
me=o.data
groups={g.index:g.name for g in o.vertex_groups}
for k,mat in enumerate(me.materials):
    ids={i for p in me.polygons if p.material_index==k for i in p.vertices}
    co=np.array([tuple(me.vertices[i].co)for i in ids])
    print('QIN_ASSET',mat.name,len(co),co.min(axis=0),co.max(axis=0),{groups[g.group]for i in ids for g in me.vertices[i].groups})
    for z in range(141,185,4):
        q=co[(co[:,2]>=z)&(co[:,2]<z+4)]
        if len(q):print(k,z,len(q),np.round(q.min(axis=0),1),np.round(q.max(axis=0),1))
