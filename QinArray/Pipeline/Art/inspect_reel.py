"""Verify viewport, actual instancing and the mechanical dials against the source reel."""
import sys,math,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import blend
import loom
bpy.ops.wm.open_mainfile(filepath=str(blend/'TS_Court.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
obj=next(o for o in s.objects if o.name.endswith("flags"))
src=blend/"TS_Court.qtf"
meta,ref=loom.trace(src)
loom.check(obj,src)
for t in (0,62,74,122,131):
    s.frame_set(3*t+2)
    value=sum((int(math.cos(next(o for o in s.objects if 'bit %d '%b in o.name).rotation_euler.y)<0)<<b) for b in range(8))
    print('DIAL',t,value,flush=True)
    assert value==meta['receiver'][t]
mod=obj.modifiers[0]
port=next(n for n in mod.node_group.nodes if n.type=="SWITCH").inputs['Switch']
mod.node_group.links.remove(port.links[0])
port.default_value=False
obj.update_tag()
for t in (11,120):
    s.frame_set(3*t+1)
    graph=bpy.context.evaluated_depsgraph_get()
    tally=np.full(ref.shape[1],-1,dtype=np.int32)
    for e in graph.object_instances:
        if not e.is_instance or not e.object.name.startswith("Band"):continue
        x,y,z=e.matrix_world.translation
        y=-y
        ix,iy=round(x/120-.49),round((y+3000)/100-.49)
        col=iy*10+round((y+3000-iy*100-2.8)/9.44)
        row=ix*10+round((x-ix*120-3.36)/11.328)
        assert 0<=col<600 and 0<=row<500,(col,row,x,y)
        tally[row*600+col]=1 if "Black" in e.object.name else 0
    correct=(ref[t//20]>>(t%20))&1
    print("Instances",t,(tally>=0).sum(),(tally==1).sum(),"black, expected",correct.sum(),"correct",(tally==correct).sum(),flush=True)
    assert (tally==correct).all()
print("REEL PASS",flush=True)

