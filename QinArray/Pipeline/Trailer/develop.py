"""Develop four 96 Hz linear-time UE samples to a 24 Hz BT.709 camera master."""
from pathlib import Path
import sys,subprocess,json
base=Path(sys.argv[1]).resolve()
for key in sys.argv[2:]:
    path,num=('Night/Frames/stars',264) if key=='Night' else ('Day/Frames/shoot',888)
    src=base/(path+'.bgra')
    assert src.stat().st_size==num*3840*2160*16
    out=base/(key+'.mp4')
    graph="format=gbrp,tmix=frames=4:weights='1 2 2 1',select='eq(mod(n,4),3)',settb=expr=1/24,setpts=N,scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p"
    subprocess.run(['ffmpeg','-v','warning','-nostdin','-n','-progress',str(base/f'{key}.txt'),'-f','rawvideo','-pixel_format','bgra','-video_size','3840x2160','-framerate','96','-i',str(src),'-filter_threads','8','-vf',graph,'-an','-c:v','libx264','-preset','veryfast','-crf','10','-threads:v','10','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-g','24','-r','24','-fps_mode','cfr','-video_track_timescale','24000',str(out)],check=True)
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(out)]))['streams'][0]
    assert int(data['nb_read_frames'])==num and data['avg_frame_rate']=='24/1' and data['width']==3840
    print('PASS',key,num,out.stat().st_size,flush=True)
