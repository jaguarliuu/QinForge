"""Publish the offline exhibition. All filenames are relative. No HTTP server or CDN."""
from pathlib import Path
import os,re,json,html,sys,shutil
from markdown_it import MarkdownIt
here=Path(__file__).resolve().parent;project=here.parents[1];pages=here/'Site'
store=Path(os.environ.get('QIN_BULK','D:/QinForge'))
dest=Path(sys.argv[1]) if len(sys.argv)>1 else store/'Release/TianShu'
dest=dest.resolve()
if not (dest/'Blender/TS_Court.blend').is_file():raise SystemExit('Run stage.py first')
def read(p):return p.read_text(encoding='utf-8-sig').strip()
def write(p,text):
    if not p.exists() or read(p)!=text.strip():
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_text(text.strip()+'\n',encoding='utf8',newline='\n')
local_links={
    '../../Demo/index.html': '../array.html',
    '../../Docs/Downloads.md#witness': '../witness.html',
    '../../Docs/Downloads.md#cameras': '../gallery.html',
    '../../Docs/Downloads.md#order': '../Film/Order/River_1080p.mp4',
    '../../Docs/Downloads.md#离线展厅': '../Film/Order/River_UHD.mp4',
    'https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Trailer-1080p.mp4': '../Film/TianShu_Trailer_1080p.mp4',
    '../../Docs/Downloads.md#trailer': '../Film/TianShu_Trailer_UHD.mp4',
    '../../Docs/Downloads.md#试玩版': '../Windows/NOTICES.txt',
}
def make_manual():
    md=MarkdownIt("commonmark",{'html':False,'typographer':False}).enable('table')
    nav=[];parts=[]
    for i,(name,label) in enumerate([('UserGuide','游览与实算'),('Assembly','编写竹简'),('Production','制作与重建'),('Performance','性能实测'),('Credits','创作与来源')]):
        key=name.lower()
        link=(dest/'Guide'/f'{name}.md')
        text=read(project/'Manual'/f'{name}.md')
        # Convert the GitHub guide to portable, offline links for the bundled manual.
        text=re.sub(r'^> Git .+?\n\n', '', text, flags=re.MULTILINE)
        for source, target in local_links.items():
            text=text.replace(f']({source})',f']({target})')
        write(link,text)
        compiled=md.render(text)
        compiled=re.sub(r'<a href="(https://[^"]+)">',r'<a href="\1" target="_blank" rel="noopener noreferrer">',compiled)
        compiled=re.sub(r'href="(\w+)\.md"',lambda m:'href="#'+m[1].lower()+'"',compiled)
        compiled=compiled.replace('href="../','href="').replace('src="../','src="')
        compiled=compiled.replace('<table>','<div class="tablewrap" tabindex="0"><table>').replace('</table>','</table></div>')
        compiled=compiled.replace('<img ','<img loading="lazy" decoding="async" ')
        compiled=re.sub(r'<p>原始数据见 Evidence / Performance / (\w+)\.csv 。</p>',r'<p><a download href="Evidence/Performance/\1.csv">下载原始 CSV</a>　<a href="Evidence/Performance/\1_viewport.png">查看视口</a>　<a href="Evidence/Performance/\1.txt">渲染设置</a></p>',compiled)
        if key=='performance':
            at=compiled.index('<div class="tablewrap"')
            compiled=compiled[:at]+'<div id="profiles"></div>'+compiled[at:]
        nav.append(f'<a href="#{key}"><em>0{i+1}</em>{label}</a>')
        parts.append(f'<section class="article" id="{key}"><div class="rubric">卷 {i+1}　/　{label}</div>{compiled}</section>')
    return ''.join(nav),'\n'.join(parts)
routes=dict(index='放映厅',witness='一旗之差',array='阵图',gallery='机位',manual='手册')
profiles=json.loads(read(dest/'Evidence/performance.json'))
if len(profiles)!=3 or any(len(p['groups'])!=18 for p in profiles):raise ValueError('Expected three full profile results')
write(dest/'Showcase/profiles.js','window.TS_PROFILE='+json.dumps(profiles,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c'))
extra={'manual':['profiles'],'witness':['readings','flag-reader'],'array':['reel','tape-reader','order-reader']}
for f in pages.iterdir():
    if f.suffix in ('.css','.js','.svg'):write(dest/'Showcase'/f.name,read(f))
for key,title in routes.items():
    path=pages/(key+'.html')
    if not path.exists():continue
    css=pages/(key+'.css')
    scripts=[*extra.get(key,[]),*([key] if (pages/(key+'.js')).exists() else [])]
    page=read(path)
    if key=='manual':
        nav,articles=make_manual()
        page=page.replace('@@CHAPTERS@@',nav).replace('@@ARTICLES@@',articles)
    body=read(pages/'frame.html')
    nav=[]
    for k,v in routes.items():
        current=' aria-current="page"' if k==key else ''
        nav.append(f'<a href="{k}.html"{current}>{v}</a>')
    tokens={'TITLE':title,'ID':key,'PAGE':page,'NAV':''.join(nav),
       'STYLE':f'<link rel="stylesheet" href="Showcase/{key}.css">' if css.is_file() else '',
       'SCRIPT':'\n'.join(f'<script defer src="Showcase/{stem}.js"></script>' for stem in scripts)}
    for k,v in tokens.items():body=body.replace('@@'+k+'@@',v)
    if re.search(r'@@[A-Z_]+@@',body):raise ValueError('unresolved template in '+key)
    write(dest/(key+'.html'),body)
    print(key,len(body))
write(dest/'Tools/Verify.ps1',read(here/'Verify.ps1'))
for name in ['快速开始.txt','Play.cmd']:
    source=here/name
    if source.is_file():
        (dest/name).write_text(read(source)+'\n',encoding='ascii'if name.endswith('.cmd')else'utf-8-sig',newline='\r\n')
