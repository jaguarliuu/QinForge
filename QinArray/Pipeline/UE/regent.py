import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *

from workmaterials import surface
motion='''
float3 delta=float3(MoveXY,MoveZA.x);
float3 arc=float3(MoveZA.y,ArcYZ);
float3 drift=delta*Order+arc*(4.*Order*(1.-Order));
float t=Wind*1.74+.027*P.y;
if(abs(UV2.x-1.)<.01){
    float w=UV2.y*UV2.y;
    float ripple=t+P.z*.042+P.x*.048;
    drift.x+=.89*w*sin(ripple);
    drift.y+=w*(1.18*sin(t)+.53*cos(ripple));
    drift.z+=.68*w*(.5+.5*sin(ripple));
}
if(abs(UV2.x-5.)<.01){
    float k=UV2.y;
    float theta=.029*sin(3.22*Wind+P.y*.077)+.042*sin(2.28*Wind)+.054*Order;
    drift.xy+=float2(-.35,.92)*(28.4*k*theta);
    drift.z+=14.2*k*theta*theta;
}
return drift;'''
surface('Royal','Silk',2.05,.03,.72,.69,'''
float thread=.5+.5*cos(UV.y*1322.+1.7*sin(UV.x*214.));
color*=.7+.16*thread+.39*Mask.r;
color=pow(color,1.11);
''',True,motion)
surface('Filament','Bronze',4.1,.73,.432,1.19,'color*=.91+.27*wear;',True,motion)
