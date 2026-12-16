"""Two matched Development captures. Fixed 30 Hz, UI and real submix. One invert command."""
from datetime import datetime
from pathlib import Path
import argparse,csv,json,os,re,shutil,subprocess as sp
from QA.player import launch,require
from QA.readings import check
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

def record(exe,bulk):
    root=bulk/'QA'/datetime.now().strftime('Witness_%Y%m%d_%H%M%S_%f')
    require(shutil.disk_usage(bulk).free>60*(1<<30),'Free space low for two raw 1080p recordings')
    require((exe.parent/'QinArray/Binaries/Win64/QinArray.exe').is_file(),'Use a Development package')
    print('New capture root',root,flush=True)
    for i in (0,1):
        n=f'Witness{i}'
        stage=root/n;stage.mkdir(parents=True)
        log=launch(exe,stage,n,1920,1080,['-QinWitness','-QinWarm=210','-DeterministicAudio',
            '-UseFixedTimeStep','-fps=30']+['-QinReverse']*i,True)
        text=log.read_text(encoding='utf8',errors='ignore')
        require('QIN_WITNESS_FAIL' not in text and 'QIN_WITNESS recorded frames=' in text,log)
    return root
def inspect(root,i):
    n=f'Witness{i}'
    dest=root/n
    log=(dest/'Logs'/(n+'.log')).read_text(encoding='utf8',errors='ignore')
    m=re.search(r'QIN_WITNESS recorded frames=(\d+) warm=(\d+) value=(\d+) mask=(\d+) events=(\d+)',log)
    require(m and 'QIN_WITNESS_FAIL' not in log,'record not closed')
    frames,warm,result,mask,count=map(int,m.groups())
    require(warm==210 and (result,mask,count)==(42+i,i,95),'measurement expectation')
    with next((dest/'Readings').glob('*.csv')).open(encoding='utf-8-sig',newline='')as f:
        rows=list(csv.DictReader(f))
    print(n,check(rows),flush=True)
    require(int(rows[-1]['frame'])-warm+120==frames,'last hold length')
    return frames,rows
def mixread(file):
    sr,b=wavfile.read(file)
    require(sr==48000 and b.dtype==np.int16,'PCM')
    return b.astype(np.float32)/32768
def encode(root,bulk,i,frames,rows):
    n=f'Witness{i}'
    dest=root/n
    output=root/'Playbacks'
    output.mkdir(exist_ok=True)
    raw=dest/'Frames'/(n+'.bgra')
    wave=dest/'Measurements'/(n+'.wav')
    film=output/(n+'.mp4')
    duration=frames/30
    require(raw.stat().st_size==1920*1080*4*frames,'raw dimensions')
    # Account for leading room tone and the mixer buffer. Measure the actual
    # first order in the master output against the sample used by the scene.
    master=mixread(wave)
    cue=mixread(bulk/'Art/Sound/SW_Order.wav')
    if cue.ndim==2:cue=cue[:,0]
    start=2*48000
    window=master[start:start+96000+len(cue),0]
    lead=int(correlate(window,cue,mode='valid',method='fft').argmax())
    signal=float(np.corrcoef(cue,window[lead:lead+len(cue)])[0,1])
    require(abs(lead-48000)<2500 and signal>.6,'room and command sync')
    # Trim sound to the game clock. The UI and camera come directly from the viewport.
    opts=['ffmpeg','-v','warning','-nostdin','-n','-nostats','-f','rawvideo','-pixel_format','bgra',
      '-video_size','1920x1080','-framerate','30','-i',str(raw),'-i',str(wave),
      '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p',
      '-af',f'atrim=start_sample={lead}:end_sample={lead+frames*1600},asetpts=N/SR/TB,volume=7.5dB,afade=t=in:d=0.18,afade=t=out:st={duration-.42}:d=0.42',
      '-c:v','libx264','-threads:v','12','-profile:v','high','-level:v','4.1','-crf','15','-preset','slow',
      '-pix_fmt','yuv420p','-color_trc','bt709','-colorspace','bt709','-color_primaries','bt709','-color_range','tv',
      '-r','30','-fps_mode','cfr','-video_track_timescale','30000','-x264-params','keyint=30:min-keyint=5:aq-mode=3:deblock=-1,-1',
      '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata',
      'title=天枢 · 十五人全加器 / '+('最低位反举' if i else '无干预'),'-t',str(duration),str(film)]
    with (output/(n+datetime.now().strftime('_%H%M%S_%f.log'))).open('xb')as f:sp.run(opts,stderr=f,check=True)
    data=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(film)]))
    v,a=data['streams']
    require((v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',frames),'wrong video')
    for stream in v,a:require(float(stream['start_time'])==0 and abs(float(stream['duration'])-duration)<1e-5,'duration')
    def decode(args):return sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(film),*args,'-'])
    pcm=np.frombuffer(decode(['-vn','-acodec','pcm_f32le','-f','f32le']),'<f4').reshape(-1,2)[:frames*1600]
    corr=float(np.corrcoef(pcm[48000:-48000,0],master[lead+48000:lead+frames*1600-48000,0])[0,1])
    require(corr>.98 and abs(pcm).max()<.98,'audio lag or clipping')
    lum=np.frombuffer(decode(['-an','-vf','scale=160:90:flags=area,format=gray','-f','rawvideo']),'u1').reshape(-1,90,160)
    require(len(lum)==frames and lum.mean(axis=(1,2)).min()>10.,'bad frame')
    result=dict(take=n,rate=30,warm=210,frames=frames,seconds=duration,events=len(rows),orderLead=lead,
        cueCorrelation=signal,audioCorrelation=corr,peak=float(abs(pcm).max()),bytes=film.stat().st_size,
        frameOutput=int(rows[40]['frame'])-210,frameReading=int(rows[2]['frame'])-210,
        frameReceiver=int(rows[-4]['frame'])-210,frameDisplay=int(rows[-2]['frame'])-210,
        result=int(rows[-2]['value']),decoded=True)
    (output/(n+'.json')).write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result,flush=True)
    return lum

def main():
    opt=argparse.ArgumentParser(description=__doc__)
    choice=opt.add_mutually_exclusive_group(required=True)
    choice.add_argument('--exe',type=Path,help='Path to Development Windows/QinArray.exe')
    choice.add_argument('--encode',type=Path,help='Existing root with Witness0 and Witness1 raw recordings')
    opt.add_argument('--bulk',type=Path,default=Path(os.environ.get('QIN_BULK','D:/QinForge')))
    args=opt.parse_args()
    base=args.bulk.resolve(strict=True)
    root=record(args.exe.resolve(strict=True),base)if args.exe else args.encode.resolve(strict=True)
    captures=[inspect(root,i) for i in (0,1)]
    require(captures[0][0]==captures[1][0],'takes have different duration')
    for j,(a,b) in enumerate(zip(captures[0][1],captures[1][1])):
        diff={k for k in a if a[k]!=b[k]}-{'flipped'}
        expected={'y','yL_mm','yR_mm'} if j==2 else {'value'} if 40<=j<94 else set()
        require(diff==expected,f'nonmatching events at index {j}: {diff}, wanted {expected}')
    print('PASS same frame, timestamp and inputs at every station. Only S0 and its downstream payload differ.',flush=True)
    A,B=[encode(root,base,i,*pair) for i,pair in enumerate(captures)]
    f=int(captures[0][1][2]['frame'])-210+10
    # The front three bodies are in the same shot. Measure differences on
    # the right flag and both inputs, independently of the CSV evidence.
    change=np.abs(A[f].astype(float)-B[f])
    witness=change[19:36,119:141].mean()
    inputs=change[19:36,28:94].mean()
    require(witness>10+inputs,'expected right-hand flag change')
    print('PASS decoded flag region at',f,'input mean difference',inputs,'output mean difference',witness)
    print('Verified playbacks',root/'Playbacks')
if __name__=='__main__':main()
