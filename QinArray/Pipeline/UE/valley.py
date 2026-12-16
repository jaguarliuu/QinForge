import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *

m=Material('Cliffs',True)
apron=m.expr('Transitional apron',code('earth'),dict(**m.ins('P'),Soil=m.texture('SoilMap','Surface/T_Soil_D'),Loess=m.texture('Clouds','Surface/T_Loess_D')),x=-980,y=710)
n=m.expr('Folded strata and aerial perspective',code('cliff'),dict(**m.ins('P','VC','PN','Eye','Cam'),Apron=apron,Transit=m.scalar('Transit',0),
        GoldSun=m.vector('GoldSun',(1,0,.2)),JadeSun=m.vector('JadeSun',(1,.15,.31)),CinnabarSun=m.vector('CinnabarSun',(1,-.13,.25)),Rock=m.texture('RockColor','Surface/T_Rock_D'),Loess=m.texture('Clouds','Surface/T_Loess_D')),extra=dict(SoilBase=3))
m.outlet(n,'EMISSIVE_COLOR')
m.outlet(n,'BASE_COLOR','SoilBase')
m.constant(.962,'ROUGHNESS')
m.constant(.074,'SPECULAR')
m.done()
from foundry import cast
from levels import prepare,mesh,finish
if not els.does_asset_exist('/Game/Qin/Geometry/SM_Hinterland') or os.environ.get('QIN_REBASIN'):
    rock=cast('SM_Hinterland')
prepare(['RIDGE'])
mesh('RIDGE / East pass','Geometry/SM_Hinterland',(280000.,0.,0.),scale=(1,1,.44),shadow=False,tag="TSRidge")
finish()
