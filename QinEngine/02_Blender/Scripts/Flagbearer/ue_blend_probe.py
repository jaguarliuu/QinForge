import unreal as u
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
out=[]
for name in ['BlendSpaceController','BlendSpaceFactory1D','BlendSpace1DFactory','BlendSpaceFactoryNew','BlendSpaceFactory','BlendParameter','BlendSpace1D','AnimationBlueprintLibrary','BlendSpaceLibrary']:
    cls=getattr(u,name,None)
    if not cls: continue
    out.append(name+'\n'+str(cls.__doc__)[:1490])
    for k in dir(cls):
        if 'controller' in k or 'axis' in k or 'sample' in k or 'blend_space' in k or 'set_skeleton' in k:
            out.append(k+str(getattr(cls,k).__doc__)[:400])
(base/'_work'/'blendmethods.txt').write_text('\n'.join(out))
print('QIN_PROBE', [k for k in dir(u) if 'BlendSpace' in k])
