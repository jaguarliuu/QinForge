import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *
from workmaterials import surface
ripple="""
float wind=.041*P.z+.052*P.x+.023*P.y+UV2.x+1.82*Wind;
float amount=saturate(UV2.y);
return amount*float3(.89*sin(wind),1.19*cos(wind*.93+1.)+.37*sin(wind*1.73),.36+.53*sin(wind+.5));"""
surface('Damask','Silk',2.06,.02,.735,.862,'color*=.71+.3*Mask.r;',True,ripple)

