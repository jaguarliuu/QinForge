"""Offline Blender 5 tool. Rebind an exported TianShu QTF1 to a new copy of TS_Court.
Usage: blender -b --factory-startup --python-exit-code 1 --python retape.py -- TS_Court.blend in.qtf out.blend
Audit only: same arguments but omit the output file. Never edits the source.
Standalone. No import from a working copy of the art pipeline is required.
"""
import math
import struct
import sys
from pathlib import Path
import numpy as np

ops={4:'ADD',6:'SUB',8:'AND',10:'OR',12:'XOR',14:'NAND',16:'NOT',17:'SHL',18:'SHR'}
def require(cond,reason):
    if not cond:raise ValueError(reason)

def validate(path):
    """Check header, flags, pulse times and an independent optical read of each row."""
    require(path.is_file() and path.stat().st_size==8400180,'Expected an 8400180-byte QTF1 file')
    with path.open('rb') as f:
        signature,width,height,ticks,bits,planes,op,a,b,y,c,z=struct.unpack('<12I',f.read(48))
        require((signature,width,height,ticks,bits,planes)==(0x31465451,600,500,132,20,7),'Invalid QTF1 header')
        require(max(a,b,y)<256 and op in ops,'Unknown calculation')
        test={4:a+b,6:a-b,8:a&b,10:a|b,12:a^b,14:~(a&b),16:~a,17:a<<1,18:a>>1}[op]
        carry={4:a+b>255,6:a>=b,17:a>>7,18:a&1}.get(op,0)
        require((y,c,z)==(test&255,carry,(test&255)==0),'Inconsistent QTF1 result or status')
        rx=list(f.read(132))
        planes=np.fromfile(f,'<i4').reshape(7,300000)
    require(planes.min()>=0 and planes.max()<1<<20 and planes[-1].max()<1<<12,'Excess bits in sample word')
    traffic=[(10,a),(70,y)]
    if op<16:traffic.insert(1,(22,b))
    expected=[0]*132
    bits=planes.reshape(7,50,10,60,10)
    # The TS_Court reel has no injected faults. Measure a coarse majority of
    # all 100 cohorts per tile, then the redundant columns of the same channel.
    # The CPU itself reads the exact carrier mask (Legions.h).
    cols=np.arange(60)
    lane=7-((cols+6)&7)
    for start,payload in traffic:
        expected[start+50:]=[payload]*(132-start-50)
        for row in range(50):
            tick=start+row
            flags=(bits[tick//20,row]>>(tick%20))&1
            votes=(flags.sum(axis=(0,2))>50)
            active=((cols<26)|(cols>=34)) if 5<=row<=7 else np.ones(60,bool)
            word=0
            for k in range(8):
                valid=active&(lane==k)
                if 2*votes[valid].sum()>valid.sum():word|=1<<k
            require(word==payload,f'Relay mismatch at tick {tick}, row {row}')
    require(rx==expected,'Receiver timestamps are inconsistent with the transport')
    print('QTF1',ops[op],a,b,'=',y,'C',c,'Z',z,'verified rows',len(traffic)*50,flush=True)
    return [op,a,b,y,c,z],rx,planes

def dial(objects,bit):
    group=[o for o in objects if ('bit %d '%bit) in o.name and o.type=='MESH']
    require(len(group)==1,f'Missing or ambiguous dial {bit}')
    return group[0]

def audit(scene,host,registers,rx,planes):
    import bpy
    require(list(host['registers'])==registers and scene['result']==registers[3],'Reel metadata')
    readback=np.empty(300000,dtype=np.int32)
    for i,word in enumerate(planes):
        host.data.attributes[f'FlagWord_{i}'].data.foreach_get('value',readback)
        require(np.array_equal(word,readback),f'Bad word {i}')
    start=scene.frame_current
    try:
        for t in (0,10,19,20,22,28,40,50,62,63,69,73,75,80,101,119,120,123,131):
            scene.frame_set(t*3+1)
            data=host.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            require(len(data.polygons)==300000,'Expected the compact viewport. Disable Detailed viewport before saving.')
            data.polygons.foreach_get('material_index',readback)
            require(np.array_equal(readback,(planes[t//20]>>(t%20))&1),f'Evaluated colors differ at tick {t}')
            if not (60<=t<63 or 72<=t<75 or 120<=t<123):
                measured=sum((math.cos(dial(scene.objects,b).rotation_euler.y)<0)<<b for b in range(8))
                require(measured==rx[t],f'Dial {measured} vs {rx[t]} at tick {t}')
    finally:scene.frame_set(start)
    print('PASS: 2,100,000 packed words, 19 evaluated snapshots and 8 dials',flush=True)

def apply_tape(scene,host,registers,rx,planes,src):
    import bpy
    op,a,b,y,c,z=registers
    for i,word in enumerate(planes):host.data.attributes[f'FlagWord_{i}'].data.foreach_set('value',word)
    host.data.update()
    host['source']=src.name
    host['registers']=registers
    scene['result']=y
    scene['reel']=f'{src.name} · 24 frames/s · 3 frames per sample'
    for bidx in range(8):
        obj=dial(scene.objects,bidx)
        obj.animation_data_clear()
        last=-1
        for t,byte in enumerate(rx):
            bit=(byte>>bidx)&1
            if last==bit:continue
            if t==0:phase=math.atan(.338)+math.pi*bit
            else:
                obj.keyframe_insert('rotation_euler',frame=1+3*t)
                phase+=math.pi
            obj.rotation_euler.y=-phase
            obj.keyframe_insert('rotation_euler',frame=1+3*t+(7 if t else 0))
            last=bit
    stamps={31:'置数 A · %d'%a,67:'置数 B · %d'%b if op<16 else '单操作数',91:'第一位 · '+ops[op],
            217:'收到 B' if op<16 else '等待应答',368:'铜盘 · %d'%y}
    for marker in scene.timeline_markers:
        if marker.frame in stamps:marker.name=stamps[marker.frame]
    for action in list(bpy.data.actions):
        if action.users==0 and 'bit ' in action.name:bpy.data.actions.remove(action)
    scene.frame_set(368)
    scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith('C '))

def main(argv):
    import bpy
    require(len(argv) in (2,3),'Expected TS_Court.blend track.qtf [new.blend]')
    base,src=map(lambda s:Path(s).resolve(strict=True),argv[:2])
    require(base.suffix.lower()=='.blend' and src.suffix.lower()=='.qtf','File types')
    output=Path(argv[2]).resolve() if len(argv)>2 else None
    if output:
        require(output.suffix.lower()=='.blend' and not output.exists() and output.parent.is_dir(),'Output must be a new .blend in an existing folder')
    args=validate(src)
    bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    require(not bpy.data.libraries and all(i.packed_file or i.users==0 or i.source!='FILE' for i in bpy.data.images),'The source is not packed')
    host=next(o for o in s.objects if o.type=='MESH' and o.data.attributes.get('FlagWord_0'))
    if output:apply_tape(s,host,*args,src)
    audit(s,host,*args)
    if output:
        bpy.context.preferences.filepaths.save_version=0
        require(not output.exists(),'Output appeared during verification')
        r=bpy.ops.wm.save_as_mainfile(filepath=str(output),relative_remap=False,compress=True)
        require('FINISHED' in r and output.is_file(),'Could not write copy')
        print('NEW COPY',output,flush=True)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])

