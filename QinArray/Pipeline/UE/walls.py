import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *

from workmaterials import surface,wall,stone
surface('Earthwall','Wall',.127,0.,.94,.633,wall)
surface('Brick','Limestone',.25,0.,.78,.54,stone)
surface('Timber','Wood',.52,.0,.62,.99,'color*=.73+.36*soiling;')
