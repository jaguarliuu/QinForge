"""Decode both deliverables end to end. Test cut positions, time bases, luma,
audio lag, channel order and correlation with the original PCM soundtrack."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
import json, os, subprocess as sp, sys
base=Path(os.environ.get("QIN_BULK","D:/QinForge"))
dest=Path(os.environ.get("QIN_MEDIA_REPORT",base/"Work/Measurements"))
film_dir=Path(os.environ.get("QIN_FILM_DIR",base/"Film"))
dest.mkdir(exist_ok=True,parents=True)
def validate(title):
    first=title=="TianShu"
    assert title in ("TianShu","Epoch","River")
    length=56 if title=="Epoch" else 80
    cuts=[] if title=="River" else ([6.5,12,18,23,28,33,41,46.5,50.5,60.5,66.5,71,74.875] if first else
          [5.75,10.5,16.5,21.5,26.75,31.25,35.75,39.875,45.75,49.875])
    boundaries=[round(t*24) for t in cuts]
    rate,master=wavfile.read(base/"Art/Sound"/("SW_Tianshu.wav" if first else "SW_"+title+".wav"))
    master=master.astype("float32")/32768
    assert rate==48000 and master.shape==(rate*length,2)
    for suffix,w,h in [("1080p",1920,1080),("UHD",3840,2160)]:
        stem=title+"_"+suffix
        film=film_dir/(stem+".mp4")
        meta=json.loads(sp.check_output(["ffprobe","-v","error","-print_format","json","-show_streams","-show_format",str(film)]))
        v,a=meta["streams"]
        assert (v["width"],v["height"],v["avg_frame_rate"],v["codec_name"],v["color_space"],v["pix_fmt"])==(w,h,"24/1","h264","bt709","yuv420p")
        assert a["sample_rate"]=="48000" and a["channels"]==2 and a["codec_name"]=="aac"
        for stream in [v,a]:assert float(stream["duration"])==length and float(stream["start_time"])==0
        def decode(args):
            return sp.check_output(["ffmpeg","-v","error","-xerror","-nostdin","-i",str(film),*args,"-"])
        mix=np.frombuffer(decode(["-vn","-acodec","pcm_f32le","-f","f32le"]),"<f4").reshape(-1,2)
        assert len(master)<=len(mix)<len(master)+1024
        mix=mix[:len(master)]
        offsets=[]
        for second in range(1,length-1,3):
            t=second*rate
            A=master[t:t+rate]
            B=mix[t-2400:t+rate+2400]
            delay=np.argmax(correlate(B[:,0],A[:,0],mode="valid",method="fft"))
            corr=np.corrcoef(A.ravel(),B[delay:delay+rate].ravel())[0,1]
            offsets.append((second,int(delay-2400),float(corr)))
        assert min(x[2] for x in offsets)>.96 and max(abs(x[1]) for x in offsets)<=8
        # Small luma samples are statistics only. No image is written or altered.
        pixels=np.frombuffer(decode(["-an","-vf","scale=192:108:flags=area,format=gray","-f","rawvideo"]),"u1").reshape(-1,192*108)
        assert len(pixels)==length*24
        levels=pixels.mean(axis=1)
        assert levels[0]<6 and levels[-1]<6 and levels[35:-35].min()>7
        changes=np.abs(np.diff(pixels.astype("int16"),axis=0)).mean(axis=1)
        d=changes[np.array(boundaries,dtype=np.int64)-1]
        spikes=np.setdiff1d(np.where(changes>=max(18.,d.min() if d.size else 0.))[0]+1,boundaries)
        assert (not d.size or min(d)>4) and not len(spikes),(d,spikes)
        results=dict(file=film.name,bytes=film.stat().st_size,frames_decoded=len(levels),
                     duration=length,channels=2,hz=48000,cuts=boundaries,cut_difference=list(np.round(d,4)),
                     max_change=float(changes.max()),peak_frame=int(np.argmax(changes)+1),opening=levels[0],ending=levels[-1],min_luma_excl_fades=levels[35:-35].min(),
                     audio_peak=float(abs(mix).max()),sync=offsets,valid=True)
        (dest/(stem+".json")).write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
        print(stem,"PASS",len(levels),"frames. All",len(d),"cuts. PCM correlation >= %.6f, maximum offset %d samples. Peak %.3f."%
              (min(x[2] for x in offsets),max(abs(x[1]) for x in offsets),abs(mix).max()),flush=True)
if __name__=="__main__":
    for title in sys.argv[1:] or ["TianShu","Epoch","River"]:validate(title)

