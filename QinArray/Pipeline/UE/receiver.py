"""The dial is labelled by bit significance. +Y is camera left as seen from the east."""
import unreal as u,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *
from nodes import *
from foundry import cast
from levels import prepare,mesh,finish

m=Material('FoundMetal')
c=m.expr('Traces beneath the lacquer',"""
float3 p=P*.01;
float2 uv=float2(p.y,p.z);
float3 flake=Albedo.Sample(AlbedoSampler,uv*.41).rgb;
float2 water=Albedo.Sample(AlbedoSampler,uv*float2(.126,.056)+.031*flake.zy).rg;
float2 valley=Albedo.Sample(AlbedoSampler,uv*.043+water*.257).rg;
float stain=smoothstep(.077,.36,.46*water.r+.45*valley.g+.46*flake.r);
float oxide=saturate((.3+stain)*.66);
Rough=saturate(.428+.33*oxide);
Metal=.932-.614*oxide;
float3 c=VC*(.41+3.16*flake.g)*(.51+water.x*1.34);
return lerp(c,float3(.023,.098,.084)*(.52+flake.y),smoothstep(.34,.97,oxide)*.74);
""",dict(**m.ins('P','VC'),Albedo=m.texture('OxideMap','Surface/T_Bronze_D')),extra=dict(Rough=1,Metal=1))
m.outlet(c,'BASE_COLOR')
m.outlet(c,'METALLIC','Metal')
m.outlet(c,'ROUGHNESS','Rough')
m.done()

m=Material('Enamel')
c=m.expr('Fired black and ivory glaze','return VC * (.654 + .291*Albedo.r);',dict(**m.ins('VC'),Albedo=m.sample('Limestone')))
m.outlet(c,'BASE_COLOR')
m.constant(.576,'ROUGHNESS')
m.constant(.027,'SPECULAR')
m.done()
for k in ['ReturnDial','Tally']:cast('SM_'+k)
prepare(['DIAL'])
src=json.loads((exchange/'SM_ReturnDial.json').read_text(encoding='utf8'))['location']
mesh('DIAL / Return','Geometry/SM_ReturnDial',tuple(j*100. for j in src))
ang=math.atan(.338)
for bit in range(8):
    shift=(math.cos(ang)*1.974,(bit-3.5)*2.86,math.sin(ang)*1.974)
    key='TSReturn'+str(bit)
    a=mesh('DIAL / Bit '+str(bit),'Geometry/SM_Tally',tuple((k+j)*100. for k,j in zip(src,shift)),tag=key)
    a.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    a.set_actor_rotation(u.Rotator(roll=0,pitch=math.degrees(ang),yaw=0),False)
    print('QIN_TALLY',key,a.get_actor_location(),a.get_actor_rotation())
finish()
