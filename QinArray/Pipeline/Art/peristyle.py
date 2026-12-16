"""East-facing loggias, approach walls and the service courts of the signal field."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
scene=fresh()
rng=random.Random(1098)
m=Model("SM_Galleries","Brick")
wood='71362c';darkroof='25292c';plum='492523'
def eave(A,B,H,Z,main=False):
    # Local +x is the street elevation. A half-depth, B half-frontage.
    rx=min(A,B*.86)
    m.use('Timber').box((0.,0.,Z-.34),(2.*A-.88,2.*B-1.09,.76),Coal)
    for mode in range(2):
        for sg in [-1,1]:
            def p(u,v):
                x=sg*(A*(1-v)+.01)
                y=u*(B-v*rx)
                if mode:x=u*(A*(1-v)+.01);y=sg*(B-v*rx)
                z=Z+H*(.48*v+.52*v*v)+min(.723,.236*H)*(abs(u)**5)*(1.-v)
                return V((x,y,z))
            n=14 if main else 8
            m.use('Glaze')
            last=None
            for j in range(5):
                row=[m.vert(p(i*2./n-1.,j*.25),darkroof,(i,j*.53))for i in range(n+1)]
                if last:m.strip(last,row,False,True,rev=sg<0 if not mode else sg>0)
                last=row
            for i in range(n):
                u=i*2./n-1
                q=p(u,0);r=p(u+2./n,0)
                beam(m,q-V((0,0,.073)),r-V((0,0,.073)),.33,.278,Coal)
                if main:
                    beam(m,q-V((0,0,.21)),r-V((0,0,.21)),.234,.116,Age)
                    if not(mode and i%2):
                        for j in range(3):m.rod(p(u,j/3.),p(u,(j+1)/3.),.109 if i==0 else .074,darkroof,6,caps=False)
            if not mode:
                for edge in (-1,1):
                    pt=p(edge,0.)
                    m.rod(pt,pt+V((.56*sg,.47*edge,.81)),.12,Coal,6,.074)
                    if main:m.ball(pt+V((.52*sg,.42*edge,.78)),.124,Age,7,4)
    m.use('Glaze')
    m.box((0.,0.,Z+H+.144),(.48,2.*(B-rx)+.76,.37),darkroof)
    for sg in [-1,1]:
        m.use('Bronze')
        m.rod((0,(B-rx)*sg,Z+H),(0,(B-rx+.59)*sg,Z+H+1.),.261,Age,6,.102)

def high_house(pos,yaw,w=1.):
    m.origin_at(pos,yaw)
    if pos[2]>50.:
        m.use('Earthwall')
        slope(m,-13.,13.,-14.,14.,-36.1,-.45,4.1,4.1,'815e43')
        m.use('Brick')
        m.box((0.,0.,-.32),(18.1,20.3,.85),Brick)
        m.box((0.,0.,-1.19),(18.4,20.4,.42),Coal)
    m.use('Brick')
    slope(m,-8.41,8.41,-9.47,9.47,-.13,13.63,2.,2.,'625343')
    for h,k,c in [(.35,1.,Coal),(1.04,.39,Age),(11.75,1.12,Coal),(12.48,.38,Brick),(13.61,.91,Stone)]:
        m.box((0.,0.,h),(17.34-h*.28,19.94-h*.28,k),c)
    for j in range(2):
        z=14.+j*7.19
        a=5.54-j*1.33;b=6.51-j*1.15
        m.use('Timber')
        m.box((0.,0.,z+3.1),(a*2.-1.83,b*2.-1.67,6.2),plum)
        for sg in [-1,1]:
            m.box((sg*(a-.85),0,z+2.97),(.192,b*2.-1.42,3.45),Coal)
            m.box((0.,sg*(b-.78),z+2.94),(2.*a-1.56,.14,3.47),Coal)
            for k in range(5):
                y=(k*.50-1.)*b
                m.box((sg*a,y,z+2.96),(.412,.41,5.93),wood)
                m.box((sg*a,y,z+5.19),(1.52,.42,.42),Age)
                m.box((sg*a,y,z+5.457),(.56,1.62,.35),Redwood)
                if k>0 and k<4:m.box(((k*.5-1.)*a,sg*b,z+2.97),(.41,.41,5.94),wood)
            for v,c,d in [(1.05,Red,.18),(4.9,Dark,.42),(5.52,Redwood,.33)]:
                m.box((sg*(a+.07),0,z+v),(.36,2.*b+.46,d),c)
                m.box((0,sg*(b+.07),z+v),(a*2+.46,.36,d),c)
            rail(m,(sg*(a+.48),-b,z+.03),(sg*(a+.48),b,z+.03),.92)
        eave(a+1.86,b+1.97,2.19+.89*j,z+5.96,True)
    m.origin_at((0,0,0))


def gallery(x,y,z,yaw,length,h):
    m.origin_at((x,y,z),yaw)
    m.use('Brick')
    m.box((0.,0.,.45),(5.62,length,.95),Brick)
    m.box((0.,0.,.952),(6.76,length+.47,.21),Stone)
    bays=round(length/3.9)
    m.use('Timber')
    m.box((-1.67,0,h*.5),(1.13,length-.42,h),plum)
    m.box((-1.09,0,h*.47),(.179,length-.39,h*.43),Coal)
    for j in range(bays+1):
        p=length*(j/bays-.5)
        m.box((1.72,p,h*.5),(.48,.48,h),wood)
        m.box((1.72,p,1.29),(.706,.703,.59),Dark)
        m.box((1.72,p,h-.74),(1.94,.39,.35),Redwood)
        m.box((1.72,p,h-.417),(.67,2.21,.27),Dark)
        m.box((2.64,p,h-.74),(.189,.42,.399),Age)
        m.box((-.66,p,h*.5),(.39,.41,h),Dark)
    for v,c,d in [(.5,Red,.168),(h-1.04,Redwood,.26),(h-.53,Coal,.34)]:
        m.box((1.93,0,v),(.48,length+.42,d),c)
    rail(m,(2.66,-length/2,1.1),(2.66,length/2,1.1))
    eave(4.19,length*.5+.91,1.63,h)
    m.origin_at((0,0,0))

for s in (-1.,1.):
    # A pair of inhabited galleries descending to the entrance courts.
    high_house((-59.,s*185.,0.),0)
    high_house((-354.,s*197.,0.),s*pi*.5)
    high_house((-109.,s*140.,72.),0)
    high_house((-319.,s*140.,72.),s*pi*.5)
    for j in range(6):
        gallery(-90.-j*44.29,s*192.,0,s*pi*.5,41.29,8.4)
        gallery(-97.-j*41.32,s*164.,36.,s*pi*.5,36.83,5.13)
    for x in (-169.,-260.):
        pennant(m,(x,s*201.,0.),20.,4.11,Oxide if x==-169. else Ink,int(x+s*19))
    for h,x,k in [(0.,-62.,186.),(72.,-109.,138.)]:
        # Short screens on the sightlines to the side approaches.
        for j in (-1,1):
            pennant(m,(x+(10.77 if h<1. else 8.),s*k+7.76*j,h),18.14,3.14,Ink if j==-1 else Oxide,int(k*j+165*s))
    # Empty space in front of the quarters is kept clear of the 100 m lanes.
    gallery(-55.,s*226.,0.,0.,47.65,9.22)
    gallery(-55.,s*274.,0.,0.,41.12,9.22)
    high_house((-60.,s*310.,0.),0.)
    for y in (200.,252.,287.,315.):
        pennant(m,(-38.,s*y,0.),16.21,3.1,Oxide if y!=252. else Ink,int(-s*y))
    m.use('Earthwall')
    slope(m,-364.,-52.,s*307-4.,s*307+4.,-.04,7.7,1.17,1.2,'896349')
    m.use('Brick')
    m.box((-208.,307.*s,7.74),(311.,5.9,.68),Brick)
    for i in range(68):
        m.box((-55.-i*4.48,309.36*s,8.34),(2.367,1.165,.964),Coal)
exchange(m.create())


m=Model('SM_Quarters','Timber')
def barrack(x,y,w,depth,height):
    m.origin_at((x,y,0))
    m.use('Brick')
    slope(m,-depth,depth,-w,w,-.22,.56,.19,.19,Brick)
    m.use('Timber')
    m.box((0.,0.,height*.5),(2.*depth-1.7,w*2.-1.9,height),tint(plum,rng.uniform(.81,1.42)))
    m.box((depth-.75,0.,height*.44),(.31,w*1.86,height*.51),Coal)
    bays=round(w*.29)
    for j in range(bays+1):
        m.box((depth-.44,(w-.61)*(j/bays*2.-1.),height*.5),(.74,.5,height),wood)
    m.box((0.,0.,height-.08),(2.*depth+1.82,2.*w+1.86,.52),Dark)
    m.use('Glaze')
    slope(m,-depth-1.21,depth+1.21,-w-1.2,w+1.2,height+.17,height+2.08,depth+.92,depth*.8,tint(Glaze,rng.uniform(.63,1.06)),Coal)
    m.box((0.,0.,height+2.24),(.72,2.*w-1.6*depth+4.,.5),Coal)
def tent(x,y,tone,sz):
    m.origin_at((x,y,0),0.008*rng.random())
    a,b=3.66*sz,5.2*sz
    m.use('Timber')
    slope(m,-a,a,-b,b,-.18,2.42*sz,.206,.217,tint(tone,.666),None)
    slope(m,-a-.26,a+.26,-b-.34,b+.34,2.37*sz,4.29*sz,a+.083,b*.52,tone,tone)
    m.box((0.,0.,4.29*sz),(.318,1.24*b,.145),Dark)
    m.poly([(a+.1,-1.,0.),(a+.1,1.,0.),(a-.056,0.,2.36*sz)],darkroof)
def wall(x,y,w):
    m.origin_at((x,y,0))
    m.use('Brick')
    slope(m,-6.92,6.92,-7.02,7.02,-.13,14.83,1.67,1.67,Brick)
    m.box((0.,0.,15.),(11.61,12.86,.66),Stone)
    m.use('Timber')
    m.box((0.,0.,17.14),(9.61,11.,4.35),plum)
    m.box((0.,0.,18.12),(9.85,11.17,2.14),Coal)
    m.use('Glaze')
    m.box((0.,0.,19.48),(14.2,15.,.76),Dark)
    slope(m,-7.92,7.92,-8.27,8.27,19.7,22.65,6.67,5.81,Glaze,Coal)
    m.use('Brick')
    for side in (-1,1):
        r=side*(7.+w*.5)
        slope(m,-2.61,2.61,r-w*.5,r+w*.5,-.13,5.82,.56,.56,'886e50')
        m.box((0.,r,5.96),(4.53,w,.38),Coal)
camp_count=0
for s in [-1,1]:
    for j in range(1,15):
        y=160.+j*189.
        for k in range(2):
            barrack(-126.,s*(y+2.+k*72.),24.71,6.43,6.21)
            barrack(-172.,s*(y+2.+k*72.),22.71,5.1,5.72)
        if j%2==0:
            barrack(-323.,s*(y+54.),40.51,6.43,9.66)
        for b in range(7):
            for a in range(4):
                if rng.random()<.062:continue
                x=-216.-a*24.81
                yy=y+b*20.-27.
                c=rng.choice(['b99a74','8c7359','80664b','675043','695343','6e3526'])
                tent(x+rng.gauss(0,.52),s*(yy+rng.gauss(0,.7)),c,rng.uniform(.91,1.12))
                camp_count+=1
        wall(-81.,s*(y+41.),79.)
    for j in range(25):
        # A line of small measuring pavilions on each flank, off the data plane.
        x=119.+j*240.
        m.origin_at((x,s*3037.,0.),-pi*s/2.)
        m.use('Brick')
        slope(m,-6.,6.,-10.,10.,-.1,9.,1.55,1.8,'755641')
        m.use('Timber')
        m.box((0.,0.,11.34),(8.63,14.,5.),Dark)
        m.use('Glaze')
        slope(m,-6.7,6.7,-9.,9.,13.74,16.21,6.31,6.11,Glaze,Coal)
    for j in range(12):
        wall(6012.,s*(j*240.+120.),105.)
print('QIN_QUARTERS',camp_count)
exchange(m.create())
save('Peristyle')

