"""Re-record the three in-engine scores to an isolated directory.
Use the Development package for capture logs. Full raw output can exceed 237 GiB.
Raw data is left untouched beside the MP4s. SHA or verify your copy before archiving.
"""
from pathlib import Path
import argparse,datetime,os,re,shutil,subprocess,sys,json
from QA.player import launch,require

films={
    'TianShu':('天枢 · 人列计算机','SW_Tianshu',80,[],7,42,3),
    'Epoch':('一位之差 · 三日推演','SW_Epoch',56,['-QinStars'],31,135,28),
    'River':('万旗 · 一镜到底','SW_River',80,['-QinRiver'],127,42,1)}
operations=('add','sub','and','or','xor','nand','not','shl','shr')
def edict(command,a,b,flip):
    index=operations.index(command)
    if index>=6:b=0
    x=a^int(flip)
    v=(x+b,x-b,x&b,x|b,x^b,~(x&b),~x,x<<1,x>>1)[index]&255
    return index,b,x,v
def main():
    opt=argparse.ArgumentParser(description=__doc__)
    opt.add_argument('exe',type=Path,help='Development/Windows/QinArray.exe')
    opt.add_argument('title',choices=films)
    opt.add_argument('--operation',choices=operations,help='Put your own arithmetic into the River tracking shot')
    opt.add_argument('--a',type=int)
    opt.add_argument('--b',type=int)
    opt.add_argument('--reverse',action='store_true',help='Hold the second input flag white, inverting A0')
    opt.add_argument('--clean',action='store_true',help='Hide the captions')
    opt.add_argument('--sample',action='store_true',help='Test the complete pipeline on a one-second opening')
    opt.add_argument('--bulk',type=Path,default=Path(os.environ.get('QIN_BULK','D:/QinForge')))
    args=opt.parse_args()
    exe=args.exe.resolve(strict=True)
    require(exe.name.lower()=='qinarray.exe' and (exe.parent/'QinArray/Binaries/Win64/QinArray.exe').is_file(),
            'Use Development with QIN_COMPLETE logging')
    bulk=args.bulk.resolve(strict=True);name=args.title
    title,track,duration,extra,mask,result,serial=films[name]
    extra=list(extra)
    stem=name
    if args.clean:extra.append('-QinNoText')
    if args.operation:
        require(name=='River','--operation is only supported for River')
        left=1 if args.a is None else args.a
        right=0 if args.b is None else args.b
        require(0<=left<=255 and 0<=right<=255,'inputs must be bytes')
        index,right,effective,result=edict(args.operation,left,right,args.reverse)
        extra+=['-QinEdict',f'-QinOp={index}',f'-QinA={left}',f'-QinB={right}']
        if args.reverse:extra+=['-QinReverse']
        stem=f'Order_{left}_{args.operation}_{right}'+('_flip' if args.reverse else '')
        title=f'天枢 · 万旗发令 | {effective} {args.operation.upper()} {right}'
    else:require(args.a is None and args.b is None and not args.reverse,'Select --operation first')
    audio=bulk/'Art/Sound'/(track+'.wav')
    require(audio.is_file(),audio)
    require(shutil.which('ffmpeg') and shutil.which('ffprobe'),'Install FFmpeg with libx264, AAC and ffprobe')
    if args.sample:duration=1
    size=3840*2160*4*duration*96
    free=shutil.disk_usage(bulk).free
    print(f'{name}   {duration} s   raw {size/2**30:.2f} GiB   free {free/2**30:.2f} GiB',flush=True)
    require(free>size+((6 if args.sample else 96)<<30),'Insufficient reserve for raw frames and encodes')
    root=bulk/'Renders'/(stem+datetime.datetime.now().strftime('_%Y%m%d_%H%M%S_%f'))
    output=root/'Film'
    output.mkdir(parents=True)
    raw=root/'Frames'/(name+'.bgra')
    log=launch(exe,root,name,3840,2160,['-QinMovie','-QinWarm=192','-QinRaw','-QinSS=4','-QinStart=0',
       f'-QinEnd={duration*24-1}',*extra,'-benchmark','-fps=96'])
    require(raw.stat().st_size==size,'Wrong frame count or dimensions')
    info=log.read_text(encoding='utf8',errors='replace')
    match=re.search(r'QIN_COMPLETE checks=(\d+) result=(\d+) received=(\d+) serial=(\d+) faults=(\d+) saved=(\d+) dial=(\d+)',info)
    require(match and 'QIN_CAPTURE arithmetic audit failed' not in info,'Check Development capture log')
    print(match[0],flush=True)
    if args.operation and not args.sample:
        packet=re.search(r'QIN_EDICT XOR=(\d)(\d) t=[\d.]+ steady=1 read=(\d) A=(\d+) B=(\d+) invert=(\d)',info)
        require(packet and tuple(map(int,packet.groups()))==(1-(left&1),1-int(args.reverse),effective&1,effective,right,int(args.reverse)),'Missing stable input')
        evidence=dict(operation=args.operation,a=left,b=right,flip=args.reverse,effective=effective,result=result,
                      text=not args.clean,gate=packet[0],audit=match[0])
        (root/'Measurements/Order.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf8')
    if not args.sample:
        require(tuple(map(int,match.groups()))==(mask,result,result,serial,0,duration*96,result),'live computation or frame count')
    def target(tag,suffix,crf,threads,level,rate):
        return ['-map',f'[{tag}]','-map','1:a:0','-c:v','libx264','-threads:v',str(threads),
          '-preset','slow','-profile:v','high','-level:v',level,'-crf',str(crf),'-pix_fmt','yuv420p',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
          '-r','24','-fps_mode','cfr','-video_track_timescale','24000','-x264-params',
          'keyint=120:min-keyint=12:aq-mode=3:deblock=-1,-1','-c:a','aac','-b:a',f'{rate}k',
          '-ar','48000','-movflags','+faststart','-t',str(duration),'-metadata','title='+title,
          '-metadata','comment=Blender / Unreal Engine 5.9 | 24 fps',str(output/f'{name}_{suffix}.mp4')]
    scale='out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
    graph=("[0:v]format=gbrp,tmix=frames=4:weights='1 2 2 1',select='eq(mod(n,4),3)',"
           f"settb=expr=1/24,setpts=N,split=2[src][sml];[src]scale={scale}[hd];[sml]scale=1920:1080:{scale}[web]")
    cmd=['ffmpeg','-hide_banner','-nostdin','-nostats','-n','-progress',str(root/'Logs/progress.txt'),
        '-f','rawvideo','-pixel_format','bgra','-video_size','3840x2160','-framerate','96','-i',str(raw),
        '-i',str(audio),'-filter_complex_threads','6','-filter_complex',graph,
        *target('hd','UHD',14,10,'5.1',320),*target('web','1080p',16,4,'4.1',256)]
    with (root/'Logs/encode.txt').open('xb')as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
    if not args.sample:
        subprocess.run([sys.executable,str(Path(__file__).parent/'QA/media.py'),name],
            env=dict(os.environ,QIN_BULK=str(bulk),QIN_FILM_DIR=str(output),QIN_MEDIA_REPORT=str(root/'Measurements')),check=True)
    else:
        for suffix,w in [('UHD',3840),('1080p',1920)]:
            file=output/f'{name}_{suffix}.mp4'
            data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))
            v,a=data['streams']
            require((int(v['nb_frames']),v['width'],v['height'],v['avg_frame_rate'],a['sample_rate'])==(24,w,w*9//16,'24/1','48000'),file)
            subprocess.run(['ffmpeg','-v','error','-nostdin','-xerror','-i',str(file),'-f','null','-'],check=True)
            print('Test decoded',file)
    print('Verified',output,'\nRaw retained',raw)
if __name__=='__main__':main()
