"""Three lightly off-axis brass meridians on a cast stand. UE rotates the three
independent rigid pieces so ornament, highlights and cast shadows rotate together."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
scene=fresh()
rng=random.Random(45210)
center=(-143.78,-7.83,110.14)
# Local axis for all rings is X.
def rail_loop(m,r,width,gauge,c,off=0.,N=148):
    rows=[]
    for j in range(4):
        face=[]
        rr=r+(.5 if j in (0,1)else -.5)*gauge
        x=off+(.5 if j in (1,2)else -.5)*width
        for i in range(N):
            a=tau*i/N
            face.append(m.vert((x,rr*cos(a),rr*sin(a)),c,(rr*a,j*width)))
        rows.append(face)
    for i in range(4):m.strip(rows[i],rows[(i+1)%4],True,False,False)
def tick(m,angle,r,d,w,h,c,x=0.):
    m.box((x,r*cos(angle),r*sin(angle)),(d,h,w),c,Matrix.Rotation(angle,3,'X'))
def dot(m,a,r,rad,c,x=0.,n=8):
    m.ball((x,r*cos(a),r*sin(a)),rad,c,n,max(4,n//2))
def bearings(m,axis,inner,outer):
    # A common spindle for both moving frames. The outer end always lands
    # inside the parent meridian independently of the Euler angles.
    for sign in (-1,1):
        u=V((0,0,sign)) if axis=='Z' else V((0,sign,0))
        span=outer-inner
        m.use('Bronze').rod(u*(inner-.056),u*outer,.032,Bronze,24)
        for a,b,rad,c in [(-.113,.245,.053,Verde),(.178,.266,.061,Age),
            (.296,.367,.045,Gild),(.603,.668,.044,Gold),(.71,.827,.054,Age),(.82,1.027,.043,Verde)]:
            m.use('Gilt' if c!=Verde else 'Bronze').rod(u*(inner+span*a),u*(inner+span*b),rad,c,20)
        m.use('Gilt').ball(u*(inner-.048),.043,Gild,20,10)
def nodes(m,angle,r):
    a=angle
    for sign in [-1,1]:
        p=V((.044*sign,r*cos(a),r*sin(a)))
        u=V((sign,0,0))
        m.use('Bronze').rod(p-.03*u,p+.012*u,.052,Verde,16)
        m.use('Gilt').rod(p+.009*u,p+.02*u,.038,Age,16,.026)
        m.ball(p+.02*u,.02,Gold,14,7)
def sun(m,point,rad,hue,large=False):
    # Planished caps joined by two raised bands, with inset roundels.
    m.use('Gilt' if hue!=Verde else 'Bronze').ball(point,rad,hue,48,26)
    m.origin=V(point)
    m.use('Bronze')
    rail_loop(m,rad*.997,rad*.165,rad*.035,Verde,0,72)
    m.use('Gilt')
    for sign in [-1,1]:
        rail_loop(m,rad*.99,rad*.046,rad*.075,Age,sign*rad*.096,72)
        u=V((sign,0,0))*rad
        m.rod(u*.934,u*1.025,rad*.34,Age,24,rad*.24)
        m.use("Bronze").rod(u*1.02,u*1.054,rad*.21,Verde,20)
        m.use("Gilt").ball(u*1.049,rad*.128,Gild,12,6)
        if large:
            rail_loop(m,rad*.881,rad*.063,rad*.055,Gold,sign*rad*.482,64)
    for j in range(12):
        dot(m,j*tau/12.,rad*1.008,rad*.046,Gild,n=7)
    m.origin=V((0,0,0))
for i in range(3):
    r=[1.138,.904,.653][i]
    m=Model("SM_Orbit"+str(i),"Bronze")
    rail_loop(m,r,.078,.044,Verde if i!=2 else '835022')
    m.use("Gilt")
    for sg in [-1,1]:
        rail_loop(m,r+.018*sg,.088,.0096,Age)
        rail_loop(m,r+.021*sg,.0058,.009,Gold,sg*.036)
    for j in range(96):
        a=tau*j/96.
        h=.039 if j%8==0 else .025 if j%4==0 else .011
        if j%24:
            tick(m,a,r-.019-.5*h,.04,.007,h,tint(Gold,.83))
            for sign in [-1,1]:
                if j%4==0:dot(m,a,r,.0091,Gold,x=sign*.041,n=8)
                else:tick(m,a,r,.004,.007,.024 if j%2==0 else .013,Gold,sign*.04)
        else:nodes(m,a,r)
    a=[2.213,3.689,5.79][i]
    base=V((0,cos(a),sin(a)))
    size=[.088,.081,.069][i]
    m.use('Bronze').rod(base*(r-.103),base*(r+.024),.024,Age,16)
    sun(m,base*(r-size*.791),size,['f0bf68','c28137','ead197'][i])
    m.use('Bronze').ball(-base*(r-.023),(.066,.058,.057),Verde,20,10)
    m.use('Gilt')
    for d in (-1,1):m.ball(-base*(r-.028)+V((d*.066,0,0)),.021,Gold,14,8)
    bearings(m,'Z' if i==1 else 'Y',r,[1.398,1.138,.904][i])
    if i==2:
        m.use('Bronze').rod((0,0,-r+.01),(0,0,r-.01),.012,Age,14)
        for s in [-1,1]:
            for a,b,w in [(.108,.18,.024),(.165,.178,.035),(.461,.499,.016),(.51,.57,.018),(.567,.635,.034)]:
                m.use('Gilt').rod((0,0,s*a),(0,0,s*b),w,Age,16)
        sun(m,(0,0,0),.125,Verde,True)
    exchange(m.create(),loc=center)

m=Model('SM_Instrument','Bronze')
rail_loop(m,1.398,.132,.085,Verde)
for r in [1.366,1.422]:
    m.use('Gilt')
    rail_loop(m,r,.142,.014,Age)
for r in [1.377,1.411]:
    rail_loop(m,r,.149,.0044,Gold)
# Sixty engraved step markers interrupted by a wider stud every five.
for i in range(60):
    a=(i+.5)*tau/60
    for s in [-1,1]:
        m.use('Gilt')
        tick(m,a-.038,1.394,.01,.004,.024,Gold,.068*s)
        for k in range(6):
            if (i+1)&(1<<k):
                tick(m,a+(k-2.5)*.009,1.394,.006,.0055,.022,Gold,.069*s)
            else:
                tick(m,a+(k-2.5)*.009,1.394,.006,.006,.005,'ac6641',.069*s)
for j in range(120):
    a=j*tau/120.
    m.use('Gilt')
    tick(m,a,1.337,.098,.013,.102 if j%5==0 else .044,Gold if j%5==0 else Age)
    if j%5==0 and j%30:dot(m,a,1.29,.015,Gold,n=9)
    if j%5==0:
        for side in [-1,1]:
            dot(m,a,1.395,.022,Age,side*.062)
    if j%15==0:
        m.use('Bronze')
        tick(m,a,1.451,.175,.18,.108,Bronze)
        m.use('Gilt')
        for side in (-1,1):dot(m,a,1.449,.052,Age,side*.088,n=14)
for side in [-1,1]:
    x,y,z=0.,1.445*side,-.02
    for dx in [-1,1]:
        m.use('Bronze')
        A=V((.53*dx,side*1.61,-2.04));B=V((0,side*1.45,-.064))
        m.rod(A,B,.073,Verde,12,.038)
        m.use('Gilt')
        for j in [.09,.11,.31,.80,.86]:m.rod(A.lerp(B,j),A.lerp(B,j+.017),.084-.031*j,Age,10)
        m.use('Bronze').ball(A,(.125,.148,.092),Verde,12,7)
        m.use('Brick').box(A-V((0,0,.054)),(.48,.44,.113),Coal)
    m.use('Bronze').rod((0.,side*1.222,0.),(0.,side*1.623,0.),.071,Bronze,14)
    m.use('Gilt').ball((0.,side*1.627,0.),.089,Gold,17,9)

m.use('Brick')
m.rings([(0,0,-2.14,1.09,1.09),(0,0,-2.03,1.09,1.09),(0,0,-1.998,.96,.96),(0,0,-1.945,.96,.96)],Brick,46)
m.use('Bronze')
m.rings([(0,0,-1.946,.76,.76),(0,0,-1.876,.78,.78),(0,0,-1.76,.43,.43),(0,0,-1.588,.289,.289),(0,0,-1.454,.47,.47)],Verde,52)
for z,r,w in [(-1.957,.87,.056),(-1.844,.73,.032),(-1.58,.343,.034),(-1.47,.51,.066)]:
    m.use('Gilt').rod((0,0,z),(0,0,z+w),r,Age,48)
exchange(m.create(),loc=center)
# Large cast tripod lamps. Open bowls, three fluted legs, spiral handles.
fires=[]
m=Model('SM_Censers','Bronze')
def brazier(x,y,z,size):
    m.origin_at((x,y,z))
    m.mat=m.mat@Matrix.Diagonal((size,size,size))
    for j in range(3):
        t=tau*j/3.
        a,b=cos(t),sin(t)
        m.use('Bronze')
        A=V((.379*a,.379*b,.018))
        B=V((.261*a,.261*b,.773))
        m.rod(A,B,.052,Verde,10,.089)
        m.ball(A,(.094,.082,.036),Bronze,10,5)
        m.use('Gilt')
        for h in (.13,.19,.694,.80):m.rod(A.lerp(B,h),A.lerp(B,h+.035),.065+h*.046,Age,10)
    m.use('Bronze').rings([(0,0,.68,.217,.217),(0,0,.76,.401,.401),(0,0,.925,.455,.455),(0,0,1.06,.441,.441),(0,0,1.128,.469,.469),(0,0,1.123,.408,.408),(0,0,.988,.367,.367)],Verde,48,True,False)
    for z0,r in [(.774,.422),(.901,.471),(1.01,.456),(1.097,.482)]:
        m.use('Gilt').rings([(0,0,z0,r,r),(0,0,z0+.019,r,r)],Age,36,caps=False)
    for j in range(24):
        a=tau*j/24.
        m.use('Gilt').ball((.454*cos(a),.454*sin(a),.963),.021,Age,8,4)
    for side in [-1,1]:
        m.use('Bronze')
        line(m,[(-.098,.436*side,1.08),(-.098,.47*side,1.31),(.098,.47*side,1.31),(.098,.436*side,1.08)],Bronze,.041,.048)
    m.use('Timber').rod((0,0,1.01),(0,0,1.095),.402,Coal,32)
    fires.append((x,y,z+1.084*size,size))
for side in (-1,1):
    for x,y,z,size in [(-130.11,6.3,108.243,1.24),(-130.11,12.6,108.243,1.31),(-141,3.92,108,.89),(-154.,3.91,108,.89),(-169.,3.93,108,.91),(-182.,3.93,108,.89),(-31,13.1,0.,1.72),(-76.,17.,36.,1.58),(-102.,45.,72.,1.61)]:
        brazier(x,side*y,z,size)
m.origin_at((0,0,0))
exchange(m.create())
m=Model('SM_Fire','Ember')
for x,y,z,s in fires:
    for j in range(5):
        a=tau*j/5.
        seed=rng.random()
        h=rng.uniform(.51,.99)*s;w=rng.uniform(.241,.37)*s
        X=V((cos(a),sin(a),0))
        P=V((x,y,z))+V((-sin(a),cos(a),0))*.108*s
        m.quad(P-X*w,P+X*w,P+X*w+V((0,.24*h,h)),P-X*w+V((0,.24*h,h)),(1.,.5,seed),[(0.,0.),(1.,0.),(1.,1.),(0.,1.)],[(seed,0),(seed,0),(seed,1),(seed,1)])
    m.use('Cinder')
    for j in range(24):
        a=rng.uniform(0,tau)
        r=.4*sqrt(rng.random())*s
        m.ball((x+r*cos(a),y+r*sin(a),z+.017*s),(.073*s,.045*s,.032*s),tint('ab3720',rng.random()),6,3)
    m.use('Ember')
exchange(m.create())
save('StarReader')

