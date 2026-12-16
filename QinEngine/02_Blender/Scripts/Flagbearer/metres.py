"""Convert Blender GLB centimetre coordinates to metres without scaling the root bone.
Only accepts the uncompressed, non-sparse rig from runtime.py. glTF matrices are column-major.
"""
from pathlib import Path
import struct,json
def convert(path):
    raw=bytearray(path.read_bytes())
    sig,version,size,jl,jtype=struct.unpack_from("<4sIII4s",raw)
    assert sig==b'glTF' and version==2 and size==len(raw) and jtype==b'JSON'
    start=20+jl
    data=json.loads(raw[20:start])
    assert struct.unpack_from('<4s',raw,start+4)[0]==b'BIN\x00'
    used=set()
    def scale(index,mat=False):
        if index in used:return
        used.add(index)
        a=data['accessors'][index];v=data['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and 'sparse' not in a and a['type']==('MAT4' if mat else 'VEC3')
        pos=start+8+v.get('byteOffset',0)+a.get('byteOffset',0)+(48 if mat else 0)
        stride=v.get('byteStride',64 if mat else 12)
        for i in range(a['count']):
            off=pos+stride*i
            values=struct.unpack_from('<fff',raw,off)
            struct.pack_into('<fff',raw,off,*(v*.01 for v in values))
        for k in ['min','max']:
            if k in a:
                assert not mat
                a[k]=[v*.01 for v in a[k]]
    height=max(data['accessors'][p['attributes']['POSITION']]['max'][1] for p in data['meshes'][0]['primitives'])
    if height<3: return
    assert 180<height<190
    for mesh in data['meshes']:
        for p in mesh['primitives']:
            scale(p['attributes']['POSITION'])
            assert not p.get('targets')
    for skin in data['skins']:scale(skin['inverseBindMatrices'],True)
    for act in data['animations']:
        for ch in act['channels']:
            if ch['target']['path']=='translation':scale(act['samplers'][ch['sampler']]['output'])
    for node in data['nodes']:
        if 'translation' in node:node['translation']=[v*.01 for v in node['translation']]
        if 'matrix' in node:node['matrix'][12:15]=[v*.01 for v in node['matrix'][12:15]]
    # Put the skinned object at the scene root: its deformation uses joint transforms.
    scene=data['scenes'][data.get('scene',0)]
    for i in list(scene['nodes']):
        parent=data['nodes'][i]
        if parent['name']!='Armature':continue
        assert not set(parent).intersection(['matrix','translation','rotation','scale'])
        for j in list(parent['children']):
            if 'skin' in data['nodes'][j]:
                parent['children'].remove(j);scene['nodes'].append(j)
    for material in data['materials']:
        material['occlusionTexture']={'index':material['pbrMetallicRoughness']['metallicRoughnessTexture']['index']}
    chunk=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode('utf8')
    chunk+=b' '*((-len(chunk))%4)
    header=struct.pack('<4sIII4s',sig,version,len(raw)+len(chunk)-jl,len(chunk),jtype)
    tmp=path.with_suffix('.part')
    tmp.write_bytes(header+chunk+raw[start:])
    tmp.replace(path)
    print('glTF | %.4f metres including topknot | %d coordinate arrays converted.'%(height*.01,len(used)))
if __name__=='__main__':convert(Path(__file__).resolve().parents[3]/'03_Exports'/'CH_SOL_001'/'CH_SOL_001.glb')

