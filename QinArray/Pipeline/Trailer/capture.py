"""Capture the new camera tracks with the UE5 Development build."""
from pathlib import Path
import sys,subprocess,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'QA'))
from player import launch
exe=Path(sys.argv[1]).resolve(strict=True)
root=Path(sys.argv[2])
mode=sys.argv[3]
assert mode in ('survey','shoot','stars')
root.mkdir(parents=True)
frames=[0,120,240,360,456,552,648,756,888]
tags=[int(t) for a,b in zip(frames,frames[1:]) for t in (a+3,(a+b)//2,b-3)]
args=['-QinMovie','-QinNoText','-QinWarm=184','-benchmark']
if mode=='survey':
    log=launch(exe,root,'pre',1280,720,[*args,'-QinOverture','-fps=24','-QinEnd=887','-QinStills='+'+'.join(map(str,tags))])
    assert len(list((root/'Preview').glob('pre_*.png')))==len(tags)
    for i in range(2):
        subprocess.run(['ffmpeg','-v','error','-nostdin','-f','image2pipe','-c:v','png','-i','pipe:0','-vf','scale=416:234,tile=3x4','-frames:v','1','-q:v','2','-update','1',str(root/f'grid{i}.jpg')],input=b''.join((root/f'Preview/pre_{n:04d}.png').read_bytes() for n in tags[i*12:i*12+12]),check=True)
else:
    stop=888 if mode=='shoot' else 264
    size=stop*4*3840*2160*4
    assert shutil.disk_usage(root).free>size+(96<<30)
    log=launch(exe,root,mode,3840,2160,[*args,'-QinOverture' if mode=='shoot' else '-QinStars','-fps=96','-QinRaw','-QinSS=4',f'-QinEnd={stop-1}'])
    raw=root/f'Frames/{mode}.bgra'
    assert raw.stat().st_size==size
    assert f'saved={4*stop} ' in log.read_text(encoding='utf8',errors='replace')
    print('Camera negative verified',size,flush=True)
print('PASS',mode,root)
