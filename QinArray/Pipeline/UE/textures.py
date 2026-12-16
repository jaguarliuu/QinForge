import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

tc=u.TextureCompressionSettings
T={'Soil':'dirt_floor','Limestone':'old_sandstone_02','Wall':'clay_plaster','Rock':'rock_face_03','Wood':'rough_wood','Bronze':'rusty_metal_03','Silk':'quatrefoil_jacquard_fabric','Loess':'aerial_sand'}
for short,src in T.items():
    meta=json.loads((library/src/'2k.json').read_text())
    for k,fmt in [('Diffuse','D'),('nor_dx','N'),('arm','A')]:
        if k not in meta['files']:continue
        path=library/src/meta['files'][k]['url'].split('/')[-1]
        name='T_'+short+'_'+fmt
        if els.does_asset_exist(base+'/Surface/'+name):continue
        t=task(path,'Surface',name)
        prop(t,srgb=fmt=='D',compression_settings=dict(D=tc.TC_DEFAULT,N=tc.TC_NORMALMAP,A=tc.TC_MASKS)[fmt])
        save(t)
name='T_Evening'
if not els.does_asset_exist(base+'/Surface/'+name):
    t=task(library/'kloppenheim_06_puresky'/'kloppenheim_06_puresky_8k.hdr','Surface',name)
    print('QIN_SKY',t,t.get_class().get_name())
    assert isinstance(t,u.TextureCube)
    prop(t,srgb=False,compression_settings=tc.TC_HDR_COMPRESSED,max_texture_size=2048)
    save(t)
print('QIN_SURFACES',len(els.list_assets(base+'/Surface')))
