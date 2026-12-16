"""Frame and audio audit. Calibration comes from the edit list and PCM mix."""
from pathlib import Path
import sys,numpy as np, subprocess as sp, json,hashlib
from scipy.io import wavfile
from scipy.signal import correlate
from edit import edit

def inspect(folder,stem):
    root=Path(folder).resolve()
    f=root/('TianShu_Trailer_'+stem+'.mp4')
    with f.open('rb') as fp:
        h=hashlib.file_digest(fp,'sha256').hexdigest()
        fp.seek(0); header=fp.read(1000000)
        assert 0<header.index(b'moov')<header.index(b'mdat')
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))
    v,a=meta['streams']
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']=='bt709' and v['avg_frame_rate']=='24/1'
    assert (v['width'],v['height'])==((1920,1080) if stem=='1080p' else (3840,2160))
    assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
    assert all(float(tr['start_time'])==0 and float(tr['duration'])==80. for tr in (a,v))
    def decode(*args):
        return sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',str(f),*args,'-'])
    sr,orig=wavfile.read(root.parent/'Valley.wav')
    assert orig.shape==(80*48000,2) and sr==48000
    mix=np.frombuffer(decode('-vn','-f','f32le','-acodec','pcm_f32le'),'<f4').reshape(-1,2)
    assert len(orig)<=len(mix)<len(orig)+1024 and np.max(abs(mix))<.998
    sync=[]
    for t in range(1,79,2):
        l=t*sr
        x=orig[l:l+sr].astype('float32')/32768.
        y=mix[l-2400:l+sr+2400]
        lag=int(np.argmax(correlate(y[:,0],x[:,0],mode='valid',method='fft')))
        sync.append([t,lag-2400,float(np.corrcoef(y[lag:lag+sr].ravel(),x.ravel())[0,1])])
    assert max(abs(s[1]) for s in sync)==0 and min(s[2] for s in sync)>.976
    grid=np.frombuffer(decode('-an','-vf','scale=192:108:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo'),'u1').reshape(-1,192*108)
    assert len(grid)==1920
    levels=grid.mean(axis=1)
    assert max(levels[0],levels[-1])<6 and levels[34:-25].min()>12
    bounds=np.cumsum([e[3] for e in edit])[:-1]
    cuts=np.array([n for n in bounds if n not in (1212,1344)])
    diffs=np.abs(np.diff(grid.astype(np.int16),axis=0)).mean(axis=1)
    print('Cut differences:',[(int(n),round(float(diffs[n-1]),2)) for n in bounds],flush=True)
    high=np.setdiff1d(np.where(diffs>19.)[0]+1,bounds)
    print('Extra peaks',high[:20], 'min',min(diffs[32:-24]),flush=True)
    # Opening centreline fly-through uses two foreground banners as a natural wipe.
    # Detect an unexpected edit by verifying that the roadway stays continuous
    # at the centre of the frame while the peripheral flags wipe left and right.
    lane=grid.reshape(-1,108,192)[:,24:76,88:104].astype('int16')
    road=np.abs(np.diff(lane,axis=0)).mean(axis=(1,2))
    print('Banner fly-through',[(int(n),float(road[n-1])) for n in high])
    assert min(diffs[cuts-1])>6 and all(0<n<114 and road[n-1]<9. for n in high)
    result=dict(banner_wipe_frames=high.tolist(),video=f.name,sha256=h,bytes=f.stat().st_size,dimensions=[v['width'],v['height']],seconds=80,fps=24,decoded=len(grid),luma_min=float(levels[34:-25].min()),audio_peak=float(abs(mix).max()),sync=sync,cuts={str(i):float(diffs[i-1]) for i in bounds},status='PASS')
    f.with_suffix('.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print('PASS',f,len(grid),'frames',len(sync),'PCM windows',min(s[2] for s in sync),flush=True)
if __name__=='__main__':inspect(*sys.argv[1:])
