"""天枢 / The Turning Sky. An original score and foley, composed to the real gate reads.
No samples or external soundfonts. All times are in seconds. Stereo, 48 kHz.
Usage: python Pipeline/Art/score.py [score|effects|room|all]
"""
from pathlib import Path
import os, sys, math, time
import numpy as np
from numpy import sin, pi, cos, exp, tanh
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly, sosfiltfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.io import wavfile
out = Path(os.environ.get("QIN_BULK", "D:/QinForge"))/'Art/Sound'
out.mkdir(parents=True,exist_ok=True)
log=out.parent.parent/'Work/Measurements'
log.mkdir(parents=True,exist_ok=True)
sr=48000
tau=2*pi
rng=np.random.default_rng(36077)
U=rng.uniform
def n(length): return round(length*sr)
def grid(length):return np.arange(n(length),dtype=np.float64)/sr
def rms(x):return (np.mean(x*x)+1.e-20)**.5
def norm(x):return x/max(1.e-7,np.max(abs(x)))
def env(t,*points):
    return np.interp(t,points[::2],points[1::2])
def ramp(t,a,b):
    h=np.clip((t-a)/(b-a),0.,1.)
    return h*h*(3-2*h)
def window(t,a,d):
    return ramp(t,0,a)*ramp(t,t[-1],t[-1]-d)
def note(m):return 440.*2**((m-69)/12)
def cents(c):return 2**(c/1200)
def angle(f):return tau/sr*np.cumsum(f)
def filt(y,low=0,hi=0,order=2):
    if not low and not hi:return y
    mode='bandpass' if low and hi else 'highpass' if low else 'lowpass'
    cut=[low,hi] if low and hi else (low or hi)
    return sosfilt(butter(order,cut,btype=mode,fs=sr,output='sos'),y,axis=0)
def noise(t,lo,hi):
    a=filt(rng.standard_normal(len(t)),lo,hi)
    return a/rms(a)
def roam(t,rate):
    times=np.arange(0,t[-1]+2/rate,1/rate)
    return np.interp(t,times,rng.normal(0,1,len(times)))
def smooth(t,rate):return .65*roam(t,rate)+.35*roam(t,rate*2.4)
def pluck(pitch,dur=4.,glide=0,at=.57,attack=.004,pick=.227,bright=1.):
    # A stiff, wound string rings into two wooden body modes.
    t=grid(dur);f=note(pitch)
    c=16*exp(-t*54.)+1.12*roam(t,4.8)
    c+=glide*(.38*ramp(t,at-.18,at+.02)+.62*ramp(t,at,at+.27))
    c+=(4.*sin(tau*5*t)+2.3*sin(tau*3.8*t))*ramp(t,.38,1.29)
    th=angle(f*cents(c))
    a=np.zeros_like(t)
    pick+=U(-.017,.017)
    for h in range(1, min(24,int(8500/f))):
        v=sin(pi*pick*h)/(h**1.25)*bright**min(h-1,4)
        lp=exp(-t*(.65+.119*h+.00042*f+h*h*.015))
        a+=v*cos(th*h*(1.+.000052*h*h)+U(-.14,.14))*lp
    b=filt(a,175,245)+.48*filt(a,320,438)+.22*filt(a,570,656)
    p=.075*exp(-t*72)*noise(t,1560,5200)+.048*exp(-t*36)*noise(t,312,915)
    if glide:
        p+=.012*exp(-((t-at-.1)*7.)**2)*noise(t,1365,2270)
    a+=.54*b+.041*sin(tau*127*t)*exp(-t*17)+p
    return norm(a*window(t,attack,.23))
def bronze(pitch,dur=8.,size=1.):
    # Slow doublets and a more brittle upper crown.
    t=grid(dur);f=note(pitch);x=np.zeros_like(t)
    for h,v,decay in [(0.502,.31,.55),(1.,1.,.38),(1.006,.46,.47),(1.201,.295,.63),
                      (1.493,.245,.46),(2.001,.427,.69),(2.013,.23,.63),(2.519,.14,.95),
                      (2.72,.125,.87),(2.996,.076,1.25),(3.59,.088,1.67),(4.81,.22,2.6),
                      (5.343,.072,2.3),(6.117,.073,3.1),(7.25,.044,3.6),(8.053,.04,5.6)]:
        if f*h>14400:continue
        x+=v*exp(-t*decay/size)*sin(tau*(h*f*t+.005*sin(t*3))+U(-pi,pi))
    x+=.12*noise(t,600,3400)*exp(-t*51)+.22*noise(t,110,360)*exp(-t*18.)
    return norm(x*window(t,.006,.34))
def hide(drum=58.,stick=.54,dur=2.82):
    t=grid(dur)
    th=angle(drum*(1.+.56*exp(-t*25)+.068*exp(-t*5)))
    x=sin(th)*exp(-t*3.8)+.14*sin(.71*th)*exp(-t*1.59)
    for ratio,vol,dec in [(1.57,.51,6.2),(2.132,.4,9.8),(2.284,.21,8.5),(2.91,.17,13.5),(3.78,.07,17.5),(4.91,.11,16)]:
        x+=vol*sin(th*ratio+U(-.5,.5))*exp(-t*dec)
    x+=.16*noise(t,52,150)*exp(-t*5.)
    x+=stick*(.4*noise(t,358,1500)*exp(-t*55)+.24*noise(t,1300,6700)*exp(-t*98))
    return norm(tanh(x*.97)*window(t,.0022,.23))
def knock(pitch=1.):
    t=grid(.72)
    v=(sin(tau*475*t*pitch)*exp(-t*17.8)+.48*sin(tau*1373*t*pitch)*exp(-t*33.)
       +.21*sin(tau*2371*t*pitch)*exp(-t*46)+.54*noise(t,560,4310)*exp(-t*74))
    return norm(v*window(t,.0017,.03))
def breath(pitch,dur,flourish=0,amount=1.):
    t=grid(dur);f=note(pitch)
    # Distant solo: breath starts before the pitch, vibrato grows toward the tail.
    b=ramp(t,0,min(.34,dur*.31))
    c=-70*exp(-t*16.3)+smooth(t,7.3)*4.3+3.4*roam(t,1.6)
    c+=13.*ramp(t,.19,.85)*sin(tau*4.98*t+.53*roam(t,1.6))
    c+=flourish*(ramp(t,.14,.22)-ramp(t,.242,.32))
    c-=59.*ramp(t,t[-1]-.23,t[-1])
    ph=angle(f*cents(c))
    air=.11*noise(t,1675,3700)+.16*noise(t,740,1320)+.055*noise(t,3610,7260)
    x=sin(ph)+(.32+.082*roam(t,8))*sin(2*ph+.35)+.117*sin(3*ph+.54)+.048*sin(4*ph-.13)
    x=b*x*(1.+.044*roam(t,8.4)+.076*roam(t,2.3))+.26*amount*air*(1.+1.18*(1.-b))
    return norm(x*window(t,.07,min(.43,dur*.33)))
def bow(pitch,dur,attack=.97,release=.94,edge=.85,scoop=0.,vibes=.94,section=3):
    # Separate string desks with independent bow drift and scattered overtones.
    t=grid(dur);f=note(pitch)
    x=np.zeros_like(t)
    for j in range(section):
        q=U(.74,1.27)
        c=smooth(t,5.)*2.8+smooth(t,.8)*3.2+U(-6.4,6.4)+scoop*exp(-t*3.11)
        c+=vibes*U(3.1,9.6)*sin(tau*U(4.1,5.54)*t+roam(t,2.3)+U(0,tau))*ramp(t,.14,.77)
        th=angle(f*cents(c))+U(-pi,pi)
        body=sin(th)+.514*sin(2*th+.84)+.23*sin(3*th+.24)+.123*sin(4*th+.4)
        texture=.152*sin(5*th+1.24)+.08*sin(6*th-.67)+.063*sin(7*th)+.056*sin(9*th+1.02)
        v=(.84+.075*roam(t,2.4)+.048*roam(t,7.3))*window(t,attack*q,release/q)
        x+=v*(body+edge*texture)
    x+=section*.028*edge*noise(t,780,2370)*window(t,attack*.75,release)
    x=(x+.43*filt(x,290,404)+.245*filt(x,614,759)+.26*filt(x,1510,2631))
    return x/(3.42*rms(x))
def brass(pitch,dur):
    t=grid(dur);f=note(pitch)
    vel=(1.+roam(t,3)*.043)*window(t,.58,.57)
    x=0.
    for j in range(3):
        th=angle(f*cents(U(-6.,6.)+3.72*roam(t,4.)-65.*exp(-t*5.5)))
        ph=th+U(-pi,pi)
        y=sin(ph)+.74*sin(2*ph-.71)+vel*(.36*sin(3*ph+.5)+.26*sin(4*ph+1.1))
        y+=vel**2*(.18*sin(5*ph)+.14*sin(6*ph+2.2)+.094*sin(7*ph)+.048*sin(9*ph))
        x=x+y
    return norm((x+.017*noise(t,1320,3000))*vel)


def cloth(dur=.59):
    t=grid(dur);z=t/dur
    a=noise(t,114,470); edge=noise(t,480,1730); grit=noise(t,1900,6120)
    p=sin(47*t+smooth(t,6.5))**2
    v=(.53+.21*p)*np.maximum(0.,1.+.34*smooth(t,23))
    x=window(t,dur*.32,dur*.68)*v*(a+.33*edge+.091*grit)
    for moment,width,v in [(.26,.1,.4),(.51,.03,.8),(.548,.024,.69),(.65,.052,.47),(.76,.022,.42)]:
        x+=v*exp(-((z-moment+U(-.018,.018))/width)**2)*(.78*a+.49*edge+.23*grit)
    return norm(x*window(t,.035,.083))
def swell(dur=2.,lo=1.,grit=.19):
    t=grid(dur);x0=t/dur
    body=noise(t,47*lo,179*lo)+.39*noise(t,188*lo,547*lo)
    air=noise(t,643*lo,3490*lo)*(.76+.24*smooth(t,14))
    v=env(x0,0.,0.,.18,.22,.42,.64,.584,1.,.75,.32,1.,0.)
    return norm(v*v*(body+air*grit*v)*(.9+.091*smooth(t,8.)))
def airbed(dur):
    t=grid(dur);x=np.zeros((len(t),2))
    common=noise(t,36.,108.)
    for j in range(2):
        tide=.68+.18*roam(t,.36)+.084*roam(t,2)
        body=.54*common+.79*noise(t,96.,275.)+.19*noise(t,310.,735.)
        hiss=(.16*noise(t,714.,1216.)+.094*noise(t,1170.,3660.)+.052*noise(t,3880.,9650.))
        hiss*=.85+.28*roam(t,11.)+.19*roam(t,31.)
        x[:,j]=body*tide+hiss*(.32+tide*tide)
    return x/(4.93*rms(x))
def smoke(dur):
    t=grid(dur)
    k=np.maximum(0,.52+.42*roam(t,14.5)+.27*roam(t,77.))
    x=(noise(t,220.,620.)+.45*noise(t,650.,1230.)+.15*noise(t,1170.,5330.))*k
    for _ in range(int(dur*18)):
        a=rng.integers(0,max(1,len(t)-2150))
        tt=t[:2050];x[a:a+2050]+=U(1.1,5.)*noise(tt,1250.,5790.)*exp(-tt*U(80,296))
    return norm(x*window(t,.5,.65))
def reverb(dur,decay,chan):
    t=grid(dur)
    ir=(.63*noise(t,154.,1600.)*exp(-t*1.23*decay)+noise(t,1750.,5100.)*exp(-t*2.34*decay)*.2
        +noise(t,78.,385.)*.53*exp(-t*decay)) * ramp(t,.037,.159)
    ir*=1./np.sqrt((ir*ir).sum())
    for i,m in enumerate([.039,.056,.082,.097,.121,.162,.181,.247,.286,.438]):
        ir[n(m+chan*U(-.004,.004)+U(-.001,.001))]+=U(.31,.58)*(-.89)**i
    return filt(ir,86,6180)
class Stage:
    def __init__(self,dur):
        self.length=dur;self.mix=np.zeros((n(dur),2));self.send=self.mix.copy()
    def add(self,when,y,gain=1.,pan=0.,depth=.3):
        offset=n(when)
        skip=max(0,-offset);offset=max(0,offset)
        N=min(len(self.mix)-offset,len(y)-skip)
        if N<=0:return
        y=y[skip:skip+N]
        pair=np.array([math.cos((1+pan)*pi*.25),math.sin((1+pan)*pi*.25)])
        a=(y[:,None] if y.ndim==1 else y)*pair*gain
        self.mix[offset:offset+N]+=a
        self.send[offset:offset+N]+=depth*a
    def space(self):
        x=self.mix.copy()
        for j in range(2):
            cmd=.81*self.send[:,j]+.42*self.send[:,1-j]
            ir=reverb(4.78,1.58,j)
            wet=fftconvolve(cmd,ir)
            x[:,j]+=.169*wet[:len(x)]
        return x
def master(x,name,ceiling=.835,power=.109,edge=.015,loop=0.):
    x=filt(x,27,18500)
    x+=.27*filt(x,684,2201)+.23*filt(x,2440,7720)
    if name in ("SW_Tianshu","SW_Epoch","SW_River"):
        x=sosfiltfilt(butter(2,18700,fs=sr,output="sos"),x,axis=0)
        def band(a,b):return sosfiltfilt(butter(2,[a,b],fs=sr,btype="bandpass",output="sos"),x,axis=0)
        x+=.15*band(34,83)-.156*band(182,296)+.51*band(743,4460)+.71*band(2460,12460)
    if loop:
        cross=n(loop)
        alpha=.5-.5*cos(np.linspace(0,pi/2,cross)*2.)
        x[:cross]=x[:cross]*np.sqrt(alpha[:,None])+x[-cross:]*np.sqrt(1.-alpha[:,None])
        x=x[:-cross]
    else:
        t=np.arange(len(x))/sr;x*=window(t,edge,max(.018,edge*1.7))[:,None]
    # Linked, anticipatory stereo compression preserves front-to-back contrast.
    x=x*(power/rms(x))
    peaks=maximum_filter1d(np.abs(x).max(axis=1),n(.12))
    gain=(1.+(peaks/(ceiling*.73))**4)**(-.19)
    gain=uniform_filter1d(gain,n(.084))
    x*=gain[:,None]
    x=ceiling*tanh(x/ceiling)
    dither=(rng.random(x.shape)-rng.random(x.shape))
    data=np.round(x*32767+dither).astype(np.int16)
    wavfile.write(out/(name+'.wav'),sr,data)
    print(name,'seconds',len(data)/sr,'RMS %.2f dB / peak %.2f dB / LR %.3f'%(20*np.log10(rms(x)),20*np.log10(np.max(abs(x))),np.corrcoef(x.T)[0,1]),flush=True)
def bed(stage,dur,distant=1.):
    put=stage.add
    put(0.,airbed(dur),.235*distant,0.,0.)
    for moment in np.arange(-4.,dur,5.12):
        put(moment+U(.14,1.),swell(U(5.4,9.),U(.74,1.41),.14),U(.14,.27)*distant,U(-.54,.54),.23)
    for t in np.arange(.083,dur,1.24):
        if rng.random()<.4:continue
        put(t+U(0,.71),cloth(U(.43,1.1)),U(.033,.132)*distant,U(-.88,.88),.38)
    for t in np.arange(-.112,dur,.34):
        if rng.random()<.55:continue
        put(t+U(0,.25),knock(U(.29,.64)),U(.014,.047)*distant,U(-1.,1.),.64)
def room():
    global rng
    rng=np.random.default_rng(7721)
    stage=Stage(41.)
    bed(stage,41.,1.);put=stage.add
    for t,p,d,v,pan in [(-2.,38,11.,.07,-.25),(4.,33,16.,.08,.42),(12.,41,10.,.077,-.26),
                         (19.,36,14.,.092,.28),(24.,33,12.,.061,-.42),(32.,38,11.,.059,.47)]:
        put(t,bow(p,d,3.,3.1,.36),v,pan,.64)
    for t,p in [(3.4,62),(11,69),(24,57),(29.18,60)]:
        put(t,bronze(p,6.,.6),U(.032,.075),U(-.56,.56),.9)
    put(3.,smoke(32.),.066,.66,.17)
    master(stage.space(),'SW_Court',.34,.056,loop=5.)
def effects():
    global rng
    rng=np.random.default_rng(4306)
    for name,dur,y,depth,ceiling,power in [
        ('Cloth',1.32,cloth(.52),.38,.66,.091),('Stone',.92,knock(.85),.42,.56,.037),
        ('Tap',2.2,pluck(62,1.55),.47,.5,.066),('Seal',3.63,bronze(62,3.52,.455),.61,.76,.098),
        ('Order',3.47,hide(58,.52),.68,.9,.107),('Wind',2.38,swell(1.97,1.4,.236),.3,.64,.093),
        ('Alert',1.39,knock(.56),.38,.55,.047)]:
        stage=Stage(dur)
        stage.add(.003,y,1.,0.,depth)
        if name=='Order':
            stage.add(.053,hide(72,.92),.39,.33,.71)
            stage.add(.14,bronze(45,3.1,.48),.32,-.33,.84)
        if name=='Alert':stage.add(.118,knock(.51),.78,0.,.36)
        if name=='Seal':stage.add(.138,pluck(69,2.5),.28,-.31,.47)
        master(stage.space(),'SW_'+name,ceiling,power,edge=.003)


def score():
    global rng
    rng=np.random.default_rng(680014)
    stage=Stage(80.)
    put=stage.add
    bed(stage,80.,.72)
    print("01/05 - court and flags",flush=True)
    # Wind through the observatory, resin, two rattling bearings, stone footfalls,
    # armour shifting, cloth and a swell in the ranks after the command.
    for t,d,l,g,p in [(2.75,5.82,.56,.44,-.39),(6.22,4.81,.74,.32,.31),(12.9,4.25,.94,.21,-.28),
                       (20.14,5.39,1.24,.36,.44),(22.68,6.12,.87,.42,-.41),(27.36,3.22,1.61,.26,.34),
                       (39.86,4.35,.81,.35,-.38),(42.39,4.33,.56,.51,.12),(44.14,4.04,.84,.51,.32),
                       (46.09,4.31,1.34,.5,-.28),(48.81,2.69,1.14,.34,.68),(57.39,4.3,.56,.38,.08),
                       (60.13,6.28,1.4,.37,-.17),(63.53,5.23,.59,.48,.56),(69.29,2.88,.96,.57,-.14),
                       (71.31,6.23,.72,.37,.19)]:
        put(t,swell(d,l,.214),g,p,.48)
    for t in [.24,1.,1.81,2.57,3.22,4.03,4.87,5.6,6.33]:
        v=U(.051,.134)
        put(t,knock(.615+U(-.04,.025)),v,-.39,.52)
        put(t+.077,knock(1.31),v*.5,.25,.49)
    put(.1,smoke(6.2),.071,.63,.17);put(11.8,smoke(6.5),.144,-.46,.23)
    put(12.,smoke(5.87),.123,.52,.21)
    put(75.,smoke(4.94),.053,.56,.21)
    for t in np.arange(12.12,17.53,.75):
        put(t+U(-.06,.07),hide(U(73.,107.),.76,.74),U(.057,.122),U(-.2,.25),.49)
    for a,b,k in [(1.,5.,4),(12.,18.,8),(18.,22.84,7),(22.81,28.2,39),(28.31,32.31,6),(33.,40.5,19),(42.,45.,5),(46.31,50.39,14),(71.,78.,6)]:
        for t in U(a,b,k):
            put(t,cloth(U(.38,.84)),U(.056,.157),U(-.96,.96),.25)
    for t in U(18.91,22.78,15):
        put(t,knock(U(1.6,3.24)),U(.014,.058),U(-.26,.45),.13)
    for t,d,g,p in [(27.96,.72,.49,.17),(30.43,.56,.275,.29),(33.94,.57,.55,-.21),
                     (34.,.72,.39,.62),(34.37,.61,.46,.61),(37.58,.74,.57,.59),
                     (42.12,1.52,.236,-.42),(43.21,1.27,.31,-.34),(73.,.97,.197,-.49)]:
        put(t,cloth(d),g,p,.27)
    print("02/05 - strings",flush=True)
    def floor(t,span,chord,volume,attack=1.42,release=1.24,edge=.66):
        vols=[1.,.674,.449,.398,.22,.19]
        pans=[.094,-.52,.42,-.24,.56,-.66]
        for i,p in enumerate(chord):
            if p==0:continue
            put(t+U(-.122,.152),bow(p,span,attack,release,edge,scoop=U(-28,4),vibes=.65,section=(2 if i<2 else 3)),vols[i]*volume,pans[i],.59)
    floor(-1.37,8.8,[38,45,50,57],.31,2.4,2.72)
    floor(4.2,9.7,[26,38,45,57,60],.464,2.86,2.08)
    floor(10.52,8.96,[29,36,41,48,53],.388,1.95,2.04)
    floor(16.84,7.86,[33,40,45,52],.242,2.1,1.45,.44)
    floor(21.64,7.26,[26,38,45,50,57],.468,1.9,1.17)
    floor(26.82,7.36,[36,43,50],.232,1.37,1.66)
    floor(31.71,6.69,[38,45,50],.174,1.6,1.49)
    floor(36.64,7.56,[33,45,52,57],.255,2.3,1.66)
    floor(39.57,6.02,[38,45,50,57,62],.374,3.5,.796)
    floor(44.72,6.73,[26,38,45,50,57],.52,.53,2.08,.88)
    floor(49.69,6.83,[29,41,48,53],.232,1.64,1.76)
    floor(54.32,5.84,[33,45,52],.283,1.82,1.03)
    floor(58.45,5.69,[26,38,45,50,57,62],.54,1.39,1.5,1.12)
    floor(62.,5.62,[29,41,48,53,60,65],.49,1.18,1.79,1.08)
    floor(65.18,6.42,[36,43,48,55,62,67],.456,1.48,1.48,.99)
    floor(69.8,8.85,[26,38,45,50,57,62],.482,1.41,4.03)
    floor(74.,6.,[38,45,50],.174,1.23,2.46,.49)
    for t,p,d,v,pan in [(5.11,45,5.79,.247,-.14),(5.67,50,6.,.21,.41),(11.78,41,4.8,.176,-.38),
                        (22.,38,4.87,.174,.38),(22.42,45,3.68,.154,-.31),(41.68,45,3.48,.267,-.155),
                        (42.41,52,2.6,.184,.32),(44.8,38,5.16,.279,.29),(45.,50,4.83,.227,-.19),
                        (59.5,45,3.42,.219,-.49),(62.36,48,3.81,.216,.35),(65.85,55,4.77,.267,-.33),
                        (66.52,48,4.54,.27,.17),(70.71,50,4.24,.26,.31),(70.73,38,5.56,.207,-.35)]:
        put(t,brass(p,d),v,pan,.83)
    print("03/05 - melody",flush=True)
    # Gong scale over a low D, a plucked fifth rising to C. The reed and bowed
    # responses return up an octave as the last byte crosses the field.
    def z(t,p,d=3.5,v=.42,glide=0.,pan=-.23,at=.59):
        put(t,pluck(p,d,glide,at,bright=U(.947,1.102)),v,pan+U(-.102,.102),.58)
    z(.84,50,5.62,.52,-13.)
    z(2.62,57,3.81,.46,290.,-.17,.63)
    z(4.43,55,2.71,.35);z(4.88,57,3.02,.355)
    z(6.53,38,6.,.52);z(6.592,50,3.8,.42);z(6.67,57,3.4,.26)
    z(9.21,60,2.73,.26,-282.,-.36,.41)
    z(12.09,53,4.19,.43);z(12.16,60,3.66,.29)
    z(14.33,55,3.5,.32,-194.)
    z(16.79,48,3.,.32,194.)
    z(18.23,45,4.69,.466,-5.)
    z(19.993,57,2.57,.371);z(21.26,60,2.5,.281,190.,-.24,.41)
    z(22.98,50,4.56,.44);z(23.053,57,3.78,.34)
    z(25.21,53,3.39,.33);z(26.51,48,2.24,.33,195.,.09,.43)
    for t,p,d,v,orn in [(7.22,69,2.68,.22,0),(9.58,72,1.,.238,-290),(10.37,69,1.26,.21,0),
                        (11.63,67,2.04,.22,0),(13.4,65,1.27,.23,200),(14.27,62,2.843,.28,0),
                        (18.53,64,1.14,.174,0),(19.47,62,2.26,.226,0),
                        (27.97,62,1.86,.192,0),(29.52,65,1.2,.216,0),(30.44,67,1.95,.197,-200),
                        (63.14,69,2.31,.21,0),(65.08,72,1.11,.245,-300),(65.88,74,2.7,.31,0),
                        (68.17,79,1.78,.256,0),(69.61,76,1.4,.218,0),(70.71,74,3.72,.224,-195),
                        (75.24,69,2.69,.122,0)]:
        put(t,breath(p,d,orn,1.26),v,.238,.901)
    for t,p,d,g in [(21.92,57,2.52,.19),(24.,60,1.31,.17),(24.94,62,2.1,.21),(26.69,57,1.95,.14),
                    (40.62,52,2.22,.253),(42.32,57,2.69,.278),(44.7,62,2.48,.31),(46.85,60,2.19,.26),
                    (48.68,57,1.9,.23),(58.43,57,2.48,.196),(60.61,60,1.06,.198),(61.38,62,1.59,.236),
                    (62.63,65,2.,.225),(64.24,67,1.93,.257),(65.82,69,1.57,.277),(67.04,67,2.12,.26),
                    (68.78,65,2.38,.282),(70.87,62,4.17,.248)]:
        put(t,bow(p,d,.39,.49,1.2,scoop=-62.,vibes=1.24),g,-.34,.876)


    z(31.72,50,2.46,.272)
    z(33.25,50,2.26,.31,pan=-.32);z(33.862,57,2.65,.29,pan=.15);z(34.93,53,2.5,.39,-280.,.48)
    z(37.25,50,1.87,.33,pan=-.17);z(37.57,57,2.84,.29,pan=.11);z(38.26,62,2.74,.396,pan=.42)
    z(40.04,45,3.5,.44);z(41.17,50,4.,.455);z(42.29,57,2.53,.36,291.)
    z(45.,38,6.,.62);z(45.058,50,4.,.46);z(45.135,57,2.62,.37)
    z(47.904,48,2.8,.45,209.);z(49.18,57,1.67,.267)
    z(50.57,53,2.5,.21);z(51.05,48,2.38,.19)
    # The sum bits and every carry are read directly from the same eight pairs.
    carry=0
    for j,p in enumerate([50,57,60,57,55,60,57,45]):
        t=52.+j*.94
        total=((13>>j)&1)+((29>>j)&1)+carry;carry=total>>1
        pan=.49-.14*j
        put(t,knock(.638+(.222 if total%2 else 0)),.369,pan,.24)
        z(t+.024,p,1.796,.421 if total%2 else .346,pan=pan)
        if carry:put(t+.234,knock(1.826),.228,pan-.084,.218)
    z(59.523,38,6.,.591);z(59.57,50,4.93,.427);z(59.64,57,3.73,.39)
    z(61.4,62,3.7,.32,-190.);z(63.29,53,3.8,.452);z(64.218,57,2.76,.35)
    z(65.16,60,3.91,.36);z(66.5,48,4.5,.45);z(67.46,55,2.71,.31,190.)
    z(69.61,60,2.17,.438,-245.);z(70.46,45,4.,.412)
    z(71.007,50,5.,.48);z(71.083,57,4.,.398);z(71.17,62,2.58,.327)
    z(73.01,62,3.1,.293,-10.,.15);z(74.49,57,2.82,.225,pan=.11)
    z(75.89,50,4.11,.324,-10.,-.157)
    print("04/05 - skin, wood and bronze",flush=True)
    for t,p,g,pan,size in [(.34,50,.473,-.063,1.13),(4.41,74,.122,.23,.44),(6.506,38,.587,.085,1.61),
                           (12.015,53,.267,-.39,.94),(18.117,57,.29,.25,.81),(22.971,50,.347,-.26,1.11),
                           (28.125,60,.24,.38,.69),(32.012,62,.165,-.3,.33),(35.16,57,.174,.28,.41),
                           (38.458,62,.269,.35,.56),(40.93,45,.42,-.163,.8),(44.967,38,.723,.06,1.3),
                           (45.115,50,.291,.42,.8),(50.543,65,.171,.28,.44),(59.53,50,.475,.164,1.42),
                           (63.28,53,.264,-.36,.79),(66.57,48,.413,.22,1.12),(71.0,38,.565,.13,1.42),
                           (73.013,62,.43,.045,1.25),(75.889,74,.105,-.33,.78)]:
        put(t,bronze(p,8.,size),g,pan,.73)
    def hit(t,g,lo=52.,multi=True):
        put(t,hide(lo,.66),g,U(-.116,.116),.66)
        if multi:
            put(t+U(.021,.049),hide(lo*1.344,.92),g*.572,-.48,.83)
            put(t+U(.032,.074),hide(lo*1.108,.79),g*.545,.52,.91)
    for t,v in [(2.61,.18),(4.86,.31),(6.496,.91),(9.234,.39),(11.936,.597),(15.07,.347),
                (17.98,.36),(21.572,.278),(22.97,.78),(25.349,.448),(27.913,.321),
                (31.927,.18),(33.03,.165),(35.,.252),(38.23,.348),(40.985,.44),(42.31,.352),
                (43.653,.57),(44.981,1.04),(46.44,.533),(47.9,.76),(49.338,.489),(50.513,.28),
                (51.99,.319),(53.858,.219),(55.746,.311),(57.637,.45),
                (59.51,1.02),(61.385,.75),(63.26,.94),(65.16,.734),(66.493,.94),
                (68.39,.659),(69.786,.358),(70.98,.92),(73.008,.49),(75.894,.222)]:
        hit(t,v,U(45.,58.))
    for a,b,step,g in [(5.48,6.43,.181,.31),(12.12,17.41,.748,.21),
                        (22.04,22.97,.231,.39),(23.5,27.72,.596,.34),(41.62,43.61,.66,.39),
                        (43.78,44.77,.118,.414),(45.52,50.238,.724,.34),(58.704,59.51,.116,.46),
                        (59.98,65.9,.47,.457),(66.91,70.62,.47,.399)]:
        for i,t in enumerate(np.arange(a,b,step)):
            pos=(t-a)/(b-a)
            put(t+U(-.016,.017),hide(U(74.,109.),1.,1.19),g*(.34+.66*pos),
                U(.28,.52)*(-1 if i%2 else 1),.64)
    print("05/05 - stereo room",flush=True)
    final=stage.space();t=grid(80.)
    final*=window(t,.655,3.18)[:,None]
    master(final,'SW_Tianshu',.932,.131)
if __name__=='__main__':
    task=sys.argv[1] if len(sys.argv)>1 else 'all'
    if task in ['effects','all']:effects()
    if task in ['room','all']:room()
    if task in ['score','all']:score()

