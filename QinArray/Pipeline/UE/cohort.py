import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *

m=Material("Ranks",True,True,inst=True)
defs=dict(**m.ins('P','UV','UV2','Eye'),**m.dynamic(),Sweep=m.scalar('Sweep',10000.))
n=m.expr('Synchronized staff and wind',code('cohort')+'\n'+code('wave'),defs,3,y=640)
m.outlet(n,'WORLD_POSITION_OFFSET')
base=m.expr('Regimental colours',code('cohort')+'\n'+code('rank'),dict(**defs,**m.ins('VC')),3,extra=dict(Glow=3),y=-240)
m.outlet(base,'BASE_COLOR')
m.outlet(base,'EMISSIVE_COLOR','Glow')
m.constant(.72,'ROUGHNESS')
m.constant(.28,'SPECULAR')
m.done()
