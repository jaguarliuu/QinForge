"""Fetch CC0 material sources from Poly Haven with checksum validation."""
from pathlib import Path
import os,sys,requests,hashlib,json,concurrent.futures
root=Path(os.environ.get('QIN_BULK','D:/QinForge'))/'Art/Library'
root.mkdir(exist_ok=True,parents=True)
api='https://api.polyhaven.com/'
headers={'User-Agent':'QinArrayProduction/1.0'}
def fetch(url):
    for attempt in range(3):
        try:
            r=requests.get(url,headers=headers,timeout=90)
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if attempt==2:raise
def item(k):
    name,qual=k.split(':')
    r=json.loads(fetch(api+'files/'+name))
    files={}
    if 'hdri' in r:files['Sky']=r['hdri'][qual]['hdr']
    else:
        for key in ['Diffuse','nor_dx','arm']:
            if key in r:files[key]=r[key][qual]['jpg']
    asset=root/name
    asset.mkdir(exist_ok=True)
    for key,f in files.items():
        out=asset/f['url'].split('/')[-1]
        buf=out.read_bytes() if out.is_file() else b''
        if hashlib.md5(buf).hexdigest()!=f['md5']:
            buf=fetch(f['url'])
            assert len(buf)==f['size'] and hashlib.md5(buf).hexdigest()==f['md5'],out
            out.write_bytes(buf)
        print('verified',out.name,flush=True)
    info=json.loads(fetch(api+'info/'+name))
    (asset/(qual+'.json')).write_text(json.dumps(dict(source='https://polyhaven.com/a/'+name,license='CC0',authors=info['authors'],files=files),indent=2),encoding='utf8')
if __name__=='__main__':
    jobs=sys.argv[1:] or ['kloppenheim_06_puresky:2k','qwantani_sunset_puresky:2k','wasteland_clouds_puresky:2k','old_sandstone_02:2k','aerial_sand:2k','rock_face_03:2k','dirt_floor:2k','clay_plaster:2k','rough_wood:2k','quatrefoil_jacquard_fabric:2k','rusty_metal_03:2k']
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(item,jobs))
