"""Stand-alone Cycles stage, complementary to the live UE5 production.
A camera, lighting and a reversible binary reel, no drivers or script autorun.
Use Blender 5.2 in background mode. See Manual/Production.md.
"""
import sys,re,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
import loom
import numpy as np
from mathutils import Quaternion, Euler
from math import radians, degrees
s=fresh()
s.name="天枢 · The Court of the Turning Sun"
s.unit_settings.scale_length=1.
s.frame_start=1;s.frame_end=396
s.render.resolution_x=2560;s.render.resolution_y=1440
s.render.resolution_percentage=100
s.cycles.samples=80;s.cycles.max_bounces=5
s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
s.cycles.transparent_max_bounces=12
s.cycles.sample_clamp_indirect=3.
s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.023
s.cycles.device='GPU'
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='16'
s.render.filepath="//Court/"
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.85
lib=root/'Art'/'Library'
def group(label):
    c=bpy.data.collections.new(label)
    s.collection.children.link(c)
    return c
pavilion=group("01  ·  王台    The Regent")
dais=group("02  ·  九重    Architecture")
brass=group("03  ·  浑仪    Astronomical instruments")
result=group("04  ·  铜盘    Eight mechanical indicators")
field=group("05  ·  万旗    Discrete machine state")
terrain=group("06  ·  关中    Mountain ranges and plain")
lamps=group("07  ·  霞光    Lights")
cameras=group("08  ·  机位    Lenses")
actors={}
for name,coll in [('Regent',pavilion),('Assembly',pavilion),('StarReader',brass),('Receiver',result),('Citadel',dais),('HighHall',dais),('Terraces',dais),('Peristyle',dais),('Clocks',dais),('Hinterland',terrain)]:
    with bpy.data.libraries.load(str(blend/(name+".blend")),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n.startswith('SM_')]
    for o in dst.objects:
        coll.objects.link(o)
        o.data.transform(Matrix.Scale(.01,4));o.location*=.01
        for slot in o.material_slots:
            base=re.sub(r'\.\d{3}$','',slot.material.name)
            if base!=slot.material.name and base in bpy.data.materials:slot.material=bpy.data.materials[base]
        actors[o.name[3:]]=o
    print('READ',name,flush=True)
import trio
trio.bring(group("09  ·  三人门    XOR · A, B → Y"))
bpy.data.orphans_purge(do_recursive=True)
actors["Hinterland"].scale.z=.44
src=blend/"TS_Court.qtf"
host,record=loom.make_array(field,src)
host.scale=(.01,)*3
loom.check(host,src)
def animate():
    o=actors['Regent'];me=o.data
    n=len(me.vertices)
    rows=np.empty(len(me.loops),dtype=np.int32)
    me.loops.foreach_get('vertex_index',rows)
    basis=np.empty((n,3),dtype='f')
    me.vertices.foreach_get('co',basis.ravel())
    layers=np.zeros((n,6),dtype='f')
    coords=np.empty((len(rows),2),dtype='f')
    for j in range(3):
        me.uv_layers['Cue '+str(j)].data.foreach_get('uv',coords.ravel())
        coords[:,1]=1.-coords[:,1]
        layers[rows,j*2:j*2+2]=coords
    layers[:,[1,4]]*=-1;layers*=.01
    print("CUE extent",layers.min(axis=0),layers.max(axis=0),flush=True)
    o.shape_key_add(name="At rest")
    lift=o.shape_key_add(name="举令  ·  Rise")
    arc=o.shape_key_add(name="袖弧  ·  Arc")
    lift.data.foreach_set("co",(basis+layers[:,:3]).ravel())
    arc.data.foreach_set("co",(basis+layers[:,3:]).ravel())
    for f in range(1,397,2):
        k=ease(ramp(f,13,52))-.107*ease(ramp(f,54,72))
        if f>80:k+=.014*sin((f-80)*.078)
        k*=1.-ease(ramp(f,363,395))
        lift.value=k;arc.value=4.*k*(1.-k)
        lift.keyframe_insert("value",frame=f);arc.keyframe_insert("value",frame=f)
    a=radians(23.9)
    actors["Instrument"].rotation_euler.z=-a
    axle=Quaternion((0,0,1),-a)
    for i in range(3):
        o=actors["Orbit"+str(i)]
        o.rotation_mode='QUATERNION'
        for f in range(1,413,12):
            t=(f-1)/24
            angle=(.73,1.29,-.55)[i]+t*(.137,-.26,.416)[i]
            o.rotation_quaternion=axle@Quaternion((0,0,-1) if i==1 else (0,1,0),angle)
            o.keyframe_insert("rotation_quaternion",frame=f)
    for b in range(8):
        o=actors["Tally"]
        if b!=0:
            o=o.copy();o.animation_data_clear();result.objects.link(o)
        o.name="回读  |  bit %d  ·  %d"%(b,1<<b)
        ang=math.atan(.338)
        o.location=actors["ReturnDial"].location+V((cos(ang)*1.974,-(b-3.5)*2.86,sin(ang)*1.974))
        last=-1;pos=0.
        for t,byte in enumerate(record['receiver']):
            bit=(byte>>b)&1
            if bit!=last:
                if last<0:
                    pos=pi*bit
                    o.rotation_euler.y=-ang-pos
                else:
                    o.keyframe_insert("rotation_euler",frame=1+3*t)
                    pos+=pi
                    o.rotation_euler.y=-ang-pos
                o.keyframe_insert("rotation_euler",frame=1+3*t+(0 if t==0 else 7))
                last=bit
    for at,mark in [(1,'待命'),(13,'举令'),(31,'置数 A · %d'%record['A']),(67,'置数 B · %d'%record['B']),(91,'第一位'),(181,'收到 A'),(211,'发回结果'),(217,'收到 B'),(361,'五十排后'),(368,'铜盘 · %d'%record['Y'])]:
        s.timeline_markers.new(mark,frame=at)
animate()
def node(tree,kind,x,y):
    n=tree.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def connect(tree,a,b):
    if isinstance(a,bpy.types.NodeSocket):tree.links.new(a,b)
    else:b.default_value=a
def mathnode(tree,kind,u,v,x,y,clamp=False):
    n=node(tree,"Math",x,y);n.operation=kind;n.use_clamp=clamp
    connect(tree,u,n.inputs[0]);connect(tree,v,n.inputs[1])
    return n.outputs[0]
def plane(name,mid,width,height):
    verts=[(x*width/2,y*height/2,0)for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],[(0,1,2,3)])
    obj=bpy.data.objects.new(name,me);terrain.objects.link(obj)
    obj.location=mid;return obj
def daylight():
    sky=s.world;sky.use_nodes=True
    t=sky.node_tree
    bg=t.nodes['Background']
    coord=node(t,'TexCoord',-1250,110)
    tilt=node(t,'VectorRotate',-1030,115)
    tilt.rotation_type='AXIS_ANGLE'
    tan=radians(25)
    tilt.inputs['Axis'].default_value=(sin(tan),cos(tan),0)
    tilt.inputs['Angle'].default_value=radians(3.25)
    t.links.new(coord.outputs['Generated'],tilt.inputs['Vector'])
    yaw=node(t,'VectorRotate',-800,115)
    yaw.rotation_type='Z_AXIS';yaw.inputs['Angle'].default_value=radians(-15.6)
    t.links.new(tilt.outputs['Vector'],yaw.inputs['Vector'])
    env=node(t,'TexEnvironment',-560,150)
    env.image=bpy.data.images.load(str(lib/'kloppenheim_06_puresky'/'kloppenheim_06_puresky_8k.hdr'))
    t.links.new(yaw.outputs[0],env.inputs[0])
    mix=node(t,'MixRGB',-220,190);mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(1.15,.85,.679,1.)
    t.links.new(env.outputs[0],mix.inputs[1])
    bg.location=(10,170);t.nodes['World Output'].location=(250,150)
    t.links.new(mix.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.86
    sun=bpy.data.lights.new("长日  |  8°",'SUN')
    sun.energy=10.1;sun.angle=radians(1.75);sun.color=(1.,.726,.466)
    actor=bpy.data.objects.new(sun.name,sun);lamps.objects.link(actor)
    actor.location=(-128,-5,118)
    actor.rotation_euler=V((-.897487,.418506,-.139173)).to_track_quat('-Z','Y').to_euler()
    # Large silk bounce on the balcony. It only illuminates a few metres of foreground.
    lamp=bpy.data.lights.new("绢幕  |  East bounce",'AREA')
    lamp.energy=613;lamp.color=(.76,.82,1.)
    lamp.shape='DISK';lamp.size=6.
    ob=bpy.data.objects.new(lamp.name,lamp);lamps.objects.link(ob)
    ob.location=(-132.5,3.2,113)
    ob.rotation_euler=(V((-129.,.7,109))-ob.location).to_track_quat('-Z','Y').to_euler()
    skyfill=bpy.data.lights.new("反照  |  Zenith",'SUN')
    skyfill.energy=.87;skyfill.angle=radians(24.);skyfill.color=(.61,.77,1.)
    actor=bpy.data.objects.new(skyfill.name,skyfill);lamps.objects.link(actor)
    actor.location=(-117,-9,119);actor.rotation_euler=(radians(-13),radians(18),0)
    lamp=bpy.data.lights.new("反照  |  Silk",'AREA')
    lamp.energy=820;lamp.color=(.91,.908,1.)
    lamp.shape='DISK';lamp.size=5.
    ob=bpy.data.objects.new(lamp.name,lamp);lamps.objects.link(ob)
    ob.location=(-14.4,2.15,5)
    ob.rotation_euler=(V((-11.,0.,1.65))-ob.location).to_track_quat('-Z','Y').to_euler()
daylight()

def strata(which,m,scale,mixamt,distance,wall=False):
    t=m.node_tree;bs=t.nodes["Principled BSDF"]
    pos=node(t,"TexCoord",-1300,330)
    size=node(t,"VectorMath",-1070,330)
    size.operation='SCALE';size.inputs["Scale"].default_value=scale
    t.links.new(pos.outputs["Object" if wall else "UV"],size.inputs[0])
    tex=node(t,'TexImage',-827,337)
    if wall:
        tex.projection="BOX";tex.projection_blend=.27
    tex.image=bpy.data.images.load(str(lib/which/(which+'_diff_2k.jpg')),check_existing=True)
    t.links.new(size.outputs[0],tex.inputs[0])
    base=bs.inputs["Base Color"]
    ea=node(t,'HueSaturation',-540,395)
    ea.inputs["Saturation"].default_value=.62
    ea.inputs["Value"].default_value=2.7
    t.links.new(tex.outputs[0],ea.inputs['Color'])
    mix=node(t,'MixRGB',-217,340)
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=mixamt
    connect(t,base.links[0].from_socket if base.is_linked else base.default_value[:],mix.inputs[1])
    t.links.new(ea.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],base)
    if distance>0:
        bump=node(t,'Bump',-198,-183);bump.inputs['Distance'].default_value=distance;bump.inputs['Strength'].default_value=.59
        bump.invert=False
        t.links.new(tex.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],bs.inputs['Normal'])
def surface():
    plain=plane("渭原  |  Core",(2800,0,-.005),57000,57000)
    loam=loom.chip("黄土  |  Loess",'705845')
    plain.data.materials.append(loam)
    strata('aerial_sand',loam,.0015,.87,.08,True)
    track=plane("旱土  |  Gate apron",(-208,0,-.002),422.,6072.)
    dirt=loom.chip("阡陌  |  Dust",'725e4e')
    track.data.materials.append(dirt)
    strata('dirt_floor',dirt,.293,.87,.065,True)
    rock=bpy.data.materials['Cliffs'];t=rock.node_tree
    bs=t.nodes['Principled BSDF'];base=bs.inputs['Base Color']
    col=base.links[0].from_socket
    parts=node(t,'SeparateColor',-880,-80);t.links.new(col,parts.inputs[0]);col.node.location=(-1270,-110)
    mix=node(t,'MixRGB',-593,-266)
    mix.inputs[1].default_value=(*rgb('413939'),1.)
    mix.inputs[2].default_value=(*rgb('ad8670'),1.)
    t.links.new(parts.outputs[2],mix.inputs[0])
    mul=node(t,'MixRGB',-350,16);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.94
    t.links.new(parts.outputs[0],mul.inputs[1]);t.links.new(mix.outputs[0],mul.inputs[2]);t.links.new(mul.outputs[0],base)
    strata('rock_face_03',rock,.004,.55,7.,True)
    colors={'Royal':'251d20','Filament':'be915b','Gilt':'bc8644','Enamel':'ede0d2','FoundMetal':'885634','Bronze':'7f6441','Damask':'7c211a','Timber':'502923','Standard':'91301c','Glaze':'343b42','Brick':'756b65','Earthwall':'a17a5c','Paving':'ad9983','Ranks':'423440','Cliffs':'786458','Ember':'ff460c','Cinder':'ff7e21'}
    for k,color in colors.items():
        if k not in bpy.data.materials:continue
        m=bpy.data.materials[k];m.diffuse_color=(*rgb(color),1)
        t=m.node_tree;bs=t.nodes["Principled BSDF"]
        if k in ['Gilt','Filament','FoundMetal','Bronze']:
            bs.inputs['Metallic'].default_value=.69 if k!='Filament' else .49
            bs.inputs['Roughness'].default_value=.33 if k in ['Gilt','Filament'] else .48
            strata('rusty_metal_03',m,.64,.23,.0018)
        if k in ['Royal','Damask','Standard']:
            bs.inputs['Sheen Weight'].default_value=.145 if k=='Royal' else .055
            bs.inputs['Sheen Roughness'].default_value=.51
            bs.inputs['Specular IOR Level'].default_value=.24 if k=='Royal' else .105
            bs.inputs['Roughness'].default_value=.54 if k=='Royal' else .794
            strata('quatrefoil_jacquard_fabric',m,1.34,.41,.0024)
        if k in ['Paving','Brick','Earthwall','Timber']:
            bs.inputs['Roughness'].default_value=.66 if k=='Paving' else .76
            strata({'Paving':'old_sandstone_02','Brick':'old_sandstone_02','Timber':'rough_wood','Earthwall':'clay_plaster'}[k],m,.64 if k in ('Paving','Brick') else .42,.73,.051 if k!='Timber' else .007,True)
        if k=='Glaze':
            bs.inputs["Coat Weight"].default_value=.37
        if k=='Enamel':
            bs.inputs["Coat Weight"].default_value=.24
            bs.inputs["Roughness"].default_value=.35
        if k in ['Cinder','Ember']:
            bs.inputs['Emission Color'].default_value=(1.,.165,.009,1.)
            bs.inputs["Emission Strength"].default_value=1.7 if k=='Cinder' else 11.
        if k=='Ember':
            uv=node(t,'TexCoord',-1400,150)
            sep=node(t,'SeparateXYZ',-1170,160)
            t.links.new(uv.outputs['UV'],sep.inputs[0])
            dx=mathnode(t,'SUBTRACT',sep.outputs[0],.5,-963,120)
            ax=mathnode(t,'ABSOLUTE',dx,0.,-774,130)
            fade=mathnode(t,'MULTIPLY',sep.outputs[1],.467,-930,-130)
            taper=mathnode(t,'SUBTRACT',fade,ax,-570,80)
            noise=node(t,'TexNoise',-717,-208);noise.inputs['Scale'].default_value=5.
            t.links.new(uv.outputs['UV'],noise.inputs['Vector'])
            peak=mathnode(t,'MULTIPLY',noise.outputs[0],.32,-479,-207)
            q=mathnode(t,'SUBTRACT',taper,peak,-321,-50)
            mix=mathnode(t,'MULTIPLY',q,9.,-150,40,True)
            t.links.new(mix,bs.inputs['Alpha'])
    for k in ("M_SOL_Face","M_SOL_Kit"):
        bpy.data.materials[k].diffuse_color=(*rgb("ad7554" if k.endswith("Face") else "342f2f"),1.)
surface()
def haze():
    # Camera-only analytic extinction. Short vertical paths preserve the
    # high-angle inspection shot. The sky-facing side scatters warm sunlight.
    g=bpy.data.node_groups.new('晨霭  |  Aerial perspective','ShaderNodeTree')
    g.interface.new_socket(name="Incoming",in_out="INPUT",socket_type="NodeSocketShader")
    g.interface.new_socket(name="Surface",in_out="OUTPUT",socket_type="NodeSocketShader")
    src=g.nodes.new('NodeGroupInput');src.location=(0,360)
    dest=g.nodes.new('NodeGroupOutput');dest.location=(966,350)
    cam=node(g,'CameraData',-1320,348)
    rays=node(g,'LightPath',-409,591)
    geom=node(g,'NewGeometry',-1320,-70)
    depth=mathnode(g,'MULTIPLY',cam.outputs['View Distance'],-.000117,-964,449)
    sky=mathnode(g,'EXPONENT',depth,1.,-749,437)
    tau=mathnode(g,'SUBTRACT',1.,sky,-539,399)
    sep=node(g,'SeparateXYZ',-1027,-64)
    g.links.new(geom.outputs['Incoming'],sep.inputs[0])
    up=mathnode(g,'ABSOLUTE',sep.outputs[2],0.,-827,67)
    amp=mathnode(g,'MULTIPLY',up,1.9,-645,83)
    falloff=mathnode(g,'SUBTRACT',1.,amp,-464,92,True)
    gain=mathnode(g,'MULTIPLY',tau,falloff,-250,184)
    f=mathnode(g,'MULTIPLY',gain,rays.outputs['Is Camera Ray'],64,200,True)
    dot=node(g,'VectorMath',-891,-218)
    dot.operation='DOT_PRODUCT'
    g.links.new(geom.outputs['Incoming'],dot.inputs[0])
    dot.inputs[1].default_value=(-.897487,.418506,-.139173)
    pos=mathnode(g,'MAXIMUM',dot.outputs['Value'],0.,-606,-253)
    direct=mathnode(g,'POWER',pos,14.,-400,-259)
    tint=node(g,'MixRGB',-176,-189)
    tint.inputs[1].default_value=(.351,.33,.325,1)
    tint.inputs[2].default_value=(1.83,1.32,.801,1)
    g.links.new(direct,tint.inputs[0])
    emission=node(g,'Emission',134,-74);g.links.new(tint.outputs[0],emission.inputs[0])
    mix=node(g,'MixShader',624,350)
    g.links.new(f,mix.inputs[0]);g.links.new(src.outputs[0],mix.inputs[1]);g.links.new(emission.outputs[0],mix.inputs[2])
    g.links.new(mix.outputs[0],dest.inputs[0])
    for m in bpy.data.materials:
        if not m.node_tree or m.name[:3] in ('0 ·','1 ·'):continue
        t=m.node_tree
        out=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not out or not out.inputs[0].is_linked:continue
        a=out.inputs[0].links[0].from_socket
        n=node(t,'Group',out.location.x+130,out.location.y);n.node_tree=g
        out.location.x+=465;t.links.new(a,n.inputs[0]);t.links.new(n.outputs[0],out.inputs[0])
haze()

def camera(name,where,aim,fov):
    data=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,data);cameras.objects.link(ob)
    if len(aim)==3:
        forward=(V(aim)-V(where)).normalized()
    else:
        p,y=map(radians,aim)
        forward=V((cos(p)*cos(y),-cos(p)*sin(y),sin(p)))
    ob.location=where
    ob.rotation_euler=Euler((0.,0.,-pi/2.)) if forward.z<-.999999 else forward.to_track_quat('-Z','Y').to_euler()
    data.clip_start=.025;data.clip_end=70000
    data.sensor_fit='HORIZONTAL';data.angle=radians(fov)
    if name[0] in ('F','H','I','J'):
        fstop,focus={'F':(3.,6.64),'H':(5.6,2.06),'I':(1.37,7.53),'J':(2.2,3.83)}[name[0]]
        data.dof.use_dof=True;data.dof.focus_distance=focus;data.dof.aperture_fstop=fstop
        data.dof.aperture_blades=9
    data.passepartout_alpha=1.
    data.display_size=.37
    return ob
s.camera=camera('A  ·  君临  |  Promontory',(-135.1,-.54,109.55),(-6.,1.9),68.)
camera('B  ·  朝仪  |  Procession',(-164.,0.,109.7),(.25,0.),61.)
camera('C  ·  五十传  |  Receiver',(-63.47,.32,62.38),(-93.28,0,54.16),50.)
camera('D  ·  九天  |  All 3,000 blocks',(3000.,0.,7650.),(-89.99,0.),76.)
camera('E  ·  运算中枢  |  Compute core',(782.,0.,994.),(-89.99,0.),68.)
camera('F  ·  玑衡  |  Armillary',(-149.65,4.63,111.28),(-143.78,7.78,110.17),55.)
camera('G  ·  阙  |  Terrace',(210.,220.,172.),(-173.,-5.,64.),53.)
camera('H  ·  冕  |  Crown',(-130.72,-.34,109.9),(-129.,.813,109.636),41.)
camera('I  ·  异或  |  Three bearers',(-19.25,1.46,1.39),(-11.3,-.14,1.46),60.)
camera('J  ·  回执  |  Witness',(-16.43,-2.02,1.57),(-12.42,-2.79,1.917),41.)
s.frame_set(115)
bpy.context.view_layer.update()
s['reel']="TS_Court.qtf · 24 frames/s · 3 frames per sample"
s['result']=record["Y"]
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        space=a.spaces.active
        space.clip_start=.025;space.clip_end=70000
        space.shading.type='SOLID';space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True;space.shading.cavity_type='SCREEN'
        space.shading.curvature_ridge_factor=1.21;space.shading.curvature_valley_factor=1.31
        space.overlay.show_overlays=False
        space.region_3d.view_distance=8.
        space.region_3d.view_location=V((-129.,.6,109.))
        space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=18
        space.region_3d.view_camera_offset=(0,0)
note=bpy.data.texts.new('00  ·  天枢  |  Read me')
note.write("""天枢  /  TS COURT
F12  渲染此帧     ·     24 fps     ·     1–396
A 王台    B 入朝    C 铜盘    D 全阵    E 运算区    F 浑仪    G 阙    H 冠冕
I 三人异或门    J 输出士    读第 40、136、232 与 328 帧得 0、1、0、1
在大纲中选相机，再按 Ctrl + 小键盘 0 切换。第 368 帧看 C 相机，黑为 1。

机器实算时序已嵌入 Geometry Nodes，不依赖外部路径或 Python。
默认立体视图以一个面代表一个百人队，每三帧更新一次。框体为旗色，按住中键环绕。
F12 自动换成分级实例。避免把三十万组全部转为实体网格。
若要查看另一组输入或使用不同指令，参阅 Production.md 的 QTF 导出章节。
UE 交互版可现场改变程序、旗位与星体初值，Blender 只回放这一卷。
""")
bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.source=='FILE' and i.users:
        assert i.packed_file,i.name
        # Force an unambiguous unpack location on another machine.
        i.filepath_raw="//textures/"+Path(i.filepath_raw).name
        for part in i.packed_files:part.filepath=i.filepath_raw
print("REEL",record["A"],record["B"],record["Y"],"images",len(bpy.data.images),"objects",len(s.objects),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(blend/"TS_Court.blend"),compress=True,relative_remap=False)

