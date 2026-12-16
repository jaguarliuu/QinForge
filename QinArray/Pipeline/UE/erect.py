import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *

from levels import prepare,mesh,finish,actors
from foundry import cast
group=os.environ.get('QIN_BUILD','FORT')
names=os.environ.get('QIN_PARTS','Ramparts,Observatory,Signposts').split(',')
def pack():
    for name in names:
        if os.environ.get('QIN_REFRESH','1')=='1' or not els.does_asset_exist(base+'/Geometry/SM_'+name):
            cast('SM_'+name)
    prepare([group]+(['BOX'] if group=='FORT' else []))
    for name in names:
        record=json.loads((exchange/('SM_'+name+'.json')).read_text(encoding='utf8'))
        pos=[v*100 for v in record['location']]
        movable=name=='Audience' or any(k in record['slots'] for k in ['Standard','Hem','Royal','Brocade','Hair','Tassel','Ember','Plume','Mote'])
        a=mesh(group+' / '+name,'Geometry/SM_'+name,pos,shadow=(name not in ['MorningDust','Dustfall','Fire']),tag='TSWind' if movable else None)
        shape=a.static_mesh_component
        if name.startswith('Orbit'):
            shape.set_mobility(u.ComponentMobility.MOVABLE)
            prop(a,tags=[u.Name('TS'+name)])
        if name=='Instrument':a.set_actor_rotation(u.Rotator(roll=0,pitch=0,yaw=23.9),False)
        print('QIN_PLACED',name,shape.get_num_materials(),[shape.get_material(i).get_name() if shape.get_material(i)else 'NONE' for i in range(shape.get_num_materials())])
    finish()
pack()
