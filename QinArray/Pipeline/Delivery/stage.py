"""Collect offline exhibits and QA records without replacing any live user program.
Run against the original lab or the verified snapshots from the delivery.
"""
import argparse,base64,csv,gzip,hashlib,json,os,re,shutil,struct,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
project=here.parents[1]
sys.path.insert(0,str(here.parent/'QA'))
from readings import check
def require(test,why):
    if not test:raise RuntimeError(why)
def digest(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def copy(file,to):
    require(file.is_file(),file)
    if to.exists():
        require(to.is_file() and digest(file)==digest(to),'Existing different file. Use a separate stage: '+str(to))
    else:
        to.parent.mkdir(parents=True,exist_ok=True)
        with file.open('rb') as a,to.open('xb') as b:shutil.copyfileobj(a,b,4<<20)
        require(to.stat().st_size==file.stat().st_size,to)
def put(to,text):
    to.parent.mkdir(parents=True,exist_ok=True)
    if to.exists():
        require(to.read_text(encoding='utf8')==text,'Existing output differs: '+str(to))
    else:to.write_text(text,encoding='utf8',newline='\n')
def png(path,w=3840,h=2160):
    with path.open('rb') as f:
        require(f.read(8)==b'\x89PNG\r\n\x1a\n',path)
        f.seek(16);require(struct.unpack('>II',f.read(8))==(w,h),path)
def dump(z):return json.dumps(z,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def recordings(evidence,proof,work,witness,profile):
    require((proof/'Measurements/run.tsv').read_text(encoding='utf8').strip().endswith('checks=696 failures=0'),'player QA')
    copy(proof/'Measurements/run.tsv',evidence/'Player/run.tsv')
    for name in ['start','hands','all','digits','cells','bitmap','station3','sunrise','twins','orbits','slot','study','program','keypad','inside','intervention','help','file','xor','handerror','handsum','handzero','handsline','not','handshift','plotter','close','loss','mirror']:
        f=proof/'Preview'/('run_'+name+'.png');png(f,1600,900)
        copy(f,evidence/'Player'/(name+'.png'))
    results=[]
    require((proof/'Measurements/order.tsv').read_text(encoding='utf8').strip().endswith('checks=125 failures=0'),'order QA')
    copy(proof/'Measurements/order.tsv',evidence/'Order/order.tsv')
    stills=sorted((proof/'Preview').glob('order_*.png'))
    require(len(stills)==30,'expected 30 live order stills')
    for f in stills:
        png(f,1600,900)
        copy(f,evidence/'Order'/f.name)
    for group in ['','Stars','River','Order']:
        stem='mix'+group
        log=proof/'Measurements'/(stem+'.tsv')
        require(log.read_text().strip().endswith('checks=5 failures=0'),log)
        for ext in ['.tsv','_audio.csv']:
            copy(proof/'Measurements'/(stem+ext),evidence/'Sound'/(stem+ext))
    for i in (0,1):
        title='Witness'+str(i)
        raw=next((witness/title/'Readings').glob('*.csv'))
        copy(raw,evidence/'Witness'/(title+'.csv'))
        report=witness/'Playbacks'/(title+'.json')
        data=json.loads(report.read_text())
        require(data['decoded']and data['frames']==1212 and data['result']==42+i and data['frameReading']==140,'witness')
        copy(report,evidence/'Witness'/(title+'.json'))
        f=witness/'Playbacks'/(title+'.mp4')
        require(f.stat().st_size==data['bytes'],f)
        copy(f,evidence/'Witness'/f.name)
        # Decode one original video frame as a fallback for browsers without H.264.
        out=evidence/'Witness'/(title+'.png')
        if not out.exists():
            subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-ss','5','-i',str(f),'-frames:v','1','-update','1',str(out)],check=True)
        png(out,1920,1080)
        results.append(('Witness',title+'.csv',raw))
    files=sorted((proof/'Readings').glob('test_*.csv'))
    require(len(files)==12,'expected 12 trials')
    for f in files:
        copy(f,evidence/'Readings'/f.name)
        results.append(('Readings',f.name,f))
    samples=[]
    for folder,name,path in results:
        text=path.read_text(encoding='utf-8-sig')
        rows=list(csv.DictReader(text.splitlines()))
        status=check(rows)
        samples.append(dict(path='Evidence/'+folder+'/'+name,csv=text))
        print(name,status,flush=True)
    put(evidence.parent/'Showcase/readings.js','window.TS_SAMPLES='+dump(samples)+'\n')
    copy(work/'Measurements/level.json',evidence/'level.json')
    bench=json.loads((profile/'Measurements/performance.json').read_text(encoding='utf8'))
    require(len(bench)==3 and all(v['n']==15120 for v in bench),'Expected complete 45,360-frame suite')
    copy(profile/'Measurements/performance.json',evidence/'performance.json')
    copy(profile/'Measurements/Performance.md',evidence.parent/'Guide/Performance.md')
    for n in ['checkHD','checkUHD','checkCap']:
        for ext in ['.csv','.txt']:copy(profile/'Measurements'/(n+ext),evidence/'Performance'/(n+ext))
        shot=profile/'Preview'/(n+'_viewport.png')
        copy(shot,evidence/'Performance'/shot.name)
    for log in ['inspect_reel','plates','MakeReel']:
        lines=(work/'Logs'/(log+'.log')).read_text(encoding='utf8',errors='ignore').splitlines()
        text='\n'.join(t.split(' D:\\')[0] for t in lines if re.match(r'^(?:QTF|Instances |DIAL |REEL |STILL |PACKED |PASS: )',t))
        require(text and 'C:\\' not in text,log)
        put(evidence/'Blender'/(log+'.txt'),text+'\n')
def stage(opt):
    base=opt.bulk.resolve(strict=True);work=base/'Work';art=base/'Art'
    ship=opt.ship.resolve() if opt.ship else base/'Release/TianShu'
    evidence=ship/'Evidence';display=ship/'Showcase'
    display.mkdir(parents=True,exist_ok=True)
    if opt.windows:
        for file in opt.windows.rglob('*'):
            if file.is_file() and not 'Saved' in file.parts:copy(file,ship/'Windows'/file.relative_to(opt.windows))
    require((ship/'Windows/QinArray.exe').is_file(),'Stage the packaged player first')
    for p in ['TS_Court.blend','TS_Court.qtf']:
        copy(art/'Blender'/p,ship/'Blender'/p)
    reel=gzip.compress((art/'Blender/TS_Court.qtf').read_bytes(),compresslevel=7,mtime=0)
    put(display/'reel.js',"window.TS_REEL='"+base64.b64encode(reel).decode('ascii')+"'\n")
    for p in [opt.core/'TianShuCLI.exe',project/'Pipeline/Art/retape.py',project/'Pipeline/QA/readings.py',here/'MakeReel.ps1',project/'Pipeline/QA/performance.py']:
        copy(p,ship/'Tools'/p.name)
    for folder in ['Content/Programs','Manual/Examples']:
        for f in sorted((project/folder).glob('*.qin')):copy(f,ship/'Examples'/f.name)
    for n in 'verify map experiment dispatch survey orbits banner hands edict console'.split():
        file=opt.core/(n+'.txt')
        copy(file,evidence/'Core'/file.name)
    files=list((art/'Portfolio').glob('Court_*.png'))
    require(len(files)==10,'portfolio size')
    for f in files:png(f);copy(f,ship/'Portfolio'/f.name)
    for f in files:
        thumb=work/'GuideThumbs'/f.name.replace('Court_','Strip_')
        png(thumb,480,270);copy(thumb,display/thumb.name)
    print('Copying six films',flush=True)
    for title,frame,log,flag,expected in [('River',768,'Jade',127,42),('TianShu',848,'Emerald',7,42),('Epoch',996,'Tourmaline',31,135)]:
        for suffix in ['1080p','UHD']:
            name=title+'_'+suffix
            result=work/'Measurements'/(name+'.json')
            info=json.loads(result.read_text())
            film=base/'Film'/(name+'.mp4')
            require(info['valid'] and info['bytes']==film.stat().st_size and info['frames_decoded']==24*info['duration'],film)
            require(max(abs(s[1]) for s in info['sync'])==0,film)
            copy(film,ship/'Film'/film.name)
            copy(result,evidence/'Film'/result.name)
        out=display/(title+'.png')
        if not out.exists():
            subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-ss',str((frame+.01)/24),'-i',str(film),'-frames:v','1','-update','1',str(out)],check=True)
        png(out)
        logtext=(work/'Logs'/(log+'.log')).read_text(encoding='utf8',errors='replace').splitlines()
        lines=[s[s.index('QIN_'):] for s in logtext if re.search('QIN_(CAPTURE|CUT|EPOCH|FILM_FLAG|FILM_BIT|RIVER|COMPLETE|TIMING) ',s)]
        require('QIN_COMPLETE checks=%d result=%d received=%d '%(flag,expected,expected)in lines[-1] and 'faults=0'in lines[-1],title)
        put(evidence/'Film'/(title+'.txt'),'\n'.join(lines)+'\n')
    print('Verifying records',flush=True)
    recordings(evidence,opt.trial,work,opt.witness,opt.profile)
    order=opt.order
    audit=json.loads((order/'Measurements/Order.json').read_text(encoding='utf8'))
    require(audit['operation']=='add' and audit['a']==audit['result']==audit['effective']==1 and audit['b']==0
            and not audit['flip'] and audit['text'] and 'checks=127' in audit['audit'],'order arithmetic')
    copy(order/'Measurements/Order.json',evidence/'Film/Order.json')
    for suffix in ['1080p','UHD']:
        name='River_'+suffix
        path=order/'Film'/(name+'.mp4')
        result=order/'Measurements'/(name+'.json')
        data=json.loads(result.read_text())
        require(data['valid'] and data['frames_decoded']==1920 and data['bytes']==path.stat().st_size and
                max(abs(s[1]) for s in data['sync'])==0,'Order media')
        copy(path,ship/'Film/Order'/path.name)
        copy(result,evidence/'Film/Order'/result.name)
    rows=(order/'Logs/River.log').read_text(encoding='utf-8-sig',errors='ignore').splitlines()
    text='\n'.join(s[s.index('QIN_'):] for s in rows if re.search('QIN_(CAPTURE|CUT|EDICT|RIVER|COMPLETE|TIMING) ',s))
    require('population=616 errors=0' in text and 'received=1 serial=1 faults=0 saved=7680 dial=1' in text,text)
    put(evidence/'Film/Order.txt',text+'\n')
    for suffix in ['1080p','UHD']:
        stem='TianShu_Trailer_'+suffix
        video=opt.trailer/(stem+'.mp4')
        record=opt.trailer/(stem+'.json')
        result=json.loads(record.read_text(encoding='utf8'))
        require(result['decoded']==1920 and result['status']=='PASS' and result['sha256']==digest(video) and
                len(result['sync'])==39 and all(s[1]==0 for s in result['sync']),stem)
        copy(video,ship/'Film'/video.name)
        copy(record,evidence/'Film'/record.name)
    copy(opt.trailer.parent/'EDL.json',evidence/'Film/Trailer_EDL.json')
    copy(project/'Pipeline/QA/optical.py',ship/'Tools/optical.py')
    readings=opt.trial/'Measurements/optical.json'
    audit=json.loads(readings.read_text(encoding='utf8'))
    require(audit['status']=='PASS' and audit['cells']==51956 and len(audit['reads'])==19 and
            all(r['mismatch']==0 for r in audit['reads']),readings)
    copy(readings,evidence/'Order/optical.json')
    probe=opt.probe
    rows=json.loads((probe/'probe.json').read_text(encoding='utf8'))
    require([v['word'] for v in rows]==[238,238,239,239] and all(v['mismatch']==0 for v in rows),rows)
    copy(probe/'probe.json',evidence/'Order/probe.json')
    for r in rows:
        pic=probe/'Preview'/r['file'];png(pic,1920,1080);copy(pic,evidence/'Order'/pic.name)
    if opt.export is not None:
        html=opt.export
        for stem in ['WebOne','WebTwo']:
            log=(html/(stem+'.log')).read_text(encoding='utf-8-sig',errors='ignore')
            lines=[t.strip() for t in log.splitlines() if re.match(r'^(?:QTF1 |PASS: |Full CPU )',t)]
            require(len(lines)==6 and sum(t.startswith('PASS:') for t in lines)==2,stem)
            put(evidence/'Blender'/(stem+'.txt'),'\n'.join(lines)+'\n')
        for t in ['TS_1_ADDI_0','TS_226_SUBI_173']:
            q=html/(t+'.qtf')
            log='WebOne' if 'ADDI' in t else 'WebTwo'
            require(digest(q).upper() in (evidence/'Blender'/(log+'.txt')).read_text(),q)
            copy(q,ship/'Blender/Tapes'/q.name)
        copy(html/'TS_1_ADDI_0.qin',ship/'Examples/TS_1_ADDI_0.qin')
        png(html/'One_C368.png',1920,1080)
        copy(html/'One_C368.png',evidence/'Blender/One_C368.png')
    copy(project/'Content/Qin/Fonts/LXGWWenKai-Regular.ttf',display/'LXGWWenKai-Regular.ttf')
    copy(project/'Content/Qin/Fonts/OFL.txt',ship/'Licenses/OFL.txt')
    origin=project.parent/'QinEngine/00_Documentation/CH_SOL_001'
    for file in ['credits.json','LICENSE.ASSETS.md','MPFB-LICENSE.md','middleage_asian_male.mhmat']:
        copy(origin/file,ship/'Licenses/Character'/file)
    for meta in sorted((art/'Library').glob('*/*k.json')):
        spec=json.loads(meta.read_text(encoding='utf-8-sig'))
        for task in spec['files'].values():
            target=meta.parent/task['url'].split('/')[-1]
            require(target.stat().st_size==task['size'] and hashlib.md5(target.read_bytes()).hexdigest()==task['md5'],target)
        copy(meta,ship/'Licenses/PolyHaven'/(meta.parent.name+'_'+meta.name))
    print('Verified',ship)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--bulk',type=Path,default=Path(os.environ.get('QIN_BULK','D:/QinForge')))
    ap.add_argument('--ship',type=Path)
    ap.add_argument('--windows',type=Path,help='Packaged Windows directory, optional if already staged')
    ap.add_argument('--trial',type=Path,required=True,help='Fresh QA/player.py trial root')
    ap.add_argument('--witness',type=Path,required=True,help='Matched witness.py recordings')
    ap.add_argument('--profile',type=Path,required=True,help='QA/player.py profile --samples 840')
    ap.add_argument('--core',type=Path,required=True,help='Build.ps1 -Target Tests output')
    ap.add_argument('--order',type=Path,required=True,help='render.py River --operation add --a 1 --b 0 output')
    ap.add_argument('--export',type=Path,required=True,help='Independent HTML to Blender cross-checks')
    ap.add_argument('--probe',type=Path,required=True,help='QA/orders.py output')
    ap.add_argument('--trailer',type=Path,required=True,help='Approved edit.py render folder')
    stage(ap.parse_args())
