"""Run with a reopened master .blend to check every sampled pose and all motion clips."""
if __name__=='__main__' and 'CHAR' not in globals():
    import bpy,json,numpy as np
    from pathlib import Path
    ROOT=Path(__file__).resolve().parents[3]
    s=bpy.context.scene
    CHAR=next(c for c in bpy.data.collections if c.name.startswith('01  |'))
    rig=bpy.data.objects['Armature'];armdata=rig.data;sides=[(1,'L'),(-1,'R')]
from mathutils.bvhtree import BVHTree
from collections import defaultdict
import csv
report=ROOT/'00_Documentation'/'CH_SOL_001'
by={o.name:o for o in CHAR.all_objects if o.type=='MESH'}
def audit_mesh():
    scan=defaultdict(int)
    for name,o in by.items():
        scan['meshes']+=1
        mesh=o.data
        mesh.calc_loop_triangles()
        scan['triangles_source']+=len(mesh.loop_triangles)
        scan['vertices_source']+=len(mesh.vertices)
        for v in mesh.vertices:
            w=[g.weight for g in v.groups if g.weight>1e-5]
            scan['weights_max']=max(scan['weights_max'],len(w))
            if abs(sum(w)-1)>.0005:scan['unnormalized']+=1
        if not len(mesh.uv_layers):scan['missing_uv']+=1
        for f in mesh.loop_triangles:
            if f.area<1e-8:scan['zero_area']+=1
        for m in o.modifiers:
            if m.type=='ARMATURE':assert m.object==rig
    return dict(scan)
def check(frames=240):
    stat=audit_mesh() if frames==240 else {}
    points=[]
    cloths=['Signal | Night L','Signal | Ivory R']
    rods=['Signal | shaft L','Signal | shaft R']
    targets=['Head | sculpt','Hair | swept crown','Robe | pleated hem','Robe | chest','Cuirass Front | plates','Sash | weft']+[f'Sleeve | field {side}' for d,side in sides]
    testpairs=[]
    for d,side in sides:
        for obj in ['Sleeve | field '+side,'Sleeve | shoulder gusset '+side,'Robe | chest','Cuirass Front | plates','Cuirass Back | plates','Head | sculpt']:
            testpairs.append(('Pauldron '+side+' | plates',obj))
    for n in cloths+rods:
        testpairs.extend((n,b) for b in targets)
    testpairs.extend([(cloths[0],cloths[1]),(cloths[0],rods[1]),(cloths[1],rods[0])])
    failed=defaultdict(list)
    sc=0
    for f in range(1,frames+1):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        vert={};bounds={};bv={}
        def coords(n):
            if n not in vert:
                obj=by[n].evaluated_get(dg)
                v=np.empty(len(obj.data.vertices)*3,np.float32);obj.data.vertices.foreach_get('co',v)
                vert[n]=v.reshape(-1,3)
                bounds[n]=(vert[n].min(0),vert[n].max(0))
            return vert[n]
        def tree(n):
            if n not in bv:
                obj=by[n].evaluated_get(dg)
                bv[n]=BVHTree.FromPolygons(coords(n),[p.vertices[:] for p in obj.data.polygons])
            return bv[n]
        def overlap(a,b):
            coords(a);coords(b);a1,a2=bounds[a];b1,b2=bounds[b]
            if np.any(a1>b2) or np.any(b1>a2):return False
            return bool(tree(a).overlap(tree(b)))
        for a,b in testpairs:
            if overlap(a,b):failed[a+' x '+b].append(f)
            sc+=1
        h=[]
        for n in cloths:
            v=coords(n)
            h.append(float(v[:,2].mean()))
        ve=np.concatenate([coords(n) for n in rods+cloths])
        points.append([f,*h,*map(float,ve.min(0)),*map(float,ve.max(0))])
        if f%30==0:print('Scan',f,flush=True)
    p=np.array(points)
    stat.update(frame_count=frames,fps=30,bones=len(armdata.bones),tested_pairs_per_frame=len(testpairs),samples=sc,intersections=failed,
                flag_aabb_cm=[p[:,3:6].min(0).round(3).tolist(),p[:,6:].max(0).round(3).tolist()],
                signal_centroid_heights_cm={int(f):p[f-1,1:3].round(2).tolist() for f in (1,73,136,190,240) if f<=frames})
    print('VALIDATION',rig.animation_data.action.name,json.dumps(stat)[:760],flush=True)
    if frames!=240:return stat
    with (report/'clearance.csv').open('w',newline='') as fp:
        wr=csv.writer(fp);wr.writerow(['frame','black_center_z_cm','white_center_z_cm','min_x','min_y','min_z','max_x','max_y','max_z']);wr.writerows(p.round(3))
    stat['action_count']=len(bpy.data.actions)
    stat['packed_images']=[i.name for i in bpy.data.images if i.source=='FILE' and i.packed_file]
    (report/'validation.json').write_text(json.dumps(stat,indent=2))
    return stat
original=rig.animation_data.action
master=check()
clips={}
for move in bpy.data.actions:
    if 'command_axis' in move:
        rig.animation_data.action=move
        clips[move.name]=check(121)
rig.animation_data.action=original
s.frame_set(136)
if clips:
    assert len(clips)==9
    (report/'commands_clearance.json').write_text(json.dumps(clips,indent=2))
print('TOTAL CHECKS',master['samples']+sum(c['samples'] for c in clips.values()),'hits',sum(len(c['intersections']) for c in [master,*clips.values()]))
assert not any(c['intersections'] for c in [master,*clips.values()])
