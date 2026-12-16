"""Offscreen tests of our Windows build. No desktop input and no microphone access."""
from pathlib import Path
from datetime import datetime
import argparse,os,subprocess,sys

qa=Path(__file__).resolve().parent
def require(active,why):
    if not active:raise RuntimeError(why)
def launch(exe,root,name,width,height,options,sound=False):
    folder=exe.parent
    for d in ['Logs','User','Measurements','Preview']:(root/d).mkdir(parents=True,exist_ok=True)
    log=root/'Logs'/(name+'.log')
    args=[str(exe),*options,'-QinRun='+name,'-QinStorage='+root.as_posix(),
          '-RenderOffscreen','-NoSplash','-unattended','-NoVSync','-NoLiveCoding','-windowed',
          f'-ResX={width}',f'-ResY={height}','-UserDir='+(root/'User').as_posix(),'-abslog='+log.as_posix()]
    if not sound:args+=['-nosound']
    print('Run',name,root,width,height,flush=True)
    subprocess.run(args,cwd=folder,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
    return log
def trials(file,n):
    lines=file.read_text(encoding='utf-8-sig').splitlines()
    require(lines[0]=='result\tframe\ttest' and len(lines)==n+2 and lines[-1]==f'checks={n} failures=0'
            and all(x.startswith('OK\t') for x in lines[1:-1]),file)
    print(file.name,lines[-1],flush=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe',type=Path,help='Win64 packaged QinArray.exe')
    parser.add_argument('suite',nargs='?',choices=['trial','order','sound','show','profile','all'],default='trial')
    parser.add_argument('--bulk',type=Path,default=Path(os.environ.get('QIN_BULK','D:/QinForge')))
    parser.add_argument('--output',type=Path,help='Fresh directory for this suite')
    parser.add_argument('--samples',type=int,default=840,choices=None)
    args=parser.parse_args()
    exe=args.exe.resolve(strict=True)
    require(120<=args.samples<=12000,'--samples must be 120 to 12000')
    require(exe.name.lower()=='qinarray.exe','Expected the bootstrap executable')
    bulk=args.bulk.resolve()
    root=args.output.resolve() if args.output else bulk/'QA'/datetime.now().strftime('qa_%Y%m%d_%H%M%S_%f')
    root.mkdir(parents=True)
    measurements=root/'Measurements'
    if args.suite in ('trial','show','all'):
        launch(exe,root,'run',1600,900,['-QinTrial','-QinWarm=240','-benchmark','-fps=24'])
        trials(measurements/'run.tsv',696)
        require(len(list((root/'Readings').glob('*.csv')))==12,'Twelve trials expected')
        subprocess.run([sys.executable,str(qa/'readings.py'),str(root/'Readings')],check=True)
    if args.suite in ('order','show','all'):
        launch(exe,root,'order',1600,900,['-QinEdictTest','-QinWarm=210','-benchmark','-fps=24'])
        trials(measurements/'order.tsv',125)
        require(len(list((root/'Preview').glob('order_*.png')))==30,'30 live-order screenshots expected')
        require((root/'Preview/order_00_answer.png').is_file(),'Missing 1 + 0 board')
    if args.suite in ('sound','show','all'):
        for title,extra,options in [('mix',[],[]),('mixStars',['-QinStars'],['--stars']),('mixRiver',['-QinRiver'],['--river']),('mixOrder',['-QinRiver','-QinEdict'],['--river'])]:
            launch(exe,root,title,1152,648,['-QinListen','-DeterministicAudio','-UseFixedTimeStep','-fps=30',*extra],True)
            trials(measurements/(title+'.tsv'),5)
            subprocess.run([sys.executable,str(qa/'audio.py'),title,*options],
                env=dict(os.environ,QIN_TEST_DIR=str(measurements),QIN_BULK=str(bulk)),check=True)
    if args.suite in ('profile','all'):
        for title,w,capped in [('checkHD',1920,False),('checkUHD',3840,False),('checkCap',3840,True)]:
            launch(exe,root,title,w,w*9//16,['-QinPerf','-QinWarm=245',f'-QinSamples={args.samples}','-QinProof',
                   *(['-QinCap=60','-DeterministicAudio']if capped else [])],capped)
        subprocess.run([sys.executable,str(qa/'performance.py'),str(measurements),'check'],check=True)
    print('PASS',args.suite,root)
if __name__=='__main__':main()
