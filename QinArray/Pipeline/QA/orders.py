"""Exercise two unseen outputs from the emitted website arguments in the actual renderer.
The package is run off-screen, with fixed 24 Hz cadence. No simulated OS input.
"""
import argparse,json,subprocess
from pathlib import Path
from player import launch,require
from optical import inspect,still

def main(exe,folder,site):
    folder.mkdir(parents=True)
    source=(site/'order-reader.js').resolve(strict=True)
    args=subprocess.check_output(['node','-e',
        "require(process.argv[1]);console.log(JSON.stringify([false,true].map(x=>TSOrder.argumentsFor({op:12,a:73,b:167},x))))",
        str(source)],encoding='utf8')
    packets=json.loads(args)
    expected=['-QinPlay','-QinRiver','-QinEdict','-QinOp=4','-QinA=73','-QinB=167']
    require(packets==[expected,expected+['-QinReverse']],'website calculation parameters')
    results=[]
    for inv,extra in enumerate(packets):
        name='probe'+str(inv)
        # Movie mode makes the Play pathway deterministic and exits after the last frame.
        launch(exe.resolve(strict=True),folder,name,1920,1080,[*extra,'-QinMovie','-QinWarm=192',
             '-QinStills=1442+1820','-benchmark','-fps=24'])
        for tag,n in [('fractal',1442),('answer',1820)]:
            path=folder/'Preview'/f'{name}_{n}.png'
            r=inspect(still(path),tag)
            require(r['word']==((73^inv)^167),r)
            results.append(dict(file=path.name,a=73,b=167,op='XOR',flip=bool(inv),**r))
            print('PASS',r,flush=True)
    (folder/'probe.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exe',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--site',type=Path,default=Path(__file__).resolve().parents[1]/'Delivery/Site')
    args=p.parse_args()
    main(args.exe,args.output.resolve(),args.site)

