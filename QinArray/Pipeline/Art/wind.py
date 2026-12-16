import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *

from joinery import *
s=fresh()
rng=random.Random(4804)
m=Model('SM_MorningDust','Plume')
def wisp(x,y,z,width,height,angle,amount):
    d=V((sin(angle),cos(angle),0.))*width*.5
    a=V((x,y,z))
    drift=V((-.15*height,.34*height,height))
    seed=rng.random()
    c=(amount,rng.uniform(.3,.95),seed)
    m.quad(a-d,a+d,a+d+drift,a-d+drift,c,
        uv=[(0,0),(1,0),(1,1),(0,1)],fx=[(seed,0.)]*2+[(seed,1.)]*2)
for k in range(460):
    i=rng.randint(0,49)
    x=i*120.+rng.gauss(0,3.1)
    y=rng.uniform(-3060,3060)
    w=rng.uniform(105.,412.)
    z=rng.uniform(-6.,.7)
    wisp(x,y,z,w,rng.uniform(.072,.164)*w,rng.uniform(-1.,1.),rng.uniform(.29,.85))
for k in range(264):
    x=rng.uniform(0,6130);y=rng.choice([-1,1])*100.*rng.randint(1,30)
    wisp(x,y,.03,rng.uniform(35.,131.),rng.uniform(7.,24.),rng.uniform(-1.53,1.53),rng.uniform(.29,.7))
for k in range(50):
    x=rng.choice([5.,121.,238.,346.,473.,606.,712.,955.,1191.,1423.,1730.])
    y=x*rng.uniform(-.68,.68)
    width=rng.uniform(56.,282.)
    wisp(x,y,rng.uniform(-5.,.32),width,rng.uniform(15.,36.),rng.uniform(-.8,.8),rng.uniform(.33,.66))
for k in range(118):
    side=rng.choice((-1,1))
    if k%2:wisp(rng.uniform(-300.,6490.),side*rng.uniform(2940.,3720.),-23,rng.uniform(670.,1640.),rng.uniform(94.,280.),pi/2+rng.uniform(-.35,.35),.69)
    else:wisp(rng.choice([rng.uniform(5850.,7090.),rng.uniform(-1330.,-380.)]),rng.uniform(-3830.,3830.),-22,rng.uniform(730.,1720.),rng.uniform(81.,300.),rng.uniform(-.35,.35),.68)
for side in [-1,1]:
    for j in range(4):
        wisp(1.5+8*j,side*(13.+j*7.),-1.,39.,8.91,rng.uniform(-.42,.41),.51)
        wisp(-36.-j*12.,side*(130.+j*14.),-.72,56.,10.,rng.uniform(-.6,.6),.47)
    wisp(55.,side*14.,-2.,90.,14.,.15,.64)
wisp(29.,0,-1.,68.,9.06,.24,.62)
wisp(9.,2,-.4,46.,7.76,-.12,.40)
exchange(m.create())
m=Model('SM_Dustfall','Mote')
for cx,cy,cz,N,wx,wy,wz,sc in [(-129,0,108,342,5.,6.,3.2,.0034),(-11.,0,0,784,9.,14.,5.,.0068)]:
    for k in range(N):
        p=V((cx+rng.uniform(-wx,wx),cy+rng.uniform(-wy,wy),cz+rng.uniform(.082,wz)))
        h=rng.uniform(sc*.21,sc)
        q=V((.0,h,0));r=V((0,0,h))
        s=rng.random()
        m.quad(p-r-q,p-r+q,p+r+q,p+r-q,(rng.uniform(.48,1.),s,s),
             uv=[(0,0),(1,0),(1,1),(0,1)],fx=[(s,rng.uniform(.78,1.2))]*4)
exchange(m.create())
save("Veils")
