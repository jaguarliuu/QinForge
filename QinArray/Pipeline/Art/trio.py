"""A separate three-person XOR demonstrator at the near end of the court.
Use the original rig and re-time samples of its hand-keyed performance.
Disabled autorun is sufficient to view or render this file.
"""
from pathlib import Path
from workshop import *
def bring(collection):
    s=bpy.context.scene
    source=Path(__file__).resolve().parents[3]/'QinEngine'/'03_Exports'/'CH_SOL_001'/'CH_SOL_001_Game.blend'
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        dst.objects=['Armature','SK_SOL_001']
    master,skin=dst.objects
    for o in (master,skin):collection.objects.link(o)
    for i,m in enumerate(list(skin.data.materials)):
        name=m.name.split('.')[0]
        if name in bpy.data.materials:skin.data.materials[i]=bpy.data.materials[name]
    # Do not sample cloth motion on a reduced proxy. Keep both arms,
    # both hand grips and the chains embedded in the two pieces of silk.
    def capture(t):
        s.frame_set(t)
        return [(b.name,b.rotation_mode,b.location.copy(),b.rotation_quaternion.copy() if b.rotation_mode=="QUATERNION" else b.rotation_euler.copy(),b.scale.copy())for b in master.pose.bones]
    frames=[1,8,15,21,28,56,69,76,82,88,117,128,132,139,147,153]
    samples={t:capture(t) for t in frames}
    master.animation_data_clear()
    belts=[]
    for j,(x,y) in enumerate([(-10.9,2.45),(-10.9,0),(-12.5,-2.65)]):
        if j==0:rig=master;mesh=skin
        else:
            rig=master.copy();mesh=skin.copy()
            collection.objects.link(rig);collection.objects.link(mesh)
            rig.animation_data_clear()
            mesh.parent=rig
            for mod in mesh.modifiers:
                if mod.type=='ARMATURE':mod.object=rig
        role=['A','B','Y'][j]
        rig.name='XOR · '+role
        mesh.name='传令士  |  '+role
        rig.scale=(.01,)*3;rig.rotation_euler=(0.,0.,-pi/2);rig.location=(x,y,.0005)
        def put(at,k):
            for name,mode,loc,rot,scale in samples[k]:
                bone=rig.pose.bones.get(name)
                prop='rotation_quaternion' if mode=='QUATERNION' else 'rotation_euler'
                bone.location=loc;setattr(bone,prop,rot);bone.scale=scale
                for ch in ('location',prop):bone.keyframe_insert(data_path=ch,frame=at,group=name)
        put(1,1)
        # Return to neutral once per trial. The observer waits 13 frames
        # beyond the input flags. All four rows appear in Gray-code order.
        for r,(a,b) in enumerate([(0,0),(0,1),(1,1),(1,0)]):
            t=5+r*96
            if j==0:s.timeline_markers.new('XOR  %d%d → %d'%(a,b,a^b),frame=t+35)
            k=[a,b,a^b][j]
            start=t+(0,2,15)[j]
            middle=56 if k else 117
            ready=(69,76,82,88) if k else (128,132,139,147)
            put(start,(1,8,15,21)[(r+j)%4])
            put(start+6,middle);put(start+12,ready[0])
            for step in range(start+18,t+75,6):put(step,ready[((step-start)//6+j)%4])
            put(t+76,ready[0]);put(t+82,middle);put(t+88,15)
        rig.animation_data.action.name='旗语 | XOR · '+role
        belts.append(rig)
    for k,v in enumerate((0,1,0,1)):
        s.frame_set(40+k*96)
        values=[]
        for ri in belts:
            l,r=[ri.pose.bones[f'fly_{side}_1_01'].head.z for side in 'LR']
            assert max(l,r)>240 and min(l,r)<140,(k,l,r)
            values.append(int(l>r))
        assert values[2]==v==values[0]^values[1]
        print('RIG',s.frame_current,values,flush=True)
    return belts

