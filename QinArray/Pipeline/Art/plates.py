"""Open the portable Blender file, verify packing, and render named stills.
blender -b --factory-startup --python-exit-code 1 --python Pipeline/Art/plates.py -- Court A115+C368 1600 16
"""
import sys,os,bpy,math,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import root,blend
args=sys.argv[sys.argv.index('--')+1:]
tag,spec,width,samples=(args+['']*4)[:4]
path=root/'Work'/'Preview'
if len(args)>4:path=Path(args[4])
path.mkdir(exist_ok=True,parents=True)
t0=time.perf_counter()
scene_file=Path(args[5]).resolve(strict=True) if len(args)>5 else blend/'TS_Court.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene_file),load_ui=False,use_scripts=False)
s=bpy.context.scene
assert all(i.packed_file or i.users==0 or i.source!='FILE' for i in bpy.data.images)
assert not len(bpy.data.libraries),list(bpy.data.libraries)
print('PACKED',len(bpy.data.images),len(s.objects),s['result'],str(path),flush=True)
cy=bpy.context.preferences.addons['cycles'].preferences
s.cycles.device='CPU'
try:
    cy.compute_device_type='OPTIX'
    cy.refresh_devices()
    for d in cy.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in cy.devices):s.cycles.device='GPU'
except TypeError:pass
s.cycles.samples=int(samples or 16)
s.render.resolution_x=int(width or 1280)
s.render.resolution_y=round(s.render.resolution_x*9/16)
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=19
s.render.use_persistent_data=True
for stage in (spec or 'A115').split('+'):
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(stage[0]+' '))
    s.frame_set(int(stage[1:]))
    if s.frame_current==368:
        val=0
        for b in range(8):
            obj=next(o for o in s.objects if 'bit %d '%b in o.name)
            val|=(int(math.cos(obj.rotation_euler.y)<0)<<b)
        assert val==s['result'],val
        print("DIAL",val,flush=True)
    s.render.filepath=str(path/(tag+'_'+stage+'.png'))
    print('START',stage,time.perf_counter()-t0,s.cycles.device,flush=True)
    bpy.ops.render.render(write_still=True)
    print('STILL',stage,time.perf_counter()-t0,s.render.filepath,flush=True)

