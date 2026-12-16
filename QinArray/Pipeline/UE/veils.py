import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *

m=Material('Plume',False,True,mode=u.BlendMode.BLEND_TRANSLUCENT)
defs=dict(**m.ins('P','UV','UV2','VC','Eye','Cam'),Dust=m.texture('Fine','Surface/T_Loess_D'),Rock=m.texture('Grain','Surface/T_Rock_D'),Wind=m.scalar('Wind',0.))
n=m.expr('Wind-lifted loess',code('plume'),defs,extra=dict(Alpha=1))
m.outlet(n,'EMISSIVE_COLOR')
f=m.node(u.MaterialExpressionDepthFade,x=-285,y=355,fade_distance_default=456.)
m.connect((n,'Alpha'),f,'Opacity')
m.outlet(f,'OPACITY')
m.done()
m=Material('Mote',False,True,mode=u.BlendMode.BLEND_TRANSLUCENT)
w=m.expr('Air currents','''
float t=Wind*UV2.y+UV2.x*26.;
return float3(43.*sin(.34*t),91.*sin(.53*t)+21.*sin(t),26.*sin(1.87*t)+11.*cos(.72*t));
''',dict(**m.ins('UV2'),Wind=m.scalar('Wind',0.)),3,y=640)
m.outlet(w,'WORLD_POSITION_OFFSET')
n=m.expr('Glint','''
float2 d=UV*2.-1.;
float t=Wind*UV2.y+UV2.x*26.;
float r=distance(P,Eye);
Alpha=.54*saturate(1.-dot(d,d))*smoothstep(100.,310.,r)*(1.-smoothstep(1050.,2350.,r))*(.57+.42*sin(t*1.72));
return float3(3.2,2.27,1.3)*(.49+.51*sin(2.*t));
''',dict(**m.ins('UV','P','Eye','UV2'),Wind=m.scalar('Wind',0.)),extra=dict(Alpha=1))
m.outlet(n,'EMISSIVE_COLOR')
m.outlet(n,'OPACITY','Alpha')
m.done()
