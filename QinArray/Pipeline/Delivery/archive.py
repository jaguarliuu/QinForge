"""Create verified distribution archives from selected inputs. Never writes over a previous archive.
python Pipeline/Delivery/archive.py art
python Pipeline/Delivery/archive.py source release
python Pipeline/Delivery/archive.py check
"""
from pathlib import Path
import argparse,hashlib,os,shutil,stat,zipfile

here=Path(__file__).resolve().parent
project=here.parents[1]
names={'source':'Source/TianShu_Source.zip','art':'Source/TianShu_Art.zip','release':'TianShu_Windows.zip'}
def require(ok,what):
    if not ok:raise RuntimeError(what)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def collect(root,folders,files=()):
    root=root.resolve(strict=True)
    items=[root/f for f in files]
    for folder in folders:
        base=root/folder
        require(base.is_dir() and base.resolve().is_relative_to(root),folder)
        for parent,dirs,leaves in os.walk(base,followlinks=False):
            dirs[:]=[d for d in dirs if d.lower() not in ('saved','user','__pycache__','.git','.vs','intermediate','deriveddatacache')]
            for d in dirs:
                s=(Path(parent)/d).lstat()
                require(not getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT,d)
            for leaf in leaves:
                if leaf.lower().endswith(('.bak','.blend1','.blend2','.log','.pyc','.pdb','.dmp','.tmp','.bgra')) or leaf.lower()in ('desktop.ini','thumbs.db','.ds_store'):continue
                items.append(Path(parent)/leaf)
    for f in sorted(items):
        require(f.is_file() and f.resolve(strict=True).is_relative_to(root) and not f.is_symlink(),f)
        yield f,f.relative_to(root).as_posix()
def sources():
    camera=args.camera or (project.parent/'Trailer')
    if camera.is_dir():
        for media in ('Day.mp4','Night.mp4','Valley.wav','Valley.ass','EDL.json'):
            p=camera/media
            require(p.is_file() and p.resolve().is_relative_to(camera.resolve()),p)
            yield p,'Trailer/'+media
    yield from ( (f,'QinArray/'+p) for f,p in collect(project,['Config','Content','Manual','Pipeline','Source','Tests'],['QinArray.uproject','README.md']) )
    docs='00_Documentation/CH_SOL_001/'
    meta=[docs+m for m in ('credits.json','LICENSE.ASSETS.md','MPFB-LICENSE.md','middleage_asian_male.mhmat','Sources.md')]
    yield project.parent/'QinEngine'/docs/'README.md','QinEngine/'+docs+'README.md'
    for f,p in collect(project.parent/'QinEngine',['02_Blender/Scripts/Flagbearer','03_Exports/CH_SOL_001'],[*meta,'01_ConceptArt/C04.png']):
        yield f,'QinEngine/'+p
def supply(base):
    yield from collect(base,['Art'])
def portable(bundle):
    essentials=['Play.cmd','快速开始.txt','index.html','witness.html','array.html','gallery.html','manual.html']
    payload=list(collect(bundle,['Blender','Evidence','Examples','Film','Guide','Licenses','Portfolio','Showcase','Tools','Windows'],essentials))
    require(len(payload)>=200 and (bundle/'Windows/QinArray.exe').is_file(),'incomplete payload')
    require(all((bundle/'Evidence/Web'/f).is_file() for f in ('offline.json','web-models.json')),'missing tests')
    lines=[digest(f)+'  '+p for f,p in payload]
    manifest=bundle/'Integrity.sha256'
    write_new(manifest,'\n'.join(lines)+'\n')
    yield manifest,'TianShu/Integrity.sha256'
    for f,p in payload:yield f,'TianShu/'+p
def write_new(path,text):
    if path.exists():require(path.read_text(encoding='utf8')==text,'Manifest differs. Please use a fresh output directory: '+str(path))
    else:
        with path.open('x',encoding='utf8',newline='\n') as out:out.write(text)
def build(target,seq):
    require(not target.exists(),'Destination already exists: '+str(target))
    paths=sorted(seq,key=lambda x:x[1].casefold())
    require(len(paths)==len(set(p.casefold() for f,p in paths)),'duplicate filenames')
    total=sum(f.stat().st_size for f,p in paths)
    target.parent.mkdir(parents=True,exist_ok=True)
    require(shutil.disk_usage(target.parent).free>total+(3<<30),'Insufficient free space')
    print('Writing',target.name,len(paths),'files',total,'bytes',flush=True)
    store={'.mp4','.jpg','.png','.gif','.ucas','.pak','.ttf','.zip','.npz'}
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True) as z:
        for f,p in paths:
            mode=zipfile.ZIP_STORED if f.suffix.lower() in store else zipfile.ZIP_DEFLATED
            z.write(f,p,compress_type=mode,compresslevel=4 if mode==zipfile.ZIP_DEFLATED else None)
    with zipfile.ZipFile(target,'r') as z:
        require(z.namelist()==[p for f,p in paths],'manifest mismatch')
        require(sum(n.file_size for n in z.infolist())==total,'size mismatch')
        require(z.testzip() is None,'CRC mismatch')
    print('CRC OK',target.name,target.stat().st_size,flush=True)

def sums(folder,verify):
    text=''
    for p in names.values():
        q=folder/p
        require(q.is_file(),q)
        text+=digest(q)+'  '+p+'\n'
    out=folder/'SHA256SUMS.txt'
    if verify:require(out.read_text(encoding='utf8')==text,'Archive hash mismatch')
    else:write_new(out,text)
    print(text+'SHA-256 OK')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+',choices=[*names,'all','check'])
    parser.add_argument('--bulk',type=Path,default=Path(os.environ.get('QIN_BULK','D:/QinForge')))
    parser.add_argument('--output',type=Path)
    parser.add_argument('--bundle',type=Path)
    parser.add_argument('--camera',type=Path,help='Trailer masters for the source archive')
    args=parser.parse_args()
    base=args.bulk.resolve()
    folder=args.output.resolve() if args.output else base/'Release'
    bundle=args.bundle.resolve() if args.bundle else base/'Release/TianShu'
    if args.jobs==['check']:sums(folder,True)
    else:
        tasks=list(names) if args.jobs==['all'] else args.jobs
        require(not set(tasks)-set(names) and len(set(tasks))==len(tasks),'Choose only file groups or a single all or check')
        for key in tasks:
            build(folder/names[key],{'source':sources(),'art':supply(base),'release':portable(bundle)}[key])
        if all((folder/p).is_file() for p in names.values()):sums(folder,False)

