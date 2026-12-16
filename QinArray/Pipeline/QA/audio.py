from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
import os,sys
base=Path(os.environ.get("QIN_BULK","D:/QinForge"))
ana=Path(os.environ.get("QIN_TEST_DIR",base/"Work/Measurements"))
test=sys.argv[1] if len(sys.argv)>1 else 'mix30'
stars="--stars" in sys.argv
sr,x=wavfile.read(base/("Art/Sound/SW_Epoch.wav" if stars else "Art/Sound/SW_River.wav" if "--river" in sys.argv else "Art/Sound/SW_Tianshu.wav"))
rt,m=wavfile.read(ana/(test+'.wav'))
assert rt==sr==48000
x=x/32768.;m=m/32768.
print("stereo",m.shape,"peak",max(abs(m.flatten())))
pairs=[]
for t in [2,7,10,16,22,27,34,38,43,48,52,57,63,69,73,77]:
 if (t+2)*sr>len(x):continue
 u=x[t*sr:(t+2)*sr,:];v=m[t*sr:(t+4)*sr,:]
 c=correlate(v[:,0],u[:,0],mode='valid',method='fft')
 delay=np.argmax(c);contrast=v[delay:delay+len(u)]
 p=np.corrcoef(contrast.ravel(),u.ravel())[0,1]
 error=delay/sr-(22./30.+(.5 if t>15 else 0))
 pairs.append([t,delay,int(1000*error),p,np.sqrt(np.sum(contrast*contrast)/np.sum(u*u))])
np.savetxt(ana/(test+'_audio.csv'),pairs,delimiter=',',fmt=['%d','%d','%d','%.6f','%.4f'],header='time,offset_samples,error_ms,corr,ratio',comments='')
print(np.array(pairs).round(5))
assert np.min(np.array(pairs)[:,3])>.90 and max(abs(np.array(pairs)[:,2]))<=50

