"""Verify the unpacked, file:// exhibition in a fresh local, sandboxed browser."""
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json, argparse, os
from playwright.sync_api import sync_playwright

def expect(what,why):
    if not what:raise AssertionError(why)

class Links(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.locations=[];self.ids=set()
        self.feed(path.read_text(encoding='utf-8-sig'))
        self.close()
    def handle_starttag(self,tag,attrs):
        for key,value in attrs:
            if key in ('href','src','poster') and value:self.locations.append(value)
            if key=='id':
                expect(value not in self.ids,('duplicate id',value))
                self.ids.add(value)

def checklinks(root):
    links={f:Links(f) for f in root.glob('*.html')}
    expect(len(links)==5,'page count')
    checked=0
    for p,doc in links.items():
        for target in doc.locations:
            url=urlsplit(target)
            if url.scheme=='https':continue
            expect(not url.scheme and not url.netloc,target)
            f=(root/unquote(url.path)).resolve() if url.path else p
            expect(f.is_relative_to(root) and f.is_file(),(p,target))
            if url.fragment:expect(unquote(url.fragment)in links[f].ids,(p,target))
            checked+=1
    return checked

def run(root,folder):
    os.environ.update(TEMP=str(folder),TMP=str(folder))
    report=dict(links=checklinks(root),layouts=[],movies=[],stills=[],traces=[],tapes=[])
    errors=[];network=[]
    def passed(message):
        print('PASS',message,flush=True)
    passed(str(report['links'])+' local links')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,chromium_sandbox=True,downloads_path=str(folder))
        context=browser.new_context(viewport={'width':1440,'height':960},device_scale_factor=1,
             accept_downloads=True,locale='zh-CN',reduced_motion='reduce',offline=True)
        page=context.new_page()
        page.set_default_timeout(12000)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text[:280]) if m.type=='error' else None)
        page.on('request',lambda r:network.append(r.url) if urlsplit(r.url).scheme not in ('file','data','blob') else None)
        def wait(expr):page.wait_for_function(expr)
        def click(selector):page.locator(selector).click()
        def text(selector):return page.locator(selector).inner_text().strip()
        def content(selector,word):
            page.wait_for_function('([s,needle])=>document.querySelector(s).textContent.includes(needle)',arg=[selector,str(word)])
        def diagnose(name):
            expect(not network,('unexpected HTTP',network))
            expect(not errors,(name,errors))
        def begin(name):
            page.goto((root/(name+'.html')).as_uri())
            page.evaluate('document.fonts.ready')
            expect(page.evaluate('document.fonts.check("20px Wenkai")'),'font')
            expect(page.locator('nav a[aria-current="page"]').get_attribute('href')==name+'.html',name)
            for w,h in [(320,720),(390,844),(768,960),(820,720),(1024,768),(1280,720),(1366,768),(1920,1080),(1440,960)]:
                page.set_viewport_size({'width':w,'height':h})
                page.evaluate('new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(0))))')
                width=page.evaluate('Math.max(document.body.scrollWidth,document.documentElement.scrollWidth)')
                expect(width<=w+1,(name,'page overflow',w,h,width))
                positions=page.locator('nav a, .launch').evaluate_all('els=>els.map(e=>[e.getBoundingClientRect().left,e.getBoundingClientRect().right])')
                expect(len(positions)==6 and all(-1<=a<b<=w+1 for a,b in positions),(name,w,'navigation',positions))
                report['layouts'].append([name,w,h])
            click('[data-entry]')
            expect(Path(page.locator('#path').input_value()).resolve()==root/'Windows/QinArray.exe','moved launcher path')
            click('#entry [data-close]')
            diagnose(name)
        begin('index')
        for i,(film,duration) in enumerate([('River',80),('TianShu',80),('Epoch',56),('Order/River',80),('TianShu_Trailer',80)]):
            if i==4:click('#trailer')
            elif i==3:click('#example')
            else:
                if i:click('[data-film="'+str(i)+'"]')
                click('#watch')
            v=page.locator('#feature')
            wait('()=>{const v=document.getElementById("feature");return v.readyState>=2&&!v.paused&&v.currentTime>.15}')
            v.evaluate('v=>v.pause()')
            expect(v.evaluate('v=>v.videoWidth===1920') and abs(v.evaluate('v=>v.duration')-duration)<.12,film)
            expect(film+'_1080p.mp4'in v.get_attribute('src'),film)
            cue=page.locator('[data-at]').nth(3)
            second=float(cue.get_attribute('data-at'))
            cue.click()
            wait('()=>!document.querySelector("#feature").seeking')
            for btn,dimension in [('#ultra',3840),('#fullhd',1920)]:
                click(btn)
                page.wait_for_function('(x)=>{const v=document.getElementById("feature");return v.paused&&v.videoWidth===x[0]&&v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-x[1])<.12}',arg=[dimension,second])
            click('#theater [data-close]')
            wait('()=>document.getElementById("feature").paused')
            report['movies'].append(dict(film=film,seconds=duration,chapter=second,dimensions=[1920,3840]))
        diagnose('films');passed('play, cue, preserve paused seek across 1080p / UHD switches on three films, one live order and trailer')
        begin('witness')
        wait('()=>Array.from(document.querySelectorAll(".record")).every(v=>v.paused&&v.readyState>=2)')
        click('#replay')
        wait('()=>Array.from(document.querySelectorAll(".record")).every(v=>!v.paused&&v.currentTime>.6&&v.currentTime<3.5)')
        wait('()=>Math.abs(document.querySelector("#control").currentTime-document.querySelector("#changed").currentTime)<.07')
        for f,words in [(140,('白旗','黑旗')),(1105,('00101010','00101011'))]:
            click('[data-frame="'+str(f)+'"]')
            page.wait_for_function('f=>Array.from(document.querySelectorAll(".record")).every(v=>v.paused&&!v.seeking&&Math.abs(v.currentTime*30-f)<.45)',arg=f)
            for j,word in enumerate(words):content('#caption'+str(j),word)
            click('#forward');content('#number',str(f+1)+' 帧')
            click('#back');content('#number',str(f)+' 帧')
        for i,word in enumerate([42,43,42,43,240,0,4,43,204,251,82,66,80,199]):
            page.locator('#runs').select_option(str(i))
            expect(text('#answer')==str(word),(i,word))
            expect(page.locator('#bits button').count()==8 and page.locator('#rows button').count()==50,'row/bit inspector')
            page.locator('#bits button').last.click()
            page.locator('#truth button').first.click()
            page.locator('#rows button').last.click()
            content('#rowvalue',word)
            report['traces'].append(word)
        original=root/'Evidence/Witness/Witness1.csv'
        page.locator('#picker').set_input_files(original)
        content('#answer','43')
        bad=original.read_bytes().splitlines()
        fields=bad[1].split(b',');fields[14]=b'1730';bad[1]=b','.join(fields)
        page.locator('#picker').set_input_files({'name':'bad.csv','mimeType':'text/csv','buffer':b'\n'.join(bad)})
        content('#bad','未载入')
        expect(text('#answer')=='43','last good trace should survive')
        diagnose('witness');passed('matched playback, seek and step, fourteen height reconstructions, CSV load and rejection')

        begin('array')
        content('#loadstate','全部相符')
        arr=page.locator('#array')
        arr.click(position=dict(x=3,y=4))
        content('#slot-id','排 50')
        arr.press('ArrowRight');content('#slot-id','列 02')
        page.locator('#magnify').click()
        for t in 'ASCY':click('[data-track="'+t+'"]')
        for op,a,b,want in [(4,255,1,0),(6,226,173,53),(8,181,76,4),(10,9,35,43),(12,169,101,204),(14,181,76,251),(16,173,0,82),(17,161,0,66),(18,161,0,80),(4,1,0,1)]:
            page.locator('#op').select_option(str(op))
            page.locator('#left').fill(str(a))
            expect(page.locator('#right').is_disabled()==(op>=16),'unary B')
            if op<16:page.locator('#right').fill(str(b))
            click('#go')
            content('#loadstate','新算式')
            click('[data-tick="120"]')
            expect(text('#receipt')==str(want),(op,a,b,want,text('#receipt')))
            report['tapes'].append([op,a,b,want])
        click('#order-open')
        content('#normal .equality','→ 1');content('#invert .equality','→ 0')
        content('#normal .pop','616');content('#invert .pop','664')
        content('#compare','44 列相同')
        expected=['-QinPlay','-QinRiver','-QinEdict','-QinOp=0','-QinA=1','-QinB=0']
        for i,button in enumerate(('#normal','#invert')):
            click(button)
            cmd=page.locator('#order-cmd').input_value()
            target='"'+str(root/'Windows/QinArray.exe')+'" '+' '.join(expected+(['-QinReverse'] if i else []))
            userfolder=str(root/'User')
            expect(cmd==target+' -QinCap=60 -UserDir="'+userfolder+'" -QinStorage="'+userfolder+'\\Qin"','safe Windows launch command')
        page.locator('#turns').press('Home')
        content('#compare','58 列相同')
        page.locator('#turns').press('End')
        content('#compare','16 列不同')
        for w,h in [(320,680),(390,844),(1366,768),(1440,960)]:
            page.set_viewport_size({'width':w,'height':h})
            expect(page.locator('#edict').evaluate('e=>e.scrollWidth<=e.clientWidth+1'),'order dialog overflow')
        click('#edict [data-close]')
        report['command']={'a':1,'b':0,'comparison':[616,664],'rendererPaths':True}
        for selector,match in [('#saveq','Blender/Tapes/TS_1_ADDI_0.qtf'),('#savep','Examples/TS_1_ADDI_0.qin')]:
            with page.expect_download() as saved:click(selector)
            item=saved.value
            expect(item.suggested_filename==Path(match).name,'suggested filename')
            item.save_as(folder/item.suggested_filename)
            expect((folder/item.suggested_filename).read_bytes()==(root/match).read_bytes(),'reproducible export')
        page.locator('#left').fill('500')
        click('#go');content('#loadstate','0 到 255')
        click('#saveq');content('#loadstate','先发令')
        sample=root/'Blender/Tapes/TS_226_SUBI_173.qtf'
        page.locator('#fileq').set_input_files(sample)
        content('#loadstate','逐一相符')
        click('[data-tick="120"]')
        expect(text('#receipt')=='53','subtract tape')
        changed=bytearray(sample.read_bytes());changed[180]^=1
        page.locator('#fileq').set_input_files({'name':'altered.qtf','mimeType':'application/octet-stream','buffer':bytes(changed)})
        content('#loadstate','有差异')
        expect(text('#receipt')=='53','last good tape should survive')
        diagnose('array');passed('interactive address selection, nine operations, QTF and program downloads, load, one-bit rejection')
        begin('gallery')
        wait('()=>Array.from(document.querySelectorAll("#strip img")).every(i=>i.complete&&i.naturalWidth===480)')
        for i in range(10):
            page.locator('#strip button').nth(i).click()
            wait('()=>{const e=document.getElementById("print");return e.complete&&e.naturalWidth===3840&&e.naturalHeight===2160}')
            file=page.locator('#print').get_attribute('src')
            expect(file.startswith('Portfolio/Court_'+chr(65+i)),file)
            report['stills'].append(file)
        click('#enlarge')
        click('#zoom')
        expect(page.locator('#pan').evaluate('e=>e.classList.contains("zoom")'),'zoom')
        click('#more')
        content('#largecaption','A')
        page.keyboard.press('Escape')
        diagnose('gallery');passed('ten 4K stills, 480px previews, lightbox and wraparound')
        begin('manual')
        for key in ['assembly','production','performance','credits','userguide']:
            click('.chapters a[href="#'+key+'"]')
            page.wait_for_function('key=>document.querySelector(".chapters a[aria-current]").hash==="#"+key',arg=key)
        click('.chapters a[href="#performance"]')
        expect(page.locator('button.scene').count()==18,'benchmark plot size')
        for i in range(4):
            page.locator('.metrics button').nth(i).click()
            page.locator('button.scene').nth(5).click()
            content('#callout','840')
            content('#callout','高速飞越')
        data=json.loads((root/'Evidence/performance.json').read_text(encoding='utf8'))
        maximum=max(v['peak'] for v in data)
        expect(any(f'{maximum:.2f}' in t for t in page.locator('button.scene').all_text_contents()),'worst spike')
        expect(page.locator('#performance a[download]').count()==3,'raw performance data links')
        for i in range(page.locator('.article img').count()):
            item=page.locator('.article img').nth(i)
            item.scroll_into_view_if_needed()
            item.evaluate('e=>e.decode()')
        diagnose('manual');passed('five manual sections and four timing metrics')
        report.update(version=browser.version,externalRequests=len(network),browserErrors=len(errors),status='PASS')
        context.close();browser.close()
    (folder/'offline.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('PASS',len(report['layouts']),'layouts',folder)

if __name__=='__main__':
    bulk=Path(os.environ.get('QIN_BULK','D:/QinForge'))
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',nargs='?',type=Path,default=bulk/'Release/TianShu')
    p.add_argument('--output',type=Path,default=bulk/'QA'/datetime.now().strftime('browser_%Y%m%d_%H%M%S_%f'))
    args=p.parse_args()
    folder=args.output.resolve();folder.mkdir(parents=True)
    run(args.root.resolve(strict=True),folder)
