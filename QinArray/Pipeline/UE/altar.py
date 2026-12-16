import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *
from nodes import *
m=Material('Ember',False,True,mode=u.BlendMode.BLEND_ADDITIVE)
defs=dict(**m.ins('P','UV','UV2','VC','Eye'),Lava=m.texture('Ashes','Surface/T_Rock_D'),Wind=m.scalar('Wind',0.))
n=m.expr('Turbulent updraft','''
float tick=Wind*1.53+VC.b*54.;
float v=UV.y;
float2 uv=UV*float2(1.34,.93)+float2(VC.b*6.2,-tick*.57);
float3 grain=Lava.Sample(LavaSampler,uv+VC.b).rgb;
float3 mash=Lava.Sample(LavaSampler,uv*2.1+float2(.32,-tick*.12)+.41*grain.rg).rgb;
float a=UV.x-.5+v*(.11*sin(tick*6.+10.*v)+.17*sin(v*7.+tick*3.));
float turb=.42*grain.r+.25*mash.g;
float pressure=1.-abs(a)*2.13-.81*v-.56*v*v+.115*sin(tick*9.31)+turb;
float f=smoothstep(.05,.95,pressure)*smoothstep(.0,.14,v)*(1.-smoothstep(.68,.985,v))*smoothstep(.0,.1,min(UV.x,1.-UV.x));
Alpha=f*.86;
return lerp(float3(6.83,.64,.035),float3(14.,6.1,.78),pow(max(0.,f),2.6))*lerp(.92,1.21,grain.b);
''',defs,extra=dict(Alpha=1))
m.outlet(n,'EMISSIVE_COLOR');m.outlet(n,'OPACITY','Alpha')
m.done()
m=Material('Cinder',False,False)
n=m.expr('Burnt charcoal','''
float t=Wind*4.4+P.x*.32+P.y*.124;
return float3(2.5,.26,.02)*(.34+.66*(.5+.5*sin(t)))*saturate(VC.r*8.);
''',dict(**m.ins('VC','P'),Wind=m.scalar('Wind',0.)))
m.outlet(n,'EMISSIVE_COLOR')
m.done()

