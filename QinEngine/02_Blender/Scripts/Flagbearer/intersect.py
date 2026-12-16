from mathutils.bvhtree import BVHTree
def bv(o,deps):
    e=o.evaluated_get(deps)
    return BVHTree.FromPolygons([v.co for v in e.data.vertices],[p.vertices[:] for p in e.data.polygons])
def audit():
    left=['Pauldron L | plates','Pauldron R | plates']
    others=['Sleeve | field L','Sleeve | shoulder gusset L','Cuirass Front | plates','Cuirass Back | plates','Yoke | L','Robe | chest','Head | sculpt']
    panel=bpy.data.objects[left[0]]
    for f in (1,48,50,52,54,56,59,61,64,70):
        s.frame_set(f);deps=bpy.context.evaluated_depsgraph_get()
        b=bv(panel,deps)
        crosses=[b.overlap(bv(bpy.data.objects[name],deps)) for name in others]
        print('Overlap',f,[len(x) for x in crosses])
    s.frame_set(1)
    if mode=='overlap':return
    for obj in list(CHAR.all_objects):
        if obj.type=='MESH' and ('Sleeve' in obj.name or 'Wrist' in obj.name):
            print(obj.name,len(obj.data.polygons),max([len(f.vertices) for f in obj.data.polygons]),[round(q,2) for q in obj.dimensions])
audit()
