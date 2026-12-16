"""Nine synchronized 4 s animations along the hand-signal axis for UE."""
destination=EXP/'Commands';destination.mkdir(exist_ok=True,parents=True)
baseAction=rig.animation_data.action
s.frame_end=121
clips=[]
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
bpy.context.view_layer.objects.active=rig
for sampleID in range(-4,5):
    name='AN_SOL_001_'+('Black' if sampleID<0 else 'Ivory' if sampleID>0 else 'Ready')+('_'+str(abs(sampleID)) if sampleID else '')
    s.frame_set(1)
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis=M.Identity(4)
    for f in range(1,122,2):action(f,sampleID/4)
    motion=rig.animation_data.action;motion.name=name;motion.use_fake_user=True
    motion['command_axis']=sampleID/4
    assert int(motion.frame_range[1])==121
    if mode=='commands':
        bpy.ops.export_scene.fbx(filepath=str(destination/(name+'.fbx')),use_selection=True,object_types={'ARMATURE'},
            add_leaf_bones=False,use_armature_deform_only=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',
            axis_forward='-Y',axis_up='Z',bake_anim=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,
            bake_anim_step=1,bake_anim_simplify_factor=0)
    track=[]
    for f in [1,31,51,78,121]:
        s.frame_set(f)
        track.append([float(rig.pose.bones['fly_'+side+'_1_01'].head.z) for side in ('L','R')])
    assert max(abs(a-b) for a,b in zip(track[0],track[-1]))<.001,(name,track[0],track[-1])
    clips.append(dict(name=name,axis=sampleID/4.,upper_corner_z_cm=track))
    print('SAMPLE',name,track[0])
rig.animation_data.action=baseAction
s.frame_end=240;s.frame_set(1)
if mode=='commands':
    (destination/'samples.json').write_text(json.dumps(dict(fps=30,frames=[1,31,51,78,121],clips=clips),indent=2))

