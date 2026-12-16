"""A mechanical readout in the central rammed-earth elevation.
One console casting, and one reversible vitreous dial instanced eight times in UE.
Coordinates of the casting are local to the sloped wall, centred on its normal.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
scene=fresh()
angle=math.atan(.338)
N=V((cos(angle),0,sin(angle)));U=V((0,1,0));Z=N.cross(U)
origin=V((-89.-17.52*.338,0,53.52))
rng=random.Random(1648)
m=Model('SM_ReturnDial','FoundMetal')
def p(u,v,d):return N*d+U*u+Z*v
def xy(r,t):return r*cos(t),r*sin(t)
def a(r,t,h):return p(*xy(r,t),h)
def stroke(coords,h,cc,w,off=.025):
    line(m,[p(u,v,h)for u,v in coords],cc,w,off)
def disk(u,v,h,r,thickness,c,n=80):
    m.rod(p(u,v,h),p(u,v,h+thickness),r,c,n)
def ring(u,v,h,r1,r2,height,c,n=144,arc=None):
    start,end=arc if arc else (0.,tau)
    # Straight-cut annulus, separately mapped fronts, radially shaded edge.
    def point(R,T,H):return p(u+R*cos(T),v+R*sin(T),H)
    h2=h+height
    for j in range(n):
        a=start+(end-start)*j/n;b=start+(end-start)*(j+1)/n
        q=[point(r1,a,h2),point(r2,a,h2),point(r2,b,h2),point(r1,b,h2)]
        m.poly(q,c)
        for r in (r1,r2):
            m.poly([point(r,a,h),point(r,b,h),point(r,b,h2),point(r,a,h2)],tint(c,.69),rev=r==r1)
    if arc:
        for t in (start,end):m.poly([point(r1,t,h),point(r2,t,h),point(r2,t,h2),point(r1,t,h2)],c,rev=t==end)
def rect(x,y,depth,w,h,d,c):
    m.box(p(x,y,depth),(d,w,h),c,Matrix((N,U,Z)).transposed())

iron='322921';oxidized='34504b';dark='202528';black='110d0c'
def blank():
    m.use('FoundMetal')
    disk(0,0,-.38,14.47,.81,iron,192)
    disk(0,0,.426,14.17,.119,oxidized,192)
    disk(0,0,.54,11.62,.076,dark,192)
    for r,w,h,c in [(14.32,.127,.67,Age),(13.83,.31,.78,Gold),(13.54,.061,.689,Age),
                    (12.66,.085,.72,Age),(11.46,.53,.81,Age),(11.33,.122,.91,Gold),
                    (10.94,.073,.75,Gold),(8.51,.24,.72,Verde),(8.28,.063,.78,Gold),(7.74,.078,.72,Bronze),
                    (6.21,.22,.753,Age),(4.53,.112,.754,Gold)]:
        m.use('Gilt' if c==Gold else 'FoundMetal')
        ring(0,0,.412,r,r+w,h-.412,c,168)
    m.use('Gilt')
    for j in range(120):
        t=j*tau/120.
        stop=13.48 if j%10==0 else 13.31 if j%5==0 else 13.14
        beam(m,a(12.88,t,.68),a(stop,t,.68),.115 if j%5 else .168,.156,Gold,N)
        if j%2==0:
            m.ball(a(12.32,t,.603),(.143,.143,.143),Age,8,5)
    # Broken bronze chevrons ringing the dial echo the hand signal.
    for j in range(36):
        t=(j+.5)*tau/36
        if abs(sin(t))<.497:continue
        def vg(r,d):return xy(r,t+d)
        col=Age if j%3 else Gold
        for off in (0.,-.47):
            stroke([vg(10.01+off,-.068),vg(10.57+off,0.),vg(10.01+off,.068)],.73,col,.176,.149)
        stroke([vg(9.29,-.066),vg(9.29,.066)],.73,Age,.096,.143)
    for j in range(24):
        t=(j+.5)*tau/24
        if abs(sin(t))<.34:continue
        u,v=xy(7.03,t)
        m.use('FoundMetal')
        disk(u,v,.62,.44,.16,Age,24)
        m.use('Gilt')
        ring(u,v,.70,.342,.415,.126,Gold,24)
        m.ball(p(u,v,.737),.221,Gold,8,4)
    # Paired scrollwork in the two crescents and the twin solstitial points.
    for side in (-1,1):
        m.use('Gilt')
        for lr in (-1,1):
            for size in (1.,):
                cs=[(10.47,2.44),(9.05,3.8),(8.32,3.8),(8.32,2.64),(9.36,2.64)]
                stroke([(u*lr*size,v*side*size)for u,v in cs],.88,Gold,.079,.121)
            cs=[(5.36,2.39),(4.88,3.33),(3.76,3.33),(1.02,5.79),(1.02,4.83),(1.46,4.83)]
            stroke([(u*lr,v*side)for u,v in cs],.799,Age,.162,.149)
        ring(0,3.44*side,.806,.46,.588,.134,Gold,36)
        m.ball(p(0,3.44*side,.811),.35,Age,14,6)
        beam(m,p(0,5.74*side,.811),p(0,4.36*side,.811),.16,.16,Gold,N)
def slots():
    # Each bearing has clearance for a disc of 1.11 m radius on a lateral axle.
    m.use('FoundMetal')
    rect(0.,0.,.432,26.3,4.36,.374,iron)
    rect(0.,0.,.672,25.92,3.82,.093,black)
    for sg in (-1,1):
        m.use('Timber')
        rect(0.,1.76*sg,1.18,25.,.522,1.21,Dark)
        m.use('FoundMetal')
        rect(0.,1.59*sg,1.82,25.62,.289,.59,Verde)
        rect(0.,2.07*sg,1.4,26.74,.151,.44,Age)
        m.use('Gilt')
        for y in (1.491,1.758):
            rect(0.,y*sg,2.135,25.75,.089,.112,Gold)
        for j in range(33):
            m.ball(p((j-16)*.78,1.635*sg,2.116),.064,Age,6,4)
        m.use('FoundMetal')
        rect(12.23*sg,0.,1.119,.521,3.91,.89,Age)
        rect(12.56*sg,0.,1.002,.149,3.51,.863,Gold)
        m.use('Gilt')
        stroke([(11.88*sg,0.),(12.36*sg,.678),(12.84*sg,0.),(12.36*sg,-.678),(11.88*sg,0.)],1.73,Gold,.211,.227)
    for b in range(8):
        u=(b-3.5)*2.86
        m.use('FoundMetal')
        disk(u,0.,.702,1.391,.065,black,54)
        ring(u,0.,.733,1.185,1.32,1.161,oxidized,64)
        m.rod(p(u-1.428,0.,1.974),p(u+1.428,0.,1.974),.153,Gold,10)
        m.use('Gilt')
        ring(u,0.,1.838,1.244,1.37,.165,Age,64)
        ring(u,0.,1.897,1.242,1.292,.152,Gold,64)
        for j in range(16):
            m.ball(p(u+1.33*cos(j*tau/16),1.33*sin(j*tau/16),2.027),.037,Gold,6,3)
blank()
slots()
exchange(m.create(),loc=tuple(origin))
# One local mesh. Its first face is white, the other black. No material switch.
m=Model('SM_Tally','FoundMetal')
m.rod((-.12,0,0),(.12,0,0),1.109,Age,72)
N=V((1,0,0));Z=V((0,0,1))
for side,cc in [(1,'f2e5c8'),(-1,'100e10')]:
    N=V((side,0,0));Z=N.cross(U)
    m.use('Enamel')
    disk(0.,0.,.111,1.065,.045,cc,84)
    m.use('Gilt')
    ring(0.,0.,.111,1.041,1.095,.059,Gold,84)
    ring(0.,0.,.148,.935,.952,.022,Age,84)
exchange(m.create())
save('Receiver')

