"""万旗 · A single line of air, thread, horns and voices, 80 seconds.
The shape of the fifty-bar ostinato is the cellular field in QinRiver.cpp.
The second pass travels back along the same fifty rows. No external samples.
"""
import score as ot
from score import (np,grid,window,master,Stage,bed,bronze,bow,breath,brass,hide,
                   knock,cloth,pluck,swell,smoke,filt,sr,n,env,noise,angle,norm,
                   sin,exp,cos,tau,note,ramp,smooth,rms,cents,roam)
ot.rng=np.random.default_rng(67771)
ot.U=U=ot.rng.uniform
duration=80.
m=Stage(duration)
put=m.add
def choir(key,dur,brightness=1.,group=4):
    """A small, entirely synthesized wordless choir. 'u' opens toward 'a'."""
    t=grid(dur)
    opening=ramp(t,0,dur*.72)*brightness
    wave=np.zeros_like(t)
    for singer in range(group):
        dev=U(-8.5,8.5)+singer*.4+roam(t,.85)*3.2+roam(t,5.1)*2.8
        dev+=U(6.,13.)*sin(tau*U(4.45,5.64)*t+.4*roam(t,1.4))-U(43.,82.)*exp(-t*8.5)
        phase=angle(note(key)*cents(dev))+U(0,tau)
        wave+=(.8+.05*roam(t,3.)+.06*roam(t,.38))*(sin(phase)+.32*sin(2*phase)+.17*sin(3*phase))
        # Tilted glottal pulse feeds a resonating tract.
        g=np.tanh(2.1*(np.mod(phase/tau,1.)-.5))
        for lo,hi,gain,start,end in [(250,402,.64,1.,.20),(540,760,1.24,0.,1.),(830,1130,.98,.39,.88),
                                 (2380,2890,.49,.47,1.),(3220,3830,.22,.43,.7)]:
            jitter=U(.953,1.063)
            wave+=filt(g,lo*jitter,hi*jitter,2)*gain*(start+(end-start)*opening)
    wave+=.028*noise(t,1330,3352)
    wave*=window(t,min(1.68,dur*.36),min(1.81,dur*.35))
    return wave/(3.79*rms(wave))
def horizon(start,duration,pitches,gain,a=1.52,d=1.37,grit=.77):
    for i,p in enumerate(pitches):
        line=bow(p,duration,a,d,grit*U(.7,1.28),-13,.97,2 if i==0 else 3)
        put(start+U(-.09,.08),line,gain*[1.,.716,.521,.385,.225][i],
            [.07,-.45,.54,-.38,.25][i],.72)
def boom(at,strength,tone=53.2,weight=.84):
    put(at,hide(tone,weight),.88*strength,0,.73)
    put(at+.028,hide(tone*1.412,.59*weight),.43*strength,-.36,.96)
    put(at+.082,hide(tone*1.94,.26*weight),.22*strength,.39,1.16)
    put(at-.27,swell(.69,.89,.12),.29*strength,.1,.67)
def chime(at,degree,v,pan=.18,scale=.66):
    put(at,bronze(degree,7.1,scale),v,pan,.88)
    put(at+.033,pluck(degree+12,2.94,0,bright=.93),v*.37,-pan*.8,.81)
def march(a,times,step,base,volume):
    for z in range(times):
        at=a+z*step
        power=volume*(.57+.43*z/max(times-1,1))*(1. if z%4==0 else .55 if z%2==0 else .29)
        put(at+U(-.015,.017),hide(U(.77,1.19)*base,.84,1.49),power,(-1)**z*U(.16,.66),.88)

print('I / A raised hand',flush=True)
bed(m,duration,.83)
for at,p,d,g in [(0.,38,12.3,.194),(2.45,45,9.68,.091),(6.64,50,6.5,.087)]:
    put(at,bow(p,d,2.,2.18,.54,-9,.48),g,-.16,.98)
for at,pan,vol,dur in [(1.08,-.36,.23,.83),(2.55,-.24,.13,.68),(4.21,.08,.20,.87),
                        (7.65,-.07,.45,.59),(8.10,.52,.32,.51),(8.37,.58,.54,.67),(10.25,.71,.12,.78)]:
    put(at,cloth(dur),vol,pan,.28)
    if vol>.3:put(at+.18,knock(.51+pan*.32),vol*.37,pan,.27)
for at,p,g,slide in [(1.63,50,.294,0),(2.22,57,.216,0),(3.79,60,.237,200),(6.67,57,.15,0),
                     (7.72,45,.18,0),(8.77,50,.44,0),(9.82,62,.24,0),(10.43,65,.27,200),
                     (12.27,62,.17,0),(13.13,57,.28,-200)]:
    put(at,pluck(p,4.41,slide,bright=.98),g,U(-.41,.26),.69)
chime(10.41,50,.245,-.21)
print('II / Up the stair',flush=True)
horizon(10.21,7.71,[26,45,53,62],.29,2.57,2.41)
horizon(15.45,6.45,[34,41,50,57,65],.324,1.87,1.84)
horizon(19.77,6.48,[36,43,48,55,64],.294,1.97,1.44)
horizon(23.65,5.48,[33,40,52,57,62],.238,1.52,1.32)
for at,k,d,v in [(12.74,62,1.64,.168),(14.15,65,.94,.208),(15.04,67,2.91,.219),
                  (17.78,69,3.13,.214),(20.69,72,1.4,.218),(22.03,67,2.58,.175)]:
    put(at,breath(k,d,100 if d>2.6 else 0),v,-.33,.97)
put(12.28,swell(6.5,.98,.28),.47,-.09,.69)
put(19.85,swell(5.11,.71,.14),.29,.23,.71)
boom(14.63,.421,51.1,.38)
march(15.25,16,.53,83,.39)
boom(18.96,.538,47.,.49)
boom(21.24,.625,51.,.77)
chime(24.47,57,.397,-.51,.51)
put(23.88,swell(2.23,1.14,.69),.33,-.5,.48)
put(27.15,cloth(1.97),.338,-.34,.44)
put(27.88,bronze(69,2.96,.32)[::-1],.161,-.27,.6)
# A long breath just before the order, then 8 low drums, one for every bit.
print('III / The court',flush=True)
horizon(28.49,7.08,[26,38,45,53,62],.48,1.11,1.94,1.)
horizon(33.34,5.77,[34,41,50,53,62],.45,1.56,1.62)
horizon(37.10,6.69,[36,43,48,55,64],.47,1.48,2.01)
for at,k,d,g in [(28.72,38,4.37,.39),(28.92,45,3.44,.283),(32.14,41,2.33,.32),
                  (33.64,50,3.87,.311),(36.95,43,3.56,.39),(39.74,48,3.22,.367)]:
    put(at,brass(k,d),g,U(-.39,.37),.89)
for p in [-1,1]:
    put(29.52+U(-.15,.24),swell(4.9,.86,.55),.52,p*.52,.55)
    put(34.99+U(-.07,.22),smoke(4.22),.17,p*.63,.43)
    for j in range(36):
        put(29.82+U(0.,4.71),cloth(U(.54,1.24)),U(.033,.089),p*U(.04,.87),.81)
march(28.95,9,.12,99,.53)
march(30.57,14,.529,112,.38)
for bit in range(8):
    when=30.05+bit*1.06
    boom(when,[1.46,.64,.78,.42,1.19,.69,.88,.71][bit],47.9+bit%3*3.)
    if ((13+29)>>bit)&1:chime(when, [38,50,38,57,38,62,38,38][bit],.29,(-1)**(bit//2)*.36,.54)
put(30.05,bronze(38,7.,.9),.53,.06,.94)
put(35.78,swell(2.28,1.44,.57),.33,.45,.33)
put(38.52,swell(5.12,.91,.22),.47,.2,.41)
boom(39.61,.78)
march(40.14,10,.265,95,.63)
boom(41.32,.55,65.)
boom(42.39,.78,62.)
print('IV / Rule 90',flush=True)
horizon(42.05,7.24,[29,36,45,53,60],.49,.91,2.)
horizon(47.44,6.15,[31,38,46,55,62],.45,1.44,1.65)
horizon(51.80,5.24,[34,41,50,57,65],.44,1.71,1.85)
horizon(55.14,6.53,[33,45,52,57,62],.316,1.26,2.16)
for at,p,d,g in [(42.62,57,5.93,.273),(43.67,60,4.42,.184),(47.19,55,6.1,.237),
                 (48.21,62,4.89,.21),(51.57,58,4.52,.238),(54.13,57,5.73,.216),(54.34,64,5.02,.157)]:
    put(at,choir(p,d),g,(-1 if p<60 else 1)*U(.19,.56),1.19)
boom(43.,1.19,46.)
bits=1<<30
number=0
for row in range(50):
    at=43.+row*.31
    count=bits.bit_count();number+=count
    left=((bits&((1<<30)-1)).bit_count())
    centre=(count-left*2)/(count+1)
    degree=[62,65,69,72,74,77][min(5,count.bit_length()-1)]
    put(at,pluck(degree,1.4,bright=.92),.074+.022*(count**.64),centre*.7+.39*(-1)**row,.98)
    if not row%4:put(at,hide(67.4+count,1.1,1.8),.39,.15*(-1)**(row//4),.81)
    if row in (8,16,24,32,40,48):boom(at,.86 if not row%16 else .56,52.)
    if row in [0,16,32,48]:chime(at,[53,55,58,57][row//16],.304,.12*(-1)**(row//16))
    bits=((bits<<1)^(bits>>1))&((1<<60)-1)
assert number==332
print('V / The reply',flush=True)
put(58.52,bronze(45,2.66,.57)[::-1],.47,0.,.84)
horizon(60.47,7.94,[26,38,45,53,62],.441,1.14,1.98)
horizon(65.87,4.91,[34,41,50,57,65],.451,1.15,1.17)
horizon(69.14,4.54,[36,43,48,55,64],.37,1.28,1.25)
horizon(71.86,7.53,[26,38,45,52,62],.439,1.24,3.79)
for at,k,d,v in [(60.58,50,4.19,.286),(63.17,53,2.7,.254),(65.03,55,2.28,.314),
                 (66.61,57,3.03,.275),(69.36,60,2.22,.36),(71.19,62,5.83,.305)]:
    put(at,choir(k,d),v,.37,1.1)
    put(at,brass(k-12,d),v*.95,-.34,.88)
for start,sign in [(61.25,1),(67.66,-1)]:
    for row in range(50):
        at=start+row*.119
        az=sign*(row/49-.5)
        put(at,knock(.63+sign*(row/50-.5)*.51),.091 if row%2 else .154,az,.98)
        if row%8==0:boom(at,1.36 if row==0 else .55 if row%16 else .84,48.2+row%3*7)
        elif row%4==0:put(at,hide(88.+U(-7,7),1.,1.24),.296,-az,.68)
chime(61.25,50,.36,.26,.82)
chime(67.20,53,.57,-.1,.86)
chime(72.85,62,.61,.04,1.)
put(72.86,bronze(38,7.,1.18),.53,.18,1.11)
for at,p,g in [(73.83,50,.34),(74.44,57,.3),(76.02,62,.27)]:
    put(at,pluck(p,3.76,bright=.91),g,U(-.34,.34),.76)
t=grid(duration)
levels=env(t,0.,.99,24.83,1.,26.92,.44,28.72,.61,29.98,1.,57.88,1.,59.44,.71,61.25,1.,80.,.94)
track=m.space()*(levels*window(t,.79,3.51))[:,None]
master(track,'SW_River',.938,.128)

