import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *
def sky():
    m=Material('Heaven',False,True,sky=True)
    n=m.expr("Daylight and orbital projection",code('transit')+'\n'+code('sky'),dict(**m.ins('Cam'),
        Backdrop=m.texture('Dawn','Surface/T_Evening','LINEAR_COLOR'),Brightness=m.scalar('SkyBrightness',1.),
        Transit=m.scalar('Transit',0),SkyTime=m.scalar('SkyTime',0),
        GoldSun=m.vector('GoldSun',(1,0,.2)),JadeSun=m.vector('JadeSun',(1,.15,.31)),
        CinnabarSun=m.vector('CinnabarSun',(1,-.13,.25))))
    m.outlet(n,'EMISSIVE_COLOR')
    m.done()
def ground():
    m=Material('Plain')
    n=m.expr('Loess plain',code('earth'),dict(**m.ins('P'),Soil=m.texture('SoilMap','Surface/T_Soil_D'),Loess=m.texture('LoessMap','Surface/T_Loess_D')))
    m.outlet(n,'BASE_COLOR')
    m.constant(.962,'ROUGHNESS')
    m.constant(.074,'SPECULAR')
    uv=m.expr('5m', 'return P.xy/528.;',m.ins('P'),2,x=-1620,y=530)
    m.outlet(m.sample('Soil','N',uv)[0],'NORMAL','RGB')
    m.done()
def field():
    m=Material('Legions',True,True)
    outside=m.expr('Border continuity',code('earth'),dict(**m.ins('P'),Soil=m.texture('SoilMap','Surface/T_Soil_D'),Loess=m.texture('LoessMap','Surface/T_Loess_D')),x=-960,y=710)
    n=m.expr("30 million | distant formations",code('field'),dict(**m.ins('P','Eye'),**m.dynamic(),Apron=outside,Sweep=m.scalar('Sweep',10000),Soil=m.texture('SoilMap','Surface/T_Soil_D')),extra=dict(Glow=3))
    m.outlet(n,'BASE_COLOR')
    m.outlet(n,'EMISSIVE_COLOR','Glow')
    m.constant(.89,'ROUGHNESS')
    m.constant(.003,'SPECULAR')
    uv=m.expr('Ground normals','return P.xy/528.;',m.ins('P'),2,x=-1600,y=530)
    m.outlet(m.sample('Soil','N',uv)[0],'NORMAL','RGB')
    m.done()
if __name__=='__main__':sky();ground();field()
