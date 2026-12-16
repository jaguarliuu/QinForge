"""Approaches, palace galleries, masonry, tapestries and a tiered pair of threshold towers."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
scene=fresh()
rng=random.Random(3827301)
m=Model('SM_Courses','Brick')
tiers=[(-63.,-365.,183.),(-89.,-337.,159.),(-116.,-310.,135.)]

def cornice(a,b,top=0):
    for h,width,c in [(.05,.29,Coal),(.21,.08,Age),(.53,.55,Dark),(.97,.32,Redwood),(1.24,.1,Age),(1.54,.46,Brick)]:
        slip=V((.01-.32*h,0,h-1.6))
        beam(m,V(a)+slip,V(b)+slip,.96,width,c)
def brace(x,y,z,style):
    # Each pilaster leans inward to follow the rammed-earth slope.
    spread=[2.12,2.42,2.76][style]
    m.use('Brick')
    for j in range(16):
        dz=1.9
        height=2.68+j*dz
        cx=x-height*.339
        p0=cx+1.64; p1=p0-dz*.339+.014
        w=spread-.012*j
        c=tint(Brick,rng.uniform(.50,.8))
        slope(m,p0-3.21,p0,y-w,y+w,z+height,z+height+dz-.048,p0-p1,.013,c)
        m.box((p0-.25,y,z+height+.135),(.58,2*w+.06,.25),tint(c,.71))
    m.use('Brick')
    for dz,w,h,c in [(1.4,.68,1.33,Coal),(2.23,.31,.33,Stone),(32.97,.46,1.23,Coal),(33.56,.77,.16,Stone),(34.1,.62,.74,Dark)]:
        m.box((x-.34*dz-.15,y,z+dz),(4.19,2*(spread+w),h),c)
    # Deep inset fret over an oxidized bronze shield.
    m.use('Bronze')
    d=V((-.339,0,1))
    a=V((x+1.692,y,z))+d*24.2
    beam(m,a,a+5.8*d,spread*1.63,.50,Verde)
    if style==0:
        m.use('Gilt')
        fret(m,a+V((.353,-1.51,.12)),(0,3.02,0),d*5.05,Age,.114)
    else:
        m.use('Gilt')
        path=[a+d*z0+V((.374,yy,.14)) for yy,z0 in [(0,.56),(-1.21,2.79),(0,5.1),(1.21,2.79),(0,.56)]]
        line(m,path,Age,.15,.16)
        beam(m,a+d*2.2+V((.36,0,.16)),a+d*3.28+V((.36,0,.16)),.68,.34,Age)

def roof(X,Y,Z,A,B,H,tiled=True):
    # Two grades of clay tiles. Endcaps are set slightly above the common ridge.
    assert A<B
    m.use('Timber')
    m.box((X,Y,Z-.27),(2*A-.91,2*B-.61,.52),Coal)
    def point(u,v,sgn,short):
        x,y=sgn*A*(1-v),u*(B-A*v)
        if short:x,y=u*A*(1-v),sgn*(B-A*v)
        z=H*(.64*v+.36*v*v)+.49*abs(u)**5*(1-v)
        return V((x+X,y+Y,z+Z))
    for j in (-1,1):
        for short in [0,1]:
            n=max(7,int((A if short else B)*(2.8 if tiled else 1.2)))
            prev=None
            m.use('Glaze')
            for k in range(5):
                v=k*.2499
                row=[m.vert(point(i/n*2-1,v,j,short),Glaze,(i*.57,v*A))for i in range(n+1)]
                if prev:m.strip(prev,row,False,True,rev=(j>0 if short else j<0))
                prev=row
            for i in range(n+1):
                u=i/n*2.-1
                p=point(u,0,j,short)
                m.use('Glaze')
                if i==0 or tiled:
                    for v in [0.,.5]:m.rod(point(u,v,j,short),point(u,v+.5,j,short),.135 if i==0 else .063,Coal,5,caps=False)
                if i<n:
                    k=point((i+1)/n*2-1,0,j,short)
                    m.use('Timber')
                    beam(m,p-V((0,0,.17)),k-V((0,0,.17)),.21,.38,Redwood)
                    beam(m,p-V((0,0,.348)),k-V((0,0,.348)),.22,.064,Age if i%3 else Coal)
            if not short:
                for a in [-1,1]:
                    p=point(a,0,j,short)
                    m.rod(p,p+V((j*.35,a*.42,.67)),.125,Coal,6,.062)
        m.use('Glaze')
        m.box((X,Y+j*(B-A),Z+H+.28),(.38,.46,.78),Coal)
        m.use('Bronze')
        m.rod((X,Y+j*(B-A),Z+H+.39),(X,Y+j*(B-A+.38),Z+H+1.21),.132,Age,6,.061)
    m.use('Glaze').box((X,Y,Z+H+.14),(.475,2*(B-A),.34),Coal)
def pavilion(X,Y,Z,A,B,height,tall=False,scale=1.):
    base=Z
    m.use('Brick')
    m.box((X,Y,base+.145),(A*2+1.42,B*2+1.6,.35),Coal)
    m.box((X,Y,base+.36),(A*2+1.81,B*2+1.86,.19),Stone)
    m.use('Timber')
    m.box((X,Y,Z+height*.444),(2*A-2.,2*B-2.,height*.82),Redwood)
    n=round(B/2.)
    for sg in (-1,1):
        for i in range(n+1):
            y=Y+B*(i*2./n-1)
            x=X+sg*A
            m.use('Timber')
            m.rod((x,y,base+.41),(x,y,Z+height),.26*scale,Red,8,top=.20*scale)
            m.box((x,y,base+.59),(.73,.73,.41),Dark)
            m.box((x,y,base+height-.67),(.66,2.24,.31),Dark)
            m.box((x+sg*.41,y,base+height-.44),(1.74,.64,.42),Redwood)
            m.box((x+sg*1.3,y,base+height-.44),(.09,.47,.31),Age)
            if i>0:
                mid=y-B/n
                m.box((x-sg*.88,mid,base+height*.514),(.28,2*B/n-.42,height*.47),Coal)
                for j in (-1,0,1):
                    m.box((x-sg*.721,mid+j*.55,base+height*.514),(.12,.099,height*.51),Redwood)
        for h,w,c in [(.87,.46,Redwood),(.63,.085,Age),(.37,.38,Coal)]:
            m.box((X+sg*(A+.14),Y,Z+height-h),(.49,2*B+.34,w),c)
    roof(X,Y,Z+height+.13,A+1.56,B+2.06,height*.58,tall)

def silk(x,y,z,width,height,scheme,seed):
    r=random.Random(seed)
    angle=r.uniform(.01,pi*2);n=18;k=31
    m.use('Timber')
    m.box((x-.63,y,z+.07),(1.9,width+1.,.34),Coal)
    m.use('Bronze').rod((x,y-width*.625,z),(x,y+width*.625,z),.122,Age,8)
    m.use('Standard')
    last=None
    for j in range(k+1):
        v=j/k
        row=[]
        for i in range(n+1):
            u=i/n
            w=.14+.86*v
            b=.34*sin(angle+u*9.+v*3.21)+.16*cos(11.13*u+5.1*v)+.27*sin(v*7.+u*1.3)
            shift=.27*v+w*b
            dz=1.4*ramp(v,.76,1.)*(1.-abs(2.*u-1.))
            p=(x+height*(.388 if height<21. else .047)*v+shift,y+width*(u-.5)+v*v*.57,z-.1-height*v+dz+.17*b)
            c=scheme
            if i in (0,n)or j in (0,k):c=Coal
            if i in (2,n-2)or j in (3,k-3):c=Age
            a,b=abs(i-9),abs(j-14)
            if a+b in (5,6)or (a==2 and b<5)or (a<2 and b==7):c=Gold if scheme!=Cream else Oxide
            row.append(m.vert(p,c,(2.3*u,7.*v),(.91,v*.7)))
        if last:m.strip(last,row,False,True)
        last=row

for t,(front,back,half) in enumerate(tiers):
    z=36.*t
    for side in (-1,1):
        # Keep the landings and returns completely clear.
        ys=[[24.,46.,68.,90.,112.,134.,156.],[19.,42.,81.,99.,119.,139.],[14.,30.,62.,84.,108.]][t]
        for i,y in enumerate(ys):
            brace(front,side*y,z,1 if i%3 else 0)
        for i,y in enumerate([[34.,80.,145.],[31.,109.],[23.,96.]][t]):
            silk(front-10.,side*y,z+32.,5.1,19.2,Oxide if i%2==0 else Ink,t*31+i*3)
        m.use('Timber')
        for height,c,width in [(5.7,Dark,.62),(6.26,Age,.11),(30.8,Dark,.81),(31.33,Age,.142),(31.76,Redwood,.54)]:
            p=V((front+.35-.338*height,0,z+height))
            for aa,bb in [[(15.,half-12.)],[(0,50),(75,half-11)],[(0.,35),(52.,half-12)]][t]:
                beam(m,p+V((0,side*aa,0)),p+V((0,side*bb,0)),.97,width,c)
        for y in range(17,int(half-12),4):
            if (t==1 and 48<y<77) or (t==2 and 30<y<54):continue
            x=front-10.42
            m.use('Timber').box((x,y*side,z+32.62),(1.43,.59,.69),Dark)
            m.box((x-.06,y*side,z+33.21),(1.94,.47,.41),Redwood)
            m.box((x+.76,y*side,z+33.21),(.16,.411,.41),Age)
        for h in (3.,30.91,33.65):
            limit=half-h*.338
            m.use('Brick').box(((front+back)*.5,limit*side,z+h),(front-back-2*h*.338,.88,1.12),Coal)
        for j in range(11):
            x=mix(back+18,front-18,j*.1)
            m.use('Brick')
            beam(m,(x,side*(half-.76),z+1.),(x,side*(half-11.79),z+34.),2.83,1.83,tint(Brick,.67))
        if t<2:
            for center in ([-148-12*t,-228+5*t] if t else []):
                # The shorter edge runs across the narrow terrace.
                m.origin_at((center,side*(half-18),z+36),pi*.5)
                pavilion(0,0,0,3.09,19.2,5.74)
                m.origin_at((0,0,0))
            for y in [113.-t*14]:
                pavilion(front-18.5,side*y,z+36,3.,16.,5.35,True)
for side in (-1,1):
    # Lower forecourt pillars. The silhouettes bracket the foot of the stair.
    x=-46.;y=side*43.
    m.use('Brick');slope(m,x-7,x+7,y-8,y+8,0,16.,2.1,2.1,tint(Brick,.85))
    m.box((x,y,16.14),(11.6,13.3,.47),Stone)
    pavilion(x,y,16.37,4.4,5.31,6.57,True)
    m.use('Timber').box((x,y,26.21),(6.04,7.83,6.62),Dark)
    pavilion(x,y,27.6,3.54,4.11,5.50,True)
    silk(x+5.,y,14.34,4.22,11.21,Oxide,81)
    for y in [73,131]:
        pavilion(-49.,side*y,.05,5.6,17.44,6.62)
    for t,(front,back,half) in enumerate(tiers):
        if t==0:continue
        x=front-17.65
        if t==1:pavilion(x,side*27,36.*(t+1),3.04,10.6,5.67)
        else:pavilion(x-4.,side*66,36.*(t+1),3.6,13.,7.11)
def stairs(x,y,z,turn,width):
    # Stone parapets along each stair and bonded returns to the front of the wall.
    m.origin_at((x,y,z),turn)
    for side in (-1,1):
        edge=side*(width*.5+.10)
        m.use('Brick')
        for h,thick,mat,col in [(-2.21,.56,'Brick',Coal),(-2.82,.30,'Brick',Brick),(.33,.33,'Brick',Dark),(.54,.19,'Bronze',Bronze)]:
            m.use(mat)
            beam(m,(4.,edge,2.66+h),(54.,edge,36.+h),.74,thick,col)
        for j in range(1,8):
            dx=6.27*j+3.1;hh=dx*(2./3.)-2.24
            m.use('Brick')
            m.box((dx,edge,hh*.5),(1.42,1.62,hh),tint(Brick,.73))
            m.box((dx,edge,hh-.64),(1.62,1.79,.41),Coal)
            m.box((dx,edge,.96),(1.68,1.84,1.92),Dark)
            m.box((dx,edge,2.07),(1.84,1.97,.31),Stone)
            if j>3:
                m.use('Bronze')
                u=V((dx,edge+.88*side,.59*hh))
                m.box(u,(1.17,.16,3.46),Verde)
                m.use('Gilt')
                path=[u+V((a,.11*side,b))for a,b in [(0.,-1.3),(-.41,0),(0,1.3),(.41,0),(0,-1.3)]]
                line(m,path,Age,.1,.1)
        m.use('Brick')
        m.box((28.5,edge,.66),(51.4,1.47,1.26),Coal)
        m.box((28.5,edge,1.34),(51.4,1.56,.14),Cap)
        m.use('Timber')
        for j in range(35):
            t=j*54./34.
            u=V((t,edge,t*2./3.+1.07))
            m.box(u+V((0,0,.48)),(.21,.23,1.05),Redwood)
            if j%3==0:
                m.use('Bronze').box(u+V((0,0,1.08)),(.28,.28,.18),Age)
                m.use('Timber')
        for h in [1.43,1.99]:
            beam(m,(0.,edge,h),(54.,edge,36.+h),.26,.22,Dark)
    m.origin_at((0,0,0))
stairs(-21.,0.,0.,pi,23.)
for side in (-1,1):
    stairs(-81.8,side*8.,36.,side*pi/2,10.)
    stairs(-108.4,side*102.,72.,-side*pi/2,11.)
    for x,y,z,width in [(-88.8,67.,36,25.8),(-115.2,43.,72,26.3)]:
        m.use('Brick')
        for dz in (.75,2.2,30.4,33.4,35.1):
            m.box((x,side*y,z+dz),(width+.7,10.74,.427 if dz!=.75 else 1.5),Coal)
        for sy in (-1.,1.):
            m.box((x+width*.5,side*y+sy*4.75,z+17.96),(.84,1.07,35.8),Brick)
        silk(x+width*.5+.20,side*y,z+31.11,4.16,21.82,Ink,int(y*7.5))
        for yy in (y-4.41,y+4.41):
            rail(m,(x+width*.5-.77,side*yy,z+36.),(x-width*.5+1.2,side*yy,z+36.))
exchange(m.create())
save('Terraces')

