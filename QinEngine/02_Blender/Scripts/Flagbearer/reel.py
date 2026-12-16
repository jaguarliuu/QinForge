"""Render from the re-opened saved file. No dependency on the construction scripts."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
root=Path(__file__).resolve().parents[3]
s=bpy.context.scene
cp=bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX';cp.refresh_devices()
for device in cp.devices:device.use=device.type=='OPTIX'
if any(d.use for d in cp.devices):s.cycles.device='GPU'
print('Readback',s.camera.name,len(bpy.data.objects['Armature'].data.bones),[(i.name,i.packed_file is not None) for i in bpy.data.images if i.source=='FILE'])
out=root/'05_Cinematics'/'CH_SOL_001'
tmp=root/'_work'/'Frames';tmp.mkdir(exist_ok=True)
def camera(prefix):return next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(prefix))
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.resolution_percentage=100
def snap(cam,f,w,h,n,sp):
    s.frame_set(f);s.camera=cam
    s.render.resolution_x=w;s.render.resolution_y=h
    s.cycles.samples=sp;s.render.filepath=str(n)+'.png'
    bpy.ops.render.render(write_still=True)
def stills():
    for name,prefix,f,w,h in [('01_Ivory','Signal 1',136,1640,2120),('02_Black','Signal 0',73,1640,2120),('03_Portrait','Portrait',1,1640,2100),('04_Ready','Ready',1,1640,1872)]:
        snap(camera(prefix),f,w,h,out/name,54)
def portraits():
    for n,prefix in [('Front','Costume | Front'),('Back','Costume | Back'),('Quarter','Costume | 3')]:
        for o in bpy.data.collections['08 • Binary flags'].objects:o.hide_render=True
        snap(camera(prefix),1,1100,1430,out/('Tailoring_'+n),36)
def movie(test=False):
    cam=camera('Performance')
    s.cycles.adaptive_threshold=.022
    cam.data.lens=71.0
    for j in ([1,55,73,135,185,240] if test else range(1,241)):
        dest=tmp/(('test' if test else '')+str(j).zfill(4))
        if not test and dest.with_suffix('.png').exists():continue
        t=(j-1)/239
        cam.location=(71*math.sin(math.tau*t-.86),-650-8*math.cos(math.tau*t),151-10*math.cos(math.tau*t))
        v=Vector((6.,-40.,128.7))-cam.location
        cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
        snap(cam,j,570 if test else 1440,570 if test else 1440,dest,6 if test else 18)
args=sys.argv[sys.argv.index('--')+1:]
if 'test' in args:movie(True)
if 'stills' in args:stills()
if 'movie' in args:movie()
if 'portraits' in args:portraits()
