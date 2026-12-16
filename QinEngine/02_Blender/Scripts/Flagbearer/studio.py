# Permanent portrait stage. Kept separate from the mesh export.
floor.hide_render=True;floor.hide_set(True)
def cyclorama():
    cyc=Mesh('Seamless sweep','Backdrop',None)
    row=[]
    P=[(-1300,-.06),(-400,-.06),(0,-.06),(155,-.06)]
    P+=[(155+145*sin(i*pi/34),144.94-145*cos(i*pi/34)) for i in range(1,18)]
    P+=[(300,520),(300,1500)]
    for y,z in P:
        row.append([cyc.vert((x,y,z)) for x in (-3000,3000)])
    cyc.grid(row,tiles=(35,15))
    o=cyc.finish(c=STAGE)
    o.display_type='WIRE'
    return o
material('Backdrop','716e68',.89)
cyc=cyclorama()
# Restrained secondary colour, avoiding glare on the white flag.
bpy.data.lights['A • High softbox'].energy=144*10000
bpy.data.lights['B • Silk'].energy=51*10000
bpy.data.lights['C • Sunset'].energy=151*10000
bpy.data.lights['D • Eye'].energy=7*10000
light('E • Nimbus',(-180,99,204),(-90,260,128),47,160,(.88,.91,1))
keyWhite=camera('Signal 1 | Ivory',(176,-641,157),(-1,-41,129),103)
keyBlack=camera('Signal 0 | Black',(-139,-645,153),(11,-40,130),103)
keyZero=camera('Ready | Both lowered',(95,-601,135),(0,-44,95),106)
facecam=camera('Portrait | Close',(30,-140,159),(0,-1,151),92)
bodycam=camera('Costume | Front',(0,-545,96),(0,-2,93),114)
sidecam=camera('Costume | 3 quarter',(280,-490,133),(0,-2,94),115)
backcam=camera('Costume | Back',(-150,553,119),(0,-2,94),119)
screen=camera('Performance | 30fps',(49,-647,154),(5,-47,130),54)
# Safe overscan for all camera motions.
def setup_scene():
    s.frame_set(136);s.camera=keyWhite
    s.cycles.samples=48;s.cycles.adaptive_threshold=.016
    s.render.resolution_percentage=100;s.render.resolution_x=1500;s.render.resolution_y=1940
    s.render.filepath='//Renders/Signal_';s.render.image_settings.file_format='PNG'
    for obj in STAGE.objects:
        obj.hide_set(True)
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(False)
    bpy.context.view_layer.objects.active=rig
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                space=ar.spaces.active;space.clip_start=.25;space.clip_end=9000
                space.shading.type='SOLID';space.shading.color_type='MATERIAL';space.shading.light='STUDIO'
                space.shading.studio_light='paint.sl' if any(st.name=='paint.sl' for st in bpy.context.preferences.studio_lights) else 'studio.sl'
                space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
                space.overlay.show_overlays=False
                space.region_3d.view_distance=410
                space.region_3d.view_location=(0,-39,126)
                space.region_3d.view_rotation=(V((0,-39,126))-V((107,-576,160))).to_track_quat('-Z','Y')
                space.region_3d.view_perspective='PERSP'
    readme=bpy.data.texts.new('README  ·  秦阵')
    readme.write("""秦阵   /   CH_SOL_001    旗手
正向 −Y，身高 175 cm（不含发髻），1 Blender 单位 = 1 cm。
空格播放。1–43 观察，70 左黑旗 0，127 右白旗 1，190 复位 0，240 待机。
Numpad 0 切换镜头，F12 渲染当前帧。默认工作视口使用材质固有色，最终效果以 Cycles 为准。
Armature 的动作编辑器内另有 9 个第 1 到 121 帧的同步循环。Ready 待机，Black_1 到 4 与 Ivory_1 到 4 分别对应两只手抬起的四档角度。
对象按部件分组，可分别编辑。要看骨架，在 Outliner 选择 Armature，再开启叠加显示，切到姿态模式。
02 Studio 集合只用于渲染。另存文件后修改。运行时版本和资产来源见同项目 00_Documentation/CH_SOL_001。
""")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CH_SOL_001.blend'),compress=True)
if mode=='final':setup_scene()
if mode=='draft':
    for cam,frame,n,w,h in [(keyWhite,136,'white',820,1060),(keyBlack,73,'black',820,1060),(keyZero,1,'ready',820,920),(facecam,8,'portrait',820,1100),(screen,56,'wide',1110,830)]:
        s.frame_set(frame);render(cam,n,w,h,16)

