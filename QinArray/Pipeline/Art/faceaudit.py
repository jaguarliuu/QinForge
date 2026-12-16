"""Inspect connected components in the reduced crowd head in Blender centimetres."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
import numpy as np,bmesh
fresh()
bpy.ops.wm.open_mainfile(filepath=str(blend/'Vanguard.blend'))
o=bpy.data.objects["SM_Bearer"]
mesh=o.data
b=bmesh.new();b.from_mesh(mesh);b.verts.ensure_lookup_table()
used=set()
results=[]
for n,s in enumerate(b.verts):
    if n in used:continue
    Q=[s];piece=set()
    while Q:
        p=Q.pop()
        if p.index in used:continue
        used.add(p.index);piece.add(p.index)
        for e in p.link_edges:Q.append(e.other_vert(p))
    pts=np.array([v.co[:]for v in (b.verts[i]for i in piece)])
    if not s.link_faces or pts[:,2].max()<146. or pts[:,2].min()>157. or (pts[:,1].min()>-2.4 and pts[:,2].min()>151.):continue
    fs=[p for p in s.link_faces]
    results.append((len(piece),fs[0].material_index,n,pts.min(axis=0),pts.max(axis=0)))
for num,idx,n,mx,mn in sorted(results,reverse=True)[:35]:
    print(num,idx,n, np.round(mx,2), np.round(mn,2))
print('parts',len(results))

