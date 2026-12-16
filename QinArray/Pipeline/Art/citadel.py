import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
scene=fresh()
rng=random.Random(9966)
# World metres. Three successive 36 m lifts, a full exterior stair, and two returns.
m=Model("SM_Ramparts","Earthwall")
for t,(front,back,half) in enumerate([(-63,-365,183),(-89,-337,159),(-116,-310,135)]):
    z=t*36;X=front-12;B=back+12;Y=half-12;H=z+36
    m.use("Earthwall")
    slope(m,back,front,-half,half,z-.22,H-.65,12.,12.,Earth,top=None)
    m.use("Brick")
    # Dark battered plinth, drip courses and capstones.
    for off,c,w in [(0.,Brick,1.6),(1.6,Stone,.44),(2.04,Brick,.30),(33.91,Brick,.54),(34.45,Stone,.19),(35.,Brick,.46)]:
        taper=off*.339
        slope(m,back+taper-.22,front-taper+.22,-half+taper-.22,half-taper+.22,z+off,z+off+w,.27*w,.27*w,c,c if off==35. else None)
    m.box(((X+B)*.5,0,H-.408),((X-B)+.42,Y*2+.42,.71),Stone)
    if t<2:
        m.box(((X+B)*.5,0,H-.052),(X-B,2*Y,.1),Stone)
    else:
        m.box(((X+B)*.5-9.,0,H-.052),(X-B-18.,2*Y,.10),Stone)
        for side in [-1,1]:
            m.box((X-9.,side*(Y+17.)*.5,H-.052),(18.,Y-17.,.10),Stone)
    for side in (-1,1):
        a=side*Y
        rail(m,(B+.35,a,H),(X-.56,a,H),1.25)
        for xx in (B,X):
            stanchion(m,xx,a,H,1.28)
        for xx in [B+9,X-10,(B+X)*.5]:
            stanchion(m,xx,a,H,.88)
        # Long corner ribs tying the courses visually.
        for xx,sg in [(front,1),(back,-1)]:
            for j in range(36):
                v=j/3.
                m.use("Brick").box((xx-v*sg,side*(half-v-.72),z+j+.36),(1.12,1.67,.976),tint(Brick,rng.uniform(.74,1.05)))
        for j in range(7):
            v=(24+j*(Y-31.)/6)*side
            if t==1 and abs(abs(v)-62)<14:continue
            if t==2 and abs(abs(v)-43)<8:continue
            stanchion(m,X-.72,v,H,.80)
        for y0,y1 in [[(15,Y-1)],[(1,50),(74,Y-1)],[(11,34),(51,Y-1)]][t]:
            rail(m,(X-.6,side*y0,H),(X-.6,side*y1,H),1.)
        rail(m,(B+.31,.8*side,H),(B+.31,(Y-1)*side,H),1.17)
    # Stone joint lines in the cap and irregular repairs low in the wall.
    m.use('Brick')
    for i in range(int(Y)):
        m.box((X+.12,-Y+1+2*i,H-.34),(.46,1.976,.58),tint(Stone,rng.uniform(.76,1.15)))
    for j in range(3):
        for i in range(int(half*.65)):
            k=j*.53
            m.box((front-.22-k*.255, -half+1.75+i*3.01,z+k+.26),(.85,2.992,.506),tint(Brick,rng.uniform(.84,1.18)))
# Flights are made of real stone treads. Use an aligned local space with +X uphill.
def steps(pos,heading,width,length,n):
    m.origin_at(pos,heading)
    dy=width*.5;dz=36/n;dx=length/n
    m.use('Brick')
    for side in [-1,1]:
        m.poly([(0,side*dy,0),(length,side*dy,0),(length,side*dy,36)],Brick,rev=side>0)
        beam(m,(-.15,side*dy,.36),(length,side*dy,36.36),1.5,1.35,Stone)
        beam(m,(0,side*dy,1.05),(length,side*dy,37.05),1.63,.19,Brick)
        for k in [0,.3333,.6666,1.]:
            stanchion(m,length*k,side*dy,36*k+.74,.96)
        m.use('Brick')
    for j in range(n):
        tone=tint(Stone,rng.uniform(.865,1.14))
        m.box(((j+.5)*dx,0,(j+.5)*dz),(dx+.011,width,.995*dz),tone)
        if j%6==0:m.box(((j+.051)*dx,0,(j+1.012)*dz),(.031,width-.95,.044),Brick)
    m.origin_at((0,0,0))
steps((-21.,0.,0),pi,23.,54.,177)
for side in [-1,1]:
    steps((-81.8,side*8.,36),side*pi/2,10.,54.,177)
    steps((-108.4,side*102.,72),-side*pi/2,11.,54.,177)
    for (x,y,z,w,depth)in [(-88.8,67.,36,25.8,10.),(-115.2,43.,72,26.3,10.)]:
        m.use('Earthwall').box((x,y*side,z+17.9),(w,depth,35.8),Earth)
        m.use('Brick').box((x,y*side,z+35.69),(w+.11,depth+.29,.61),Brick)
        rail(m,(x+w/2-.23,(y-4.6)*side,z+36),(x+w/2-.23,(y+4.6)*side,z+36),.96)
    # Paired screen towers.
    for x,y,z in [(-49,15,0),(-71,140,0),(-98,113,36)]:
        X=x;Y=side*y
        m.use('Earthwall')
        slope(m,X-4,X+4,Y-4,Y+4,z,z+10.,1.20,1.20,Earth)
        m.use('Timber').box((X,Y,z+10.34),(6.25,6.25,.74),Redwood)
        m.use('Glaze')
        slope(m,X-4.36,X+4.36,Y-4.36,Y+4.36,z+10.72,z+12.3,3.,3.,Glaze,Coal)
        m.box((X,Y,z+12.35),(3.,3.,.17),Coal)
        m.use('Bronze').rod((X,Y,z+12.42),(X,Y,z+13.31),.17,Age,7,.074)
exchange(m.create())

# The last eighteen metres are a separate working surface with true joints.
m=Model('SM_Observatory','Paving')
X=-128.
def tile(x,y,z,w,h,id):
    c=tint(rng.choice([Stone,Stone,'8a7967','847361','8f7e6a','978274']),rng.uniform(.87,1.09))
    slab(m,x,y,z,w,h,.099,c,rng.uniform(.009,.016),id)
index=100
for j in range(26):
    a=-.381-j*.675
    y=-17.
    while y<16.95:
        u=min(rng.uniform(.87,1.48),17.-y)
        if 17-y-u<.39:u=17.-y
        if u<.09:break
        tile(a-.336,y+u/2,rng.uniform(-.004,.0002),.666,u-.010,index);index+=1
        y+=u
# Frieze blocks project a little beyond the drop.
for j in range(-16,16):
    y=j*1.05+.525
    m.use('Paving')
    slab(m,-.126,y,.071,.518,1.036,.31,Cap,.022,j+52)
    if abs(j)<9:
        m.use('Bronze')
        slab(m,-.14,y,.086,.283,.866,.024,Verde,.008,j+73)
        m.use('Gilt')
        for offset in [-.115,.115]:
            m.box((-.14+offset,y,.089),(.012,.808,.008),Age)
        for k in range(3):
            fret(m,(-.24,y-.413+.275*k,.09),(0,.269,0),(.20,0,0),Age,.011)
        for b in [-1,1]:
            for a in [-1,1]:
                m.ball((-.14+.109*a,y+.412*b,.092),(.011,.011,.005),Gold,6,3)
# A worn bronze observation strip and an inlaid armillary line.
for y in [-3.46,3.46]:
    m.use('Bronze').box((-9.065,y,.001),(17.31,.125,.016),Bronze)
    for a in [-1,1]:
        m.use('Gilt').box((-9.065,y+a*.041,.011),(17.31,.012,.006),Age)
for sgn in [-1,1]:
    stanchion(m,-.64,sgn*7.52,0.,1.12)
    rail(m,(-.62,sgn*8.4,0.),(-.62,sgn*23.0,0.),.97)
    for y in [6.3,12.6]:
        m.use('Paving')
        for j in range(3):
            m.box((-2.11,y*sgn,.081*j+.04),(2.1-.18*j,2.1-.18*j,.081),Brick)
# Small debris in the grout and along the parapet, all below foot height.
for j in range(650):
    a=rng.choice([-.42,-1.06,-1.728,-2.42,-3.09])+rng.gauss(0,.054)
    y=rng.uniform(-5.4,5.4)
    if abs(y+.96)<.24 and abs(a+.89)<.4:continue
    size=.002+rng.random()**4*.024
    m.use('Paving')
    m.ball((a,y,-.003),(size,size*.71,size*.41),tint(Brick,rng.uniform(.36,1.4)),5,3)
exchange(m.create(),loc=(-128.,0.,108.))
m=Model('SM_Signposts','Standard')
for i,(x,z,Y)in enumerate([(-76.,36,161),(-102.,72,139),(-130.,108,120)]):
    for side in [-1,1]:
        for j,value in enumerate([12,32,51,86,113,137,158]):
            if value>Y or (i==1 and 40<value<82) or (i==2 and value<28) or (i==0 and value==51):continue
            y=side*value
            p=(x+.19 if i<2 else x-.93,y,z)
            col=Oxide if j%3==0 else Cream if j%3==2 else Ink
            pennant(m,p,10.4 if i==2 else 12.5,2.8,col,i*245+j*153+side)
        for j in range(7):
            pennant(m,(x-14-j*20.,side*(Y+.45),z),9.76,2.4,Oxide if j%2 else Ink,j*21+side)
for side in [-1,1]:
    for k in range(3):
        pennant(m,(-133.8-k*6.83,side*(7.82+k*4.1),108.),6.7+k*.8,1.51,Ink if k%2 else Oxide,k+7)
    for j in range(5):
        for x in (-20.2,-8.4):
            pennant(m,(x,side*(11.8+28*j),0.),7.7,1.68,[Oxide,Ink,Cream][j%3],j+454)
    for i in range(5):
        pennant(m,(-36.,side*(25.+23*i),0.),14.0,3.4,Ink if i%2 else Oxide,42+i)
exchange(m.create())
save("Citadel")
