"""The Valley Answers. Original 80s through-composed stereo score at 48 kHz.
Percussion events in movement III are indexed by the source processor clock.
No external samples. Run from the QinArray project.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Art'))
import score as s
from score import (np,n,grid,norm,rms,env,angle,roam,ramp,window,cents,note,exp,tau,sin,
    filt,hide,knock,cloth,brass,breath,bronze,bow,pluck,swell,smoke,bed)
s.rng=np.random.default_rng(47293)
s.U=U=s.rng.uniform
s.out=Path(sys.argv[1])
assert s.out.is_dir() and not (s.out/'Valley.wav').exists()
m=s.Stage(80)
add=m.add
def choir(pat,p,d,pan,g):
    t=grid(d)
    x=np.zeros_like(t)
    for i in range(5):
        phase=angle(note(p)*cents(roam(t,1.3)*4.4+roam(t,8.5)*2.7+U(-7,7)
            +sin(U(4.65,5.55)*tau*t+U(0,6))*6-58*exp(-9.*t)))+U(0,tau)
        raw=np.tanh(1.52*(2*np.mod(phase/tau,1)-1))
        x+=.56*sin(phase)+.12*sin(2*phase)+.07*sin(phase*3)
        for lo,hi,weight in [(276,488,.95),(535,762,1.54),(870,1310,.88),(2210,3370,.36)]:
            form=U(.96,1.04)
            x+=weight*filt(raw,lo*form,hi*form,2)
    x*=window(t,min(1.,d*.36),min(1.58,d*.39))
    add(pat,x/(3.3*rms(x)),g,pan,1.32)
def deep(at,g,p=48.5):
    add(at,hide(p,.97),g,0,.98)
    add(at+.028,hide(p*1.46,.69),.51*g,-.26,1.08)
    add(at+.074,hide(p*2.13,.42),.29*g,.42,.88)
    add(at-.18,swell(.46,.85,.21),.16*g,-.1,.8)
def bell(t,p,g):
    add(t,bronze(p,min(7.5,80-t),.71),g,-.12,1.16)
    add(t+.019,pluck(p+12,3.33,bright=1),g*.33,.45,.66)
def strings(t,d,p,g,a=1.3,r=1.38):
    for j,key in enumerate(p):
        add(t+U(-.07,.07),bow(key,d,a,r,.85,-11,.87,2 if j<2 else 3),
            g*[1,.74,.59,.41,.25][j],[0,-.41,.52,-.31,.08][j],.71)
def wind(end,d,g,pan):
    add(end-d*.73,swell(d,1.2,.47),g,pan,.56)
print('I  Beyond the gate',flush=True)
bed(m,80,.72)
deep(.69,.84,46.2)
bell(.94,50,.34)
strings(.01,6.41,[26,38,45,62],.226,1.59,1.68)
strings(3.99,6.78,[34,41,50,57],.27)
strings(8.05,6.04,[36,43,55,64],.32)
strings(12.23,4.1,[33,45,52],.25)
for t,p,d in [(1.04,50,2.03),(3.26,57,1.4),(4.71,62,3.3),(8.68,65,1.57),(10.41,67,1.3),(11.92,62,2.48)]:
    add(t,breath(p,d,160 if d>2.4 else 0),.167,-.37,1.14)
for t,g in [(2.65,.37),(4.75,1.03),(6.75,.49),(7.75,.42),(8.75,1.08),(11.25,.51),(13.25,.79)]:
    deep(t,g)
wind(2.97,2.3,.48,.17);wind(4.98,2.8,.41,-.22);wind(8.85,2.5,.34,.26)
add(8.78,smoke(4.5),.25,.73,.47)
for t in [8.87,10.55,11.37,12.15,14.26]:
    add(t,cloth(.84),.29,U(-.62,.62),.45)
bell(13.26,57,.37)
add(13.3,bronze(45,2.41)[::-1],.27,.18,.92)
print('II  A flag',flush=True)
strings(15.26,9.06,[38,45,57],.165,1.3,1.6)
for t,p,g in [(15.86,50,.42),(16.78,57,.22),(17.81,60,.27),(20.82,57,.235),(21.67,45,.34),(22.72,50,.49),(24.44,62,.33),(25.84,65,.21)]:
    add(t,pluck(p,3.96,glide=175 if p==60 else 0),g,U(-.32,.31),.57)
for t,pan in [(16.4,-.22),(18.33,.19),(21.67,-.08),(22.2,.5),(22.41,.68),(24.26,.54)]:
    add(t,cloth(.8),.43 if t>21 else .21,pan,.37)
    if t>21:add(t+.152,knock(.68),.17,pan,.44)
bell(24.41,50,.48)
strings(23.84,5.59,[26,45,53,62],.28,1.97,1.12)
strings(27.23,5.07,[34,41,50,57,65],.34)
strings(30.13,4.2,[33,40,52,57],.27,1.,1.)
wind(27.93,3.31,.42,.28)
deep(28.,.78)
for j in range(12):
    add(28+j*.25,hide(96-j*2,1.12,1.39),[.41,.12,.23,.09][j%4],(-1)**j*.38,.91)
wind(31.,1.67,.55,-.21);bell(31.015,53,.33)
add(32.12,cloth(2.03),.47,-.35,.47)
add(31.73,bronze(57,3.17,.51)[::-1],.24,.15,1.)
print('III  Eight pulses, fifty rows',flush=True)
for start,span,p in [(34.,5.2,[26,38,45,53,62]),(37.47,5.15,[34,41,50,57,65]),(40.84,4.79,[36,43,48,55,64]),
    (43.98,4.66,[33,40,52,57,64]),(46.71,5.04,[26,38,50,57,65]),(49.74,4.66,[34,41,50,57,65]),
    (52.81,4.09,[36,43,48,55,64]),(55.19,5.18,[26,38,45,53,62]),(58.92,4.54,[34,41,50,57,65]),
    (61.11,5.1,[26,38,45,52,62])]:
    strings(start,span,p,.43,1.08,1.17)
for t,p,d,g in [(34.18,38,4.51,.62),(34.43,45,3.55,.41),(37.83,41,2.5,.47),(39.29,50,2.61,.39),(41.16,43,2.91,.38),
    (44.54,45,3.53,.42),(47.21,50,3.97,.48),(50.,53,2.98,.47),(52.66,55,3.93,.47),(55.61,50,4.43,.39),(58.99,53,3.45,.53),(61.08,50,3.88,.51)]:
    add(t,brass(p,d),g,U(-.38,.32),.92)
for t,g in [(34.56,1.19),(35.57,.51),(36.59,.58),(38.,1.13),(39.,.54),(39.78,.52),(40.55,.65),(41.5,.77),(47.5,1.24),(50.5,1.43),(53.5,.93),(56.,1.06),(59.31,1.09),(61.73,1.49)]:
    deep(t,g,U(44.,54.))
for i,p in enumerate([50,53,57,62,60,57,55,53]):
    at=41.5+(.5+.94*i)/1.5
    add(at,hide(58+3*i,1.33),.77,-.15,.9)
    add(at,pluck(p,1.98),.48,.51-.142*i,.56)
    add(at+.282,knock(1.27),.18,-.53+.14*i,.47)
for i in range(32):
    at=47.5+i*.265625
    add(at,hide(U(61,99),1.22,1.2),[.51,.18,.34,.24][i%4],(-1)**i*U(.2,.58),.77)
for i in range(50):
    for at0,side in [(56.125,1),(59.33,-1)]:
        if (i%2==1 and i%5):continue
        at=at0+i*.0595
        add(at,knock(.57+i*.014),.154,side*(i/50.-.5),.76)
        if i%5==0:add(at,hide(60+i,.8,1.11),.39,-side*.31,.89)
wind(38.,2.43,.54,-.39);wind(41.51,1.86,.52,.28);wind(49.91,4.77,.69,.01);wind(56.1,2.86,.61,.18)
for pat,p,d,g in [(46.8,57,4.78,.27),(48.36,62,3.83,.32),(50.11,65,4.63,.29),(52.94,64,3.57,.26),
    (55.46,62,3.2,.31),(57.42,60,2.41,.26),(59.13,57,3.23,.34),(61.14,62,5.76,.35)]:
    choir(pat,p,d,U(-.41,.41),g)
for t,p in [(34.84,38),(47.5,50),(50.5,53),(56.,57),(59.15,53),(61.85,50)]:
    bell(t,p,.44)
print('IV  Three suns',flush=True)
add(63.55,swell(4.5,.69,.22),.31,-.13,.72)
add(64.,smoke(6.12),.23,.68,.44)
bell(64.41,62,.29)
strings(64.19,6.68,[34,41,53,57],.23,2.22,1.49)
strings(68.83,5.96,[36,43,48,55,64],.33,1.53,1.88)
strings(73.25,6.73,[26,38,45,52,62],.48,1.33,3.59)
for pat,p,d,g in [(66.4,57,4.,.23),(69.29,60,5.,.29),(73.27,62,5.87,.37)]:choir(pat,p,d,-.33,g)
add(64.77,bronze(50,2.73,.74)[::-1],.51,.28,1.03)
deep(67.5,.91,42.3);deep(70.,1.07);wind(74.4,2.74,.46,.06)
deep(74.5,1.62,46.04);bell(74.5,38,.84)
for t,p in [(74.57,50),(75.39,57),(76.18,62)]:add(t,pluck(p,3.84),.39,U(-.42,.41),.7)
t=grid(80)
levels=env(t,0.,1.,14.8,1.,15.71,.59,16.29,.98,31.,.97,33.08,.39,34.55,1.,41.5,.92,46.8,.9,47.5,1.,63.,1.,64.7,.71,67.5,1.,73.7,.63,74.5,1.,80.,1.)
mix=m.space()*window(t,.47,2.17)[:,None]*levels[:,None]
mix+=.43*filt(mix,991,5910)+.34*filt(mix,4507,14100)-.19*filt(mix,162,302)
s.master(mix,'Valley',.916,.157)
