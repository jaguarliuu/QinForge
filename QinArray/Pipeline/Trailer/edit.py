"""The Valley Answers / 天枢 · 万旗. All media offsets are integer frames at 24Hz."""
from pathlib import Path
import subprocess as sp,sys,os,json,shutil
# Source name, in frame, out frame (exclusive), duration on timeline, beat
edit=[
('Day',0,114,114,'入阵'),
('Day',132,228,96,'绕台'),
('Day',246,354,108,'朝仪'),
('Day',366,426,60,'冕旒'),
('River',42,336,294,'异或门'),
('Day',564,636,72,'前排举旗'),
('River',612,780,168,'发令'),
('Day',660,744,84,'中央总线'),
('TianShu',1236,1452,144,'八位加法'),
('River',906,1050,72,'升空'),
('River',1050,1446,132,'五十排阵纹'),
('River',1464,1848,192,'回读'),
('Day',462,546,84,'浑仪'),
('Night',180,240,60,'星轨'),
('Night',28,136,108,'三日同天'),
('Day',756,888,132,'天枢')]
def stamp(v):
    cs=round(100*v)
    return f'0:{cs//6000:02d}:{cs//100%60:02d}.{cs%100:02d}'
def typeset():
    s="""[Script Info]
Title: 天枢  /  万旗
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Ink,LXGW WenKai,50,&H00E5F5FF,&H00FFFFFF,&H8020190D,&H600B0604,0,0,0,0,100,100,0,0,1,1,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def put(a,b,style,body,layer=1):
        nonlocal s
        s+=f'Dialogue: {layer},{stamp(a)},{stamp(b)},Ink,,0,0,0,,{{{style}}}{body}\n'
    def line(a,b,x,y,text,size=51,spacing=6,color='D7F0FF',fade=375):
        put(a,b,rf'\pos({x},{y})\fs{size}\fsp{spacing}\1c&H{color}&\blur0.6\fad({fade},{fade})',text)
    def draw(a,b,x,y,d,color,fade=420,layer=1):
        put(a,b,rf'\an7\pos({x},{y})\bord0\shad0\1c&H{color}&\p1\fad({fade},{fade})',d,layer)
    gold='85C1E9'
    def ribbon(a,b,x,y):
        for left in (x-142,x+26):
            draw(a,b,left,y,'m 0 0 l 116 0 116 2 0 2',gold)
        draw(a,b,x-6,y-5,'m 6 0 l 12 6 6 12 0 6','3461D0')
    def falloff(a,b,x,y,w,h,opacity=118,fade=360):
        # Soft, feathered theatrical scrim under a legend. No external plates.
        put(a,b,rf'\an7\pos({x},{y})\bord0\shad0\1c&H100D09&\alpha&H{255-opacity:02X}&\blur105\p1\fad({fade},{fade})',f'm 0 0 l {w} 0 {w} {h} 0 {h}',0)
    for a,b in [(1.01,4.7),(9.18,13),(17,21.49),(24.22,27.97),(34.24,38),(70,74.5)]:
        falloff(a,b,-320,811,2600,660,173)
    falloff(74.5,80,1010,347,730,600,167,650)
    line(1.17,4.65,960,887,'三千万人，能算出什么？',66,8)
    ribbon(1.01,4.7,960,958)
    line(9.29,12.96,960,922,'六公里见方   ·   三千座方阵',55,6)
    line(17.12,21.39,960,921,'白旗为 0      黑旗为 1',62,5)
    line(24.41,27.82,960,860,'异或门   ·   写入 13 的最低位',39,3,gold,235)
    line(24.41,27.82,960,931,'0   XOR   1   =   1',64,3,fade=235)
    line(34.56,37.87,1410,816,'王 台 发 令',42,5,gold)
    line(34.64,37.93,1410,903,'13  +  29',86,6)
    line(56.17,59.13,1630,904,'五十排传令',51,4)
    line(61.21,63.93,1630,857,'末 排 回 读',38,4,gold,195)
    line(61.21,63.93,1630,924,'00101010',54,5,fade=195)
    line(70.23,74.27,960,924,'下一道题，是三颗太阳的轨迹。',60,5)
    # Reserve the right half of the final negative for a hand-set title and the court seal.
    put(74.63,79.73,r'\pos(1340,478)\fs239\fsp20\1c&HDBEEFF&\bord0.75\blur0.63\fad(700,570)','天 枢')
    line(75.12,79.68,1336,678,'人 列 计 算 机',56,8,'DBEEFF',590)
    line(75.39,79.67,1338,764,'A MACHINE OF MEN',27,7,'AAD6FA',585)
    for x in [1119,1380]:
        draw(75.,79.68,x,604,'m 0 0 l 174 0 174 2 0 2',gold,555)
    draw(75.,79.68,1312,580,'m 0 0 l 48 0 48 48 0 48','2844AD',555)
    draw(75.,79.68,1317,585,'m 0 0 l 38 0 38 38 0 38 m 2 2 l 2 36 36 36 36 2 m 6 36 l 6 6 16 6 16 36 14 36 14 8 8 8 8 36 m 22 36 l 22 6 32 6 32 36 30 36 30 8 24 8 24 36 m 10 36 l 10 16 12 16 12 36 m 26 36 l 26 16 28 16 28 36','D3EBFF',555,2)
    return s
def render(base,bundle,output,tag):
    base=Path(base).resolve()
    bundle=Path(bundle).resolve()
    out=Path(output).resolve()
    out.mkdir(exist_ok=True,parents=True)
    assert tag in ('1080p','UHD','check')
    video=out/('TianShu_Trailer_'+tag+'.mp4')
    font=bundle/'Showcase/LXGWWenKai-Regular.ttf'
    (base/'Type').mkdir(exist_ok=True)
    if not (base/'Type'/font.name).exists():shutil.copyfile(font,base/'Type'/font.name)
    (base/'Valley.ass').write_text(typeset(),encoding='utf-8-sig')
    size={'1080p':1920,'UHD':3840,'check':960}[tag]
    source={'Day':base/'Day.mp4','Night':base/'Night.mp4','River':bundle/'Film/River_UHD.mp4','TianShu':bundle/'Film/TianShu_UHD.mp4'}
    job=['ffmpeg','-v','warning','-nostdin','-nostats','-n','-progress',str(base/(tag+'.log')),'-filter_complex_threads','6']
    graph=[]
    description=[]
    blocks=''
    start=0
    for i,(src,a,b,length,caption) in enumerate(edit):
        assert source[src].is_file()
        description.append(dict(source=source[src].name,label=caption,sourceIn=a,sourceOutExclusive=b,timelineIn=start,timelineOutExclusive=start+length))
        start+=length
        job+=['-threads','2','-ss',f'{a/24:.9f}','-t',f'{(b-a)/24:.9f}','-i',str(source[src])]
        f=[f'trim=end_frame={b-a}']
        if size!=3840:f+=['scale='+str(size)+':-2:flags=lanczos+accurate_rnd']
        if b-a==length*2 or b-a==length*3:
            q=(b-a)//length
            f+=['tmix=frames='+str(q)+":weights='"+('1 1' if q==2 else '1 2 1')+"'",f"select='eq(mod(n,{q}),{q-1})'"]
        elif (b-a)*2==length*3:f+=["select='not(eq(mod(n,3),1))'"]
        else:assert length==b-a
        f+=['setsar=1','settb=expr=1/24','setpts=N']
        graph.append(f'[{i}:v]'+','.join(f)+f'[s{i}]')
        blocks+=f'[s{i}]'
    assert start==1920
    (base/'EDL.json').write_text(json.dumps(description,indent=2,ensure_ascii=False),encoding='utf8')
    job+=['-i',str(base/'Valley.wav')]
    graph.append(blocks+f'concat=n={len(edit)}:v=1:a=0,settb=expr=1/24,setpts=N,eq=contrast=1.029:brightness=0.005:saturation=1.05,ass=Valley.ass:fontsdir=Type,fade=out:start_frame=1896:nb_frames=23,format=yuv420p[vid]')
    job+=['-filter_complex',';'.join(graph),'-map','[vid]','-map',str(len(edit))+':a:0']
    keys=','.join(str(c['timelineIn']/24.) for c in description)
    job+=['-force_key_frames',keys,'-pix_fmt','yuv420p','-c:v','libx264','-preset',{'check':'veryfast','1080p':'medium','UHD':'slow'}[tag],'-threads:v','14','-profile:v','high','-level:v','5.1' if tag=='UHD' else '4.1',
      '-crf',{'check':'17','1080p':'16','UHD':'15.5'}[tag],'-x264-params','keyint=96:min-keyint=8:aq-mode=3:deblock=-1,-1',
      '-maxrate','72M' if tag=='UHD' else '8600k','-bufsize','130M' if tag=='UHD' else '12000k',
      '-r','24','-fps_mode','cfr','-video_track_timescale','24000','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
      '-af','volume=1.5dB','-c:a','aac','-b:a','320k' if tag=='UHD' else '224k','-ar','48000','-movflags','+faststart','-t','80',
      '-metadata','title=天枢 · 万旗 | 人列计算机','-metadata','comment=Blender / Unreal Engine 5 | 24 fps | The Valley Answers',str(video)]
    print('Editing',tag,flush=True)
    sp.run(job,cwd=base,check=True)
    print('Encoded',video,video.stat().st_size,flush=True)
if __name__=='__main__':render(*sys.argv[1:])
