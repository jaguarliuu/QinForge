import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *

from joinery import *
s=fresh()
rng=random.Random(839157)
m=Model('SM_Beacons','Timber')
def small_banner(x,y,h,w,col,offset):
    # Cloth rooted at a gilded crosspiece.
    m.use('Timber')
    m.rod((x,y,.01),(x,y,h+.16),.101,Dark,5,.055,False,False)
    m.use('Bronze')
    m.rod((x,y,h-.016),(x,y,h+.47),.093,Age,5,.047,False)
    m.rod((x+.07,y-w*.62,h-.17),(x+.07,y+w*.62,h-.17),.047,Bronze,5,caps=False)
    m.use('Standard')
    prev=None
    for j in range(9):
        r=j/8.
        layer=[]
        for i in range(5):
            u=i/4.
            dx=.12+(.37+.19*sin(7.*r+u+offset))*r*w
            dy=(u-.5+.37*r+.18*sin(r*5.+offset)*r)*w
            z=h-.21-(r-.196*ramp(r,.65,1.)*(1.-abs(2*u-1.)))*w*2.75
            c=col if j not in (0,2,7)else (Age if j==2 else Dark)
            layer.append(m.vert((x+dx,y+dy,z),c,(u,r*2.5),(.72,r)))
        if prev:m.strip(prev,layer,False)
        prev=layer
def tower(x,y,z=0.,large=False):
    m.origin_at((x,y,z),0.0)
    st=.5 if large else .0
    m.use('Brick')
    slope(m,-2.57,2.57,-2.57,2.57,.0,1.24,.33,.33,Brick)
    m.box((0,0,1.31),(4.65,4.65,.2),Stone)
    m.use('Timber')
    for side in (-1,1):
        for d in (-1,1):
            m.rod((side*1.84,d*1.84,1.34),(side*1.61,d*1.61,9.13+st),.176,Redwood,6,.15,False)
            m.box((side*1.64,d*1.64,8.5+st),(.47,.46,.53),Dark)
        for q in [1.82,4.417,6.62,7.52,9.]:
            m.box((side*1.795,0,q),(.178,4.21,.169),Dark)
            m.box((0,side*1.795,q),(4.21,.178,.169),Dark)
        beam(m,(side*1.835,-1.74,1.86),(side*1.698,1.74,5.977),.19,.19,Redwood)
        beam(m,(-1.82,side*1.735,1.86),(1.77,side*1.615,5.977),.19,.19,Redwood)
    m.box((0,0,6.19),(4.76,4.76,.35),Umber)
    m.box((0,0,8.94+st),(4.58,4.58,.41),Dark)
    m.use('Glaze')
    slope(m,-2.76,2.76,-2.76,2.76,9.12+st,10.47+st,2.31,2.31,Glaze,Coal)
    m.use('Bronze').rod((0,0,10.46+st),(0,0,11.30+st),.17,Age,6,.067)
    # Skin drum on the upper floor and a hanging two-colour signal.
    m.use('Timber').rod((-.51,0,7.42),(.41,0,7.42),.941,Red,14)
    m.use('Brick').rod((-.54,0,7.42),(-.52,0,7.42),.85,Cream,14)
    for k in (-1,1):small_banner(-2.31,2.11*k,12.54+st,1.26,Oxide if k>0 else Ink,k*pi/2)
    m.origin_at((0,0,0))
tower_count=0;banner_count=0
for i in range(1,50):
    for j in range(1,60):
        x=i*120.
        y=(j-30)*100.
        if (i%5==3 and j%6==3) or (j in (27,33)and i==1):
            tower(x,y);tower_count+=1
        elif (j in (29,31)and i%2==0)or (i%2==1 and j%2==0) or (i%7==0 and j%2==1):
            if j==30:continue
            col=Oxide if i%4==1 else (Ink if j%4==0 else Cream)
            small_banner(x,y,rng.uniform(7.91,10.12),rng.uniform(1.6,2.11),col,rng.random()*tau)
            banner_count+=1
for y in (-1.,1.):
    for k in range(5):
        X=22.+k*37.
        small_banner(X,y*1.33,7.16,1.25,Oxide if k!=1 else Ink,k*pi/2+y)
    for j in range(1,4):
        tower(120*j+120.,400.*y)
print('QIN_SITES',tower_count+6,banner_count+10)
exchange(m.create())
save('Clocks')
