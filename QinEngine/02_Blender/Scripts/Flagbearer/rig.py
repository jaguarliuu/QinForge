# Self-contained FK rig. The local rotations below also evaluate without scripts.
group('09 • Armature')
armdata=bpy.data.armatures.new('Qin | Signalman')
rig=link(bpy.data.objects.new('Armature',armdata))
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
armdata.display_type='STICK';rig.show_in_front=False
bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,parent=None):
    eb=armdata.edit_bones.new(n);eb.head=a;eb.tail=b
    if parent:eb.parent=armdata.edit_bones[parent]
    eb.use_connect=False
bone('root',(0,0,0),(0,0,13))
bone('pelvis',(0,0,92),(0,0,105),'root')
bone('spine',(0,0,105),(0,0,124),'pelvis')
bone('chest',(0,0,124),(0,0,144),'spine')
bone('neck',(0,0,144),(0,-.86,155),'chest')
bone('head',(0,-.86,155),(0,-1,174),'neck')
for d,side in sides:
    for nm,h in [('eye_',0),('lidTop_',.54),('lidBase_',-.46)]:
        origin=V((d*3.14,-10.35,163.25+h))
        bone(nm+side,origin,origin-1.63*Y,'head')
    A,B,W,O=armcoords(d)
    H,_=FLAG[side]
    bone('clavicle_'+side,(3*d,.32,143),A,'chest')
    bone('upperarm_'+side,A,B,'clavicle_'+side)
    bone('pad_'+side,A,A+V((10*d,0,-2)),'clavicle_'+side)
    bone('forearm_'+side,B,W,'upperarm_'+side)
    bone('hand_'+side,W,W+O@V((0,-10,0)),'forearm_'+side)
    bone('flag_'+side,H,H+O@Z*101,'hand_'+side)
    for k in (0,1):
        p=H+O@V((PIVOT,0,LO if not k else HI))
        parent='flag_'+side
        for i in range(SEG):
            tail=p+(O@X)*(SPAN/SEG)
            n=tag(side,k,i);bone(n,p,tail,parent);parent=n;p=tail
    bone('thigh_'+side,lowerXY(d,92),lowerXY(d,50),'pelvis')
    bone('calf_'+side,lowerXY(d,50),lowerXY(d,9),'thigh_'+side)
    bone('foot_'+side,lowerXY(d,9),(14*d,-17,4),'calf_'+side)
    bone('skirt_'+side,(10*d,0,95),(12*d,-1,57),'pelvis')
bpy.ops.object.mode_set(mode='OBJECT')
for o in CHAR.all_objects:
    if o.type!='MESH':continue
    for g in o.vertex_groups:assert armdata.bones.get(g.name),(o.name,g.name)
    assert len(o.vertex_groups)>0,o.name
    o.parent=rig
    mod=o.modifiers.new('Signalman • deformation','ARMATURE');mod.object=rig
    mod.use_deform_preserve_volume=False
s.frame_start=1;s.frame_end=240
for f,text in [(1,'WAIT'),(11,'Look L'),(27,'Look R'),(45,'Raise black'),(70,'0  |  BLACK'),(93,'Change'),(127,'1  |  IVORY'),(159,'Change back'),(190,'0  |  BLACK'),(211,'Reset'),(240,'WAIT')]:s.timeline_markers.new(text,frame=f)
rest={b.name:b.matrix_local.to_quaternion() for b in armdata.bones}
# Rotations are applied in character space, converted to each bone's axes.
def setq(name,q,parent=Q(),key=True):
    pb=rig.pose.bones[name]
    q1=rest[name].inverted()@parent.inverted()@q@rest[name]
    q1.normalize()
    if pb.rotation_quaternion.dot(q1)<0:q1.negate()
    pb.rotation_quaternion=q1
    if key:pb.keyframe_insert('rotation_quaternion',frame=f,group=name)
def aimframe(v):
    v=v.normalized();x,z=frame(v)
    return matrix_cols(x,v,-z).to_quaternion()
def elev(f,start,end):
    return smooth((f-start)/(end-start))
def win(f,a,b,c,d):
    return elev(f,a,b)*(1-elev(f,c,d))
def action(f,signal=None):
    t=tau*(f-1)/239;loop=f-1
    b=win(f,44,69,92,112)+win(f,170,190,211,235)
    w=win(f,105,128,158,179)
    gaze=win(f,6,13,18,30)-win(f,18,30,34,43)
    if signal is not None:
        t=tau*(f-1)/120
        b=max(0.,-signal);w=max(0.,signal)
        gaze=.21*(win(f,11,22,25,40)-win(f,60,67,75,88))*(1-abs(signal))
    load=b-w
    setq('spine',qrot(Z,-2.55*load)@qrot(X,.56*sin(2*t)))
    setq('chest',qrot(X,.56*sin(2*t-.3)+1.28*(b+w))@qrot(Y,1.3*load))
    setq('neck',qrot(Z,8.6*gaze+1.7*load)@qrot(X,1.87*(abs(gaze))))
    setq('head',qrot(Z,13.5*gaze+1.4*load)@qrot(X,3.22*abs(gaze)-1.45*(w+b)+.44*cos(t*3)))
    for d,side in sides:
        blink=win(f,17,19,19.65,24)+win(f,97,99,99.7,105)+win(f,167,169,169.7,174)+win(f,223,225,225.83,230)
        focus=win(f,3,7,16,21)-win(f,18,22,33,39)
        if signal is not None:
            blink=win(f,49,51,51.6,56)
            focus=.44*(win(f,8,14,24,34)-win(f,57,63,73,87))*(1-abs(signal))
        setq('eye_'+side,qrot(Z,6.68*focus-d*.73)@qrot(X,3.8*abs(focus)-.85*load))
        for label,dz,dy in [('lidTop_',-.715,-.097),('lidBase_',.249,-.051)]:
            pb=rig.pose.bones[label+side]
            pb.location=rest[pb.name].inverted()@V((0,dy*blink,dz*blink))
            pb.keyframe_insert('location',frame=f,group=pb.name)
        amt=b if d==1 else w
        A,B,W,O=armcoords(d,amt);A0,B0,W0,O0=armcoords(d,0)
        swing=aimframe(B-A)@aimframe(B0-A0).inverted()
        bend=aimframe(W-B)@aimframe(W0-B0).inverted()
        hand=O@O0.inverted()
        setq('upperarm_'+side,swing)
        setq('forearm_'+side,bend,swing)
        setq('hand_'+side,hand,bend)
        setq('pad_'+side,swing)
        setq('clavicle_'+side,qrot(Y,-d*4.62*amt)@qrot(Z,-2.4*d*amt))
        setq('skirt_'+side,qrot(X,.48*sin(t*3+d*.3)))
        for k in (0,1):
            last=Q()
            for i in range(SEG):
                u=(i+.5)/SEG
                delay=u*5+(.6 if k==0 else 0)
                time=f-delay
                at=win(time,44,69,92,112)+win(time,170,190,211,235) if d==1 else win(time,105,128,158,179)
                phase=1.58*tau*u-6*t+.53*k+.22*d
                if signal is not None:
                    at=amt
                    phase=1.58*tau*u-4*t+.53*k+.22*d
                wave=sin(phase)*19+sin(phase*1.5+t*2)*7.4
                yaw=lerp(-86+4.5*cos(t*3+u),-14,at)+wave*(.49+.51*at)
                sag=lerp(-14+2*cos(u*4),7.8+u*16.7,at)+6.5*sin(phase+.14)
                ripple=8.5*sin(phase-.3)*(u+.12)
                delta=O0@qrot(Z,yaw)@qrot(Y,sag)@qrot(X,ripple)@O0.inverted()
                setq(tag(side,k,i),delta,last);last=delta
for f in list(range(1,240,2))+[240]:action(f)
rig.animation_data.action.name='AN_SOL_001_Signals'
rig.animation_data.action.use_fake_user=True
s.frame_set(1)
rig['performance']='1 WAIT | 70 BLACK=0 | 127 WHITE=1 | 190 BLACK=0 | 240 WAIT'
rig['unit']='centimeters'
rig['reference']='C04 / CH_SOL_001'
print('RIG',len(rig.data.bones),'bones',len(CHAR.all_objects),'parts')
if mode in ('commands','final'):include('commands')

