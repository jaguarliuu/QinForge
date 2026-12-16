"""Prepare a skinned game mesh and PBR atlases from CH_SOL_001.blend in a background copy."""
import bpy,sys,json,math,bmesh,numpy as np
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
D=Path(__file__).resolve().parent
ROOT=D.parents[2];TMP=ROOT/'_work';EXP=ROOT/'03_Exports'/'CH_SOL_001'
sys.path.insert(0,str(TMP/'modules'))
import xatlas
tex=EXP/'Textures';tex.mkdir(exist_ok=True)
options=sys.argv[sys.argv.index('--')+1:]
scene=bpy.context.scene
rig=bpy.data.objects['Armature']
rig.data.pose_position='REST'
scene.frame_set(1)
scene.render.use_persistent_data=False
scene.cycles.samples=1
scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=False
cp=bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX';cp.refresh_devices()
for device in cp.devices:device.use=device.type=='OPTIX'
if any(d.use for d in cp.devices):scene.cycles.device='GPU'
bpy.context.preferences.filepaths.save_version=0
char=bpy.data.collections['01  |  CH_SOL_001   •   Qin signalman']
out={}
def activate(o):
    bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=o
def quality(name):
    for key,val in [('Head',.87),('Grip',.765),('Eyes',.72),('Hair | swept locks',.071),('Hair | swept crown',.64),('Hair | knotted',.225),
    ('eyelets',0),('plates',.49),('thong',.313),('linen bed',.23),('backing',.26),('quilt',.19),('webbing',.13),('Yoke',.315),
    ('Trousers',.283),('underwrap',.116),('spiral',.17),('Puttee',.21),('Shoe | piping',.128),('Shoe',.32),('Collar',.08),
    ('Robe | pleated',.122),('Robe | chest',.161),('Robe',.24),('Sash',.175),('Sleeve | field',.46),('Sleeve | binding',0),('Sleeve',.236),
    ('Wrist',.18),('Signal | shaft',.29),('Signal | bound',0),('Signal',.232)]:
        if key in name:return val
    return .33
def groom_ribbons(o):
    # Flatten selected three-dimensional fibres along the actual scalp or lip.
    # No camera-facing billboards. Shift the short roots into skin for a soft hairline.
    me=o.data; label=o.name
    xyz=np.empty(len(me.vertices)*3,dtype=np.float32)
    me.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
    coords=[];faces=[];mats=[];uvs=[]
    def strip(curve,rad,slot=0,scalp=False):
        n=len(curve);last=None
        for j,p in enumerate(curve):
            base=len(coords);t=j/(n-1)
            normal=Vector(p)-Vector((0,-2,164.1)) if scalp else Vector((p[0]*.085,-1,-.03))
            tangent=Vector(curve[min(n-1,j+1)])-Vector(curve[max(0,j-1)])
            w=tangent.cross(normal)
            if w.length<1e-5:w=normal.orthogonal()
            w.normalize()
            if last is not None and w.dot(last)<0:w.negate()
            last=w
            a=rad*(.75+.32*math.sin(math.pi*t))*(.14 if j==n-1 else 1)
            center=Vector(p)+normal.normalized()*(.012 if j else -.002)
            coords.extend((tuple(center-w*a),tuple(center+w*a)))
            if not j:continue
            faces.append((base-1,base+1,base,base-2));mats.append(slot)
            uvs.extend([(.005,(j-1)/n),(.005,j/n),(0,j/n),(0,(j-1)/n)])
    if label.endswith('stubble'):
        assert len(xyz)%12==0
        curves=xyz.reshape(-1,3,4,3).mean(2)
        for i,c in enumerate(curves):
            z=c[0,2]
            if z>160 and i%3:continue
            if z<154 and i%4:continue
            strip(c,.017 if 154<z<160 else (.011 if z>160 else .008),i%3)
    else:
        for start,count,seg,step,k in [(0,1170,18,9,3),(1170*18*3,480,10,3,2)]:
            for i in range(0,count,step):
                ring=start+i*seg*3
                curve=xyz[ring:ring+seg*3].reshape(seg,3,3).mean(1)
                ids=list(range(0,seg-1,k))+[seg-1]
                strip(curve[ids],.023+(i%5)*.002,i%3,True)
    o.vertex_groups.clear();me.clear_geometry()
    me.from_pydata(coords,[],faces);me.update()
    me.materials.clear()
    for id in ('Hair','Jet','Sable'):me.materials.append(bpy.data.materials['QIN • '+id])
    me.polygons.foreach_set('material_index',np.array(mats,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    if not me.uv_layers:me.uv_layers.new(name='UVMap')
    me.uv_layers[0].data.foreach_set('uv',np.array(uvs,dtype=np.float32).ravel())
    o.vertex_groups.new(name='head').add(list(range(len(coords))),1,'REPLACE')
def combed_cap(o):
    mat=o.data.materials[0].copy();o.data.materials[0]=mat
    nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    n=nt.nodes.new('ShaderNodeTexWave');n.wave_type='BANDS';n.bands_direction='X'
    n.inputs['Scale'].default_value=75;n.inputs['Distortion'].default_value=2.21;n.inputs['Detail Scale'].default_value=4
    uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='LocalUV';nt.links.new(uv.outputs[0],n.inputs[0])
    dye=nt.nodes.new('ShaderNodeMixRGB')
    dye.inputs[1].default_value=(.002,.0019,.00175,1);dye.inputs[2].default_value=(.029,.021,.017,1)
    nt.links.new(n.outputs[0],dye.inputs[0]);nt.links.new(dye.outputs[0],bs.inputs['Base Color'])
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.42;b.inputs['Distance'].default_value=.088
    nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=.64
def clear_props(o):
    for m in list(o.modifiers):o.modifiers.remove(m)
def clean_and_pack(o):
    me=o.data;nm=o.name
    activate(o)
    clear_props(o)
    # Retain the knot and a subset of longer strands in real time.
    if 'Hair | swept locks'==nm:
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index<200*17*5 and (v.index//85)%3!=0],context='VERTS')
        bm.to_mesh(me);bm.free()
    if nm=='Hair | swept crown':combed_cap(o)
    if nm.startswith('Groom'):groom_ribbons(o)
    elif nm.startswith('Head'):
        # Protect the eyelid margins, ears and lips from topology changes.
        pass
    else:
        m=o.modifiers.new('Distance','DECIMATE');m.ratio=quality(nm)
        if 'swept locks' in nm:m.ratio=.209
        m.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=m.name)
    me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    if 'plates' in nm:
        bm.normal_update()
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle(0.0)<.65
    tiny=[f for f in bm.faces if f.calc_area()<.00001]
    if tiny:bmesh.ops.delete(bm,geom=tiny,context='FACES')
    bm.to_mesh(me);bm.free()
    me.update()
    me.validate(clean_customdata=False)
    # collapse down to the four largest normalized influences.
    for v in me.vertices:
        w=sorted([(g.weight,g.group) for g in v.groups],reverse=True)
        for _,idx in w[4:]:o.vertex_groups[idx].remove([v.index])
        if w:
            total=sum(c for c,_ in w[:4])
            for val,idx in w[:4]:
                if val>0:o.vertex_groups[idx].add([v.index],val/total,'REPLACE')
    # Store fixed rest coordinates when aggregating different components.
    xyz=np.array([v.co[:] for v in me.vertices],np.float32)
    xyz=(xyz-xyz.min(0))/np.maximum(.001,np.ptp(xyz,axis=0))
    me.attributes.new('RestCoord','FLOAT_VECTOR','POINT').data.foreach_set('vector',xyz.ravel())
    if me.uv_layers:me.uv_layers[0].name='LocalUV'
    return o
def trim(nt,dark):
    def node(name):return nt.nodes.new('ShaderNode'+name)
    def setin(p,value):
        if type(value) in (int,float):p.default_value=value
        else:nt.links.new(value,p)
    def fn(op,a,b=0):
        t=node('Math');t.operation=op;setin(t.inputs[0],a);setin(t.inputs[1],b)
        return t.outputs[0]
    def dist(x):return fn('ABSOLUTE',x)
    uv=node('UVMap');uv.uv_map='LocalUV'
    sep=node('SeparateXYZ');setin(sep.inputs[0],uv.outputs[0])
    x=fn('MULTIPLY',sep.outputs[0],24);z=fn('MULTIPLY',sep.outputs[1],24)
    u=fn('MINIMUM',x,fn('SUBTRACT',65,x));v=fn('MINIMUM',z,fn('SUBTRACT',50,z))
    edge=fn('MINIMUM',u,v)
    a=fn('LESS_THAN',dist(fn('SUBTRACT',edge,1.55)),.15)
    b=fn('LESS_THAN',edge,.43)
    corner=fn('LESS_THAN',dist(fn('SUBTRACT',fn('MAXIMUM',u,v),4.68)),.15)
    corner=fn('MULTIPLY',corner,fn('GREATER_THAN',edge,1.49))
    pin=fn('LESS_THAN',fn('MAXIMUM',dist(fn('SUBTRACT',u,3.1)),dist(fn('SUBTRACT',v,3.1))),.43)
    hit=fn('MAXIMUM',fn('MAXIMUM',a,b),fn('MAXIMUM',corner,pin))
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
    t=node('MixRGB');setin(t.inputs[1],p.links[0].from_socket);setin(t.inputs[0],hit)
    t.inputs[2].default_value=(.225,.121,.047,1) if dark else (.29,.179,.089,1)
    nt.links.new(t.outputs[0],p)
def assemble():
    parts=defaultdict(list)
    for o in list(char.all_objects):
        if o.type!='MESH':continue
        if (o.get('cine_only') and not o.name.startswith('Groom')) or quality(o.name)==0:
            bpy.data.objects.remove(o,do_unlink=True);continue
        clean_and_pack(o)
        parts['Face' if o.name.startswith(('Head','Eyes','Grip')) else 'Kit'].append(o)
    for key,objects in parts.items():
        activate(objects[0])
        for o in objects:o.select_set(True)
        bpy.ops.object.join()
        o=objects[0];o.name='SOL_'+key;out[key]=o
        me=o.data
        print(key,len(me.vertices),len(me.polygons),'UVs',list(me.uv_layers.keys()),'attrs',me.attributes.keys(),flush=True)
        assert not me.validate(clean_customdata=False)
        for m in me.materials:
            nt=m.node_tree
            if m.name.endswith(('Night','Ivory')):trim(nt,m.name.endswith('Night'))
            for node in nt.nodes:
                if node.type=='BUMP' and m.name.endswith(('Ivory','Night','Charcoal','Flax','Leg ties','Ink hem','Bone linen')):
                    node.inputs['Strength'].default_value*=.43
                if node.type=='TEX_WAVE' and node.bands_direction in ('X','Y') and not m.name.startswith('QIN • Hair'):
                    node.inputs['Scale'].default_value*=.39
            for n in list(nt.nodes):
                if n.type=='TEX_COORD':
                    for socket in ['Generated','UV']:
                        if not n.outputs[socket].links:continue
                        alt=nt.nodes.new('ShaderNodeAttribute' if socket=='Generated' else 'ShaderNodeUVMap')
                        if socket=='Generated':
                            alt.attribute_name='RestCoord';source=alt.outputs['Vector']
                        else:
                            alt.uv_map='LocalUV';source=alt.outputs[0]
                        for link in list(n.outputs[socket].links):nt.links.new(source,link.to_socket)
        m=o.modifiers.new('Kinematics','ARMATURE');m.object=rig
def unwrap(o,size):
    me=o.data
    xyz=np.array([v.co[:] for v in me.vertices],np.float32)
    triangles=np.array([tuple(p.vertices) for p in me.polygons],np.uint32)
    atlas=xatlas.Atlas()
    atlas.add_mesh(xyz,triangles)
    co=xatlas.ChartOptions();co.max_iterations=1;co.fix_winding=False
    po=xatlas.PackOptions();po.resolution=size;po.padding=6;po.bilinear=True
    atlas.generate(chart_options=co,pack_options=po)
    idx,fc,uv=atlas[0]
    assert np.array_equal(idx[fc],triangles)
    print('atlas',o.name,atlas.chart_count,atlas.width,atlas.height,atlas.utilization,flush=True)
    final=me.uv_layers.new(name='Atlas')
    final.data.foreach_set('uv',np.asarray(uv[fc.ravel()],np.float32).ravel())
    me.uv_layers.active=final;final.active_render=True;me.update()
    # Rare sliver triangles with an averaged normal parallel to the UV tangent
    # have no valid MikkTSpace basis. Split just these normals before baking.
    for _ in range(4):
        me.calc_tangents(uvmap='Atlas')
        bad={v.index//3 for v in me.loops if v.tangent.length<.999}
        if not bad:break
        print('Tangent repair',o.name,len(bad))
        for i in bad:me.polygons[i].use_smooth=False
        me.update()
    assert not bad
    me.free_tangents()
def stage1():
    assemble()
    for key,o in out.items():unwrap(o,2048 if key=='Face' else 4096)
    bpy.ops.wm.save_as_mainfile(filepath=str(TMP/'Atlas.blend'))
if 'prep' in options:stage1()
def bake(key,o,dim,what):
    activate(o)
    me=o.data
    name='T_SOL_'+key+'_'+what
    img=bpy.data.images.new(name,width=dim,height=dim,alpha=False,float_buffer=False,is_data=what!='BaseColor')
    img.colorspace_settings.name='sRGB' if what=='BaseColor' else 'Non-Color'
    img.file_format='PNG';img.filepath_raw=str(tex/(name+'.png'))
    restore=[]
    for mat in set(me.materials):
        nt=mat.node_tree
        b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        n=nt.nodes.new('ShaderNodeTexImage');n.image=img
        final=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        restore.append((nt,b,final,n))
        if what in ['BaseColor','ORM']:
            emissive=nt.nodes.new('ShaderNodeEmission')
            nt.links.new(emissive.outputs[0],final.inputs[0])
            if what=='BaseColor':
                inp=b.inputs['Base Color']
                if inp.is_linked:nt.links.new(inp.links[0].from_socket,emissive.inputs[0])
                else:emissive.inputs[0].default_value=inp.default_value
            else:
                channels=nt.nodes.new('ShaderNodeCombineColor')
                ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.samples=12;ao.inputs['Distance'].default_value=3.45
                nt.links.new(ao.outputs['AO'],channels.inputs[0])
                for i,k in [(1,'Roughness'),(2,'Metallic')]:
                    inp=b.inputs[k]
                    if inp.is_linked:nt.links.new(inp.links[0].from_socket,channels.inputs[i])
                    else:channels.inputs[i].default_value=inp.default_value
                nt.links.new(channels.outputs[0],emissive.inputs[0])
        nt.nodes.active=n;n.select=True
    print('Bake start',name,flush=True)
    r=bpy.ops.object.bake(type='NORMAL' if what=='Normal' else 'EMIT',margin_type='EXTEND',margin=5,
                          use_selected_to_active=False,uv_layer='Atlas',normal_space='TANGENT',use_clear=True)
    assert 'FINISHED' in r,r
    img.save()
    for nt,b,final,n in restore:
        nt.links.new(b.outputs[0],final.inputs[0]);nt.nodes.remove(n)
    print('Bake OK',img.filepath,flush=True)
def stage2():
    for key,dim in [('Face',2048),('Kit',4096)]:
        o=bpy.data.objects['SOL_'+key]
        for what in ['BaseColor','ORM','Normal']:
            if 'resume' in options and (tex/('T_SOL_'+key+'_'+what+'.png')).exists():continue
            bake(key,o,dim,what)
if 'bake' in options:stage2()
def baked_mat(key):
    mat=bpy.data.materials.new('M_SOL_'+key)
    mat.use_nodes=True;mat.use_backface_culling=False
    nt=mat.node_tree;wire=nt.links.new
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Specular IOR Level'].default_value=.31
    def texture(what,y):
        n=nt.nodes.new('ShaderNodeTexImage');n.location=(-850,y)
        n.image=bpy.data.images.load(str(tex/('T_SOL_'+key+'_'+what+'.png')))
        n.image.colorspace_settings.name='sRGB' if what=='BaseColor' else 'Non-Color'
        return n.outputs[0]
    wire(texture('BaseColor',570),b.inputs['Base Color'])
    sep=nt.nodes.new('ShaderNodeSeparateColor');sep.location=(-450,150)
    wire(texture('ORM',150),sep.inputs[0])
    wire(sep.outputs[1],b.inputs['Roughness']);wire(sep.outputs[2],b.inputs['Metallic'])
    normal=nt.nodes.new('ShaderNodeNormalMap');normal.location=(-450,-280)
    wire(texture('Normal',-290),normal.inputs['Color']);wire(normal.outputs[0],b.inputs['Normal'])
    return mat
def stage3():
    for key in ('Face','Kit'):
        o=bpy.data.objects['SOL_'+key];out[key]=o
        me=o.data
        for uv in list(me.uv_layers):
            if uv.name!='Atlas':me.uv_layers.remove(uv)
        me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
        for nm in ['Dye','Glaze','RestCoord']:
            item=me.attributes.get(nm)
            if item:me.attributes.remove(item)
        me.materials.clear()
        me.materials.append(baked_mat(key))
        for p in me.polygons:p.material_index=0
    activate(out['Face']);out['Kit'].select_set(True);bpy.ops.object.join()
    sol=out['Face'];sol.name='SK_SOL_001';sol.data.name='SK_SOL_001'
    rig.data.pose_position='POSE'
    scene.frame_set(136)
    assert not sol.data.validate(clean_customdata=False)
    if 'look' in options:
        for pref,f,label,w,h in [('Signal 1',136,'white',850,1100),('Portrait',1,'face',710,850),('Performance',55,'test',850,650)]:
            scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(pref))
            scene.frame_set(f);scene.render.resolution_x=w;scene.render.resolution_y=h
            scene.cycles.samples=22;scene.cycles.use_denoising=True
            scene.render.filepath=str(TMP/'Checks'/('game_'+label+'.png'))
            bpy.ops.render.render(write_still=True)
    scene.cycles.use_denoising=True
    scene.frame_set(1)
    scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith('Signal 1'))
    activate(sol);rig.select_set(True)
    print('GAME',len(sol.data.vertices),len(sol.data.loop_triangles),[m.name for m in sol.data.materials],list(sol.data.uv_layers.keys()))
    if 'fbx' in options:
        bpy.ops.export_scene.fbx(filepath=str(EXP/'SK_SOL_001.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,
          use_armature_deform_only=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
          mesh_smooth_type='FACE',use_tspace=True,use_mesh_modifiers=True,bake_anim=True,bake_anim_use_nla_strips=False,
          bake_anim_use_all_actions=False,bake_anim_step=1,bake_anim_simplify_factor=0,embed_textures=False,path_mode='RELATIVE')
        bpy.ops.export_scene.gltf(filepath=str(EXP/'CH_SOL_001.glb'),use_selection=True,export_format='GLB',
          export_animations=True,export_animation_mode='ACTIVE_ACTIONS',export_frame_range=True,export_skins=True,export_normals=True,
          export_tangents=True,export_materials='EXPORT',export_yup=True,export_image_format='AUTO',export_force_sampling=True)
        sys.path.insert(0,str(D))
        from metres import convert
        convert(EXP/'CH_SOL_001.glb')
        bpy.ops.object.select_all(action='DESELECT')
        scene.frame_set(136)
        for a in bpy.data.screens:
            for ar in a.areas:
                if ar.type=='VIEW_3D':
                    ar.spaces.active.shading.color_type='TEXTURE'
        scene.render.resolution_x=1500;scene.render.resolution_y=1940;scene.cycles.samples=40
        scene.render.filepath='//Renders/Signal_'
        bpy.data.orphans_purge(do_recursive=True)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(EXP/'CH_SOL_001_Game.blend'),compress=True)
if 'look' in options or 'fbx' in options:stage3()
