import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
s=fresh()
rng=random.Random(28685)
m=Model('SM_GrandHall','Brick')
def hip(m,X,Y,Z,A,B,H,number,detail=False):
    # Concave hipped clay tile roof with raised ends and individual ribs.
    assert B>A
    def roof(u,v,side,k):
        if k==0:
            x,y=side*A*(1.-v),u*(B-A*v)
        else:
            x,y=u*A*(1.-v),side*(B-A*v)
        upturn=(abs(u)**7.)*H*.103*(1.-v)
        z=Z+H*(.57*v+.43*v*v)+upturn
        return V((X+x,Y+y,z))
    m.use('Timber')
    m.box((X,Y,Z-.24),(2*A-.91,2*B-.74,.52),Dark)
    for side in (-1,1):
        for typ in (0,1):
            n=number if typ==0 else max(8,round(A/B*number))
            m.use('Glaze')
            # Roof strips narrow towards the hips. Stop short of the actual ridge.
            last=None
            for j in range(11):
                v=j/10 if typ==0 else j/10*.998
                row=[m.vert(roof(i/n*2.-1,v,side,typ),Glaze,(2.*i*(A if typ==1 else B)/n,v*A))for i in range(n+1)]
                if last:m.strip(last,row,False,True,rev=(side<0 if typ==0 else side>0))
                last=row
            m.use('Timber')
            for i in range(n):
                a,b=roof(i/n*2.-1.,0,side,typ),roof((i+1)/n*2.-1.,0,side,typ)
                beam(m,a+V((0,0,-.19)),b+V((0,0,-.19)),.18,.39,Redwood)
                beam(m,a+V((0,0,-.37)),b+V((0,0,-.37)),.21,.10,Gold if i%4==0 else Dark)
            m.use('Glaze')
            for i in range(n+1):
                u=i/n*2-1
                tinting=tint(rng.choice(['383638','373435','453d3b']),rng.uniform(.61,.91))
                r=.087 if detail else .071
                for j in range(6):
                    p=roof(u,j/6.,side,typ)
                    q=roof(u,(j+1)/6.,side,typ)
                    if (q-p).length<.01:continue
                    # Half-round barrel tiles following the roof fall.
                    m.rod(p,q,r,tinting,5,sm=True,caps=False)
                if detail and i%2==0:
                    p=roof(u,0.,side,typ);d=(roof(u,.05,side,typ)-p).normalized()
                    m.rod(p-d*.052,p+d*.004,r*1.19,Age,8)
            if typ==0:
                for j in (-1,1):
                    for k in range(8):
                        a=roof(j,k/8.,side,typ);b=roof(j,(k+1)/8.,side,typ)
                        m.rod(a,b,.19,Coal,8)
                    p=roof(j,0.,side,typ)
                    m.rod(p,p+V((side*.41,j*.47,.54)),.19,Coal,8,.11)
                    m.rod(p+V((side*.41,j*.47,.54)),p+V((side*.47,j*.48,.88)),.107,Age,8,.04)
        p=V((X,Y+side*(B-A),Z+H))
        m.use('Glaze').box((X,p.y,p.z+.28),(.6,.51,.83),Coal)
        m.rod(p+V((0,side*.16,.55)),p+V((0,side*.49,1.14)),.22,Age,7,.081)
    m.use('Glaze')
    m.box((X,Y,Z+H+.138),(.38,(B-A)*2.,.35),Coal)
    m.rod((X,Y-B+A,Z+H+.367),(X,Y+B-A,Z+H+.367),.112,Age,8)
def pillar(x,y,z,h,s,dir):
    m.use('Brick')
    m.rod((x,y,z),(x,y,z+.36*s),.71*s,Brick,12,.68*s,False)
    m.rod((x,y,z+.36*s),(x,y,z+.48*s),.62*s,Stone,12)
    m.use('Timber')
    m.rod((x,y,z+.48*s),(x,y,z+h),.429*s,Redwood,14,.363*s)
    for a in [.6,1.,h-.97,h-1.42]:
        m.use('Bronze').rod((x,y,z+a),(x,y,z+a+.109),.448*s if a<2 else .397*s,Age,12)
    # Successive bracket sets projecting under the eaves.
    for k in range(3):
        Z=z+h-(1.67-.55*k)*s
        m.use('Timber')
        depth=1.043+k*.72
        length=1.85+k*1.1
        m.box((x+dir*k*.24*s,y,Z),(.66*s,length*s,.32*s),Redwood if k!=1 else Dark)
        m.box((x+dir*k*.39*s,y,Z+.186*s),(depth*s,.49*s,.35*s),Dark)
        for j in (-1,1):
            m.box((x+dir*.36*k*s,y+j*(length-.47)*s*.5,Z+.216*s),(.54*s,.48*s,.38*s),Red)
        m.box((x+dir*(depth*.50+k*.39)*s,y,Z+.204*s),(.15*s,.416*s,.293*s),Age)
def hall(x,y,z,depth,width,h,bays,scale=1.,main=False):
    m.use('Brick')
    m.box((x,y,z+.57),(depth+8.,width+11.,1.13),Brick)
    m.box((x,y,z+1.22),(depth+9.,width+12.,.225),Cap)
    base=z+1.33
    for k in range(7):
        m.box((x+depth*.5+4.6+(6-k)*.4,y,z+.093+k*.19),(.43,12.4,.19),Stone)
    m.use('Timber')
    m.box((x,y,base+h*.442),(depth-4.,width-3.,h*.862),Dark)
    for sign in (-1,1):
        front=x+sign*(depth*.5)
        for j in range(bays+1):
            Y=y+(j/bays-.5)*width
            pillar(front,Y,base,h,scale,sign)
            if j==bays:continue
            span=width/bays
            m.use('Timber')
            m.box((front-sign*1.97,Y+span*.5,base+h*.415),(.119,span-.18,h*.728),Redwood)
            m.box((front-sign*1.88,Y+span*.5,base+h*.483),(.162,span-.75,h*.485),Coal)
            for a in range(11):
                m.box((front-sign*1.77,Y+.453+a*(span-.88)/10,base+h*.469),(.13,.09,h*.538),Redwood)
            for a in range(4):
                m.box((front-sign*1.68,Y+span*.5,base+h*(.222+a*.17)),(.135,span-.71,.11),Redwood)
            if j==bays//2:
                m.box((front-sign*1.57,Y+span*.5,base+h*.337),(.264,span,h*.678),Dark)
                for a in range(7):
                    for b in range(6):
                        if not main:continue
                        m.use('Bronze').ball((front-sign*1.43,Y+.74+a*(span-1.48)/6.,base+.88+b*(h*.67-1.68)/5.),.093,Gold,6,3)
        for zz,c,hh in [(h-.86,Redwood,.49),(h-.56,Age,.12),(h-.33,Dark,.34)]:
            m.use('Timber')
            m.box((front+sign*1.12,y,base+zz),(.72,width+4.,hh),c)
        for j in range(1,4):
            pillar(x+(j/4.-.5)*depth,y+sign*width*.5,base,h,scale,sign)
    hip(m,x,y,base+h+.40,depth*.5+3.09,width*.5+3.94,h*.68,round(width/(.445 if main else .72)),main)
hall(-209.,0.,108.,29.,120.,11.8,15,1.24,True)
for side in (-1,1):
    hall(-164.,side*98.,108.,11.,29.,6.,5,.78,False)
    hall(-246.,side*85.,108.,12.,33.,6.6,5,.78,False)
    # Twin rear watch houses are visible on the skyline from below.
    for y in (98.,):
        m.use('Earthwall')
        slope(m,-243.,-215.,side*y-16,side*y+16,108.,116.,2.,2.,Earth)
        hall(-229.,side*y,116.,11.,20.,6.41,3,.84)
        m.use('Timber').box((-229.,side*y,124.),(10.,17.,6.8),Redwood)
        hip(m,-229.,side*y,129.3,8.4,12.1,4.6,42)
exchange(m.create())
save("HighHall")
