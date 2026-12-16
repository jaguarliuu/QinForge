# The scalp is fitted to the finished cranium by internal ray tests.
group('02 • Bound hair')
hc=V((0,-2,164.1))
apex=V((-.29,.38,.895)).normalized()
hairline=[(0,60),(12,57),(25,58),(37,61),(44,65),(49,73),(55,75),(60,79),(63,89),(65,97),(68,100),(72,93),(76,92),(83,89),(89,89),(92,93),(96,102),(100,119),(106,125),(118,131),(130,137),(143,143),(155,144),(180,143)]
def scalp(a,t,off=0):
    b=a+.068*sin(3*a+1.1)*sin(pi*t)+.22*t-.29*sin(a)*sin(pi*t)
    polar=radians(spl(hairline,abs((a+pi)%tau-pi)*180/pi)+.75*sin(9*a)+.41*cos(11*a)+.42*sin(18*a))
    direct=V((sin(b)*sin(polar),-cos(b)*sin(polar),cos(polar)))
    d=direct.lerp(apex,t).normalized()
    d=V((.81*d.x,d.y,d.z)).normalized()
    found,p,N,ii=surface.ray_cast(hc,d,distance=17.5)
    if not found:p=hc+d*10.15
    # Ignore the ear helix in the scalp envelope.
    if abs(p.x)>7.75 and p.z<164.6:
        p.x=math.copysign(min(abs(p.x),7.35+.35*smooth((p.z-160)/4)),p.x)
    h=.068+smooth(t/.29)*(.88+.25*sin(a*3+1.0))+.18*sin(t*pi)
    h+=.28*cos(a*2)*sin(t*pi)+(.121*cos(17*a+1.3*t)+.067*sin(37*a-5*t))*sin(pi*t)**.38 if t>=0 and t<=1 else 0
    return p+d*(h+off)
cap=Mesh('Hair | swept crown','Hair')
rows=[]
for t in [-.014,0,.018,.045,.09,.14,.21,.28,.35,.42,.50,.58,.66,.74,.82,.88,.93,.96,.985]:
    rows.append([cap.vert(scalp(i*tau/104,t,-.32 if t<=0 else -.08)) for i in range(104)])
cap.grid(rows,True,tiles=(2,1.2));cap.face(rows[-1])
cap.finish(1)
hairM=['Jet','Hair','Hair','Sable','Hair','Jet']
def tuft(m,P,rad,mat=None,steps=5,**kw):
    m.tube(P,lambda t:rad*(.024+.976*max(0,sin(pi*(t*.84+.16)))**.56),steps,mat or random.choice(hairM),**kw)
gm=Mesh('Hair | swept locks','Hair')
fuzz=Mesh('Groom | crown silk','Hair')
for i in range(200):
    a=tau*(i+R(-.22,.22))/200
    phase=R(0,7)
    pp=[scalp(a+.013*sin(phase+j*.45),.001+j*.060,.025+.056*sin(j*.35+phase)) for j in range(17)]
    gm.tube(pp,lambda t:(.012+.128*sin(t*pi)**.6,.016+.08*sin(pi*t)**.62),5,random.choice(hairM),cap=False)
for i in range(1170):
    a=R(0,tau);base=R(-.028,.023);phase=R(0,tau);rng=R(.58,.99);rise=R(.04,.18) if i>104 else R(.24,.7)
    pp=[]
    for j in range(18):
        t=j/17
        pp.append(scalp(a+.019*sin(phase+t*6),lerp(base,rng,t),.005+rise*sin(pi*t)**.5+.045*sin(phase+11*t)))
    tuft(fuzz,pp,R(.007,.028),steps=3,cap=False)
# Staggered temporal whorls and fine neck hairs.
for i in range(480):
    a=R(-1.46,1.46);delta=R(-.028,.028);end=R(.06,.33)
    pp=[scalp(a+delta*j/9,R(-.022,.008) if not j else j/9*end,.009+.075*sin(pi*j/9)) for j in range(10)]
    tuft(fuzz,pp,R(.009,.021),steps=3,cap=False)
for sign in (-1,1):
    for i in range(14):
        a=R(-.52,.52);v=R(-.3,.4);tip=R(-1.4,.9)
        root=sign*radians(65+1.7*a)
        stub=scalp(root,.007)
        P=[scalp(root,.167,.24),scalp(root,.086,.13),stub,stub+V((-.16*sign,.09+a,-.75+tip)),stub+V((-.41*sign,.19+v,-1.48+tip))]
        tuft(gm if i<8 else fuzz,sample(P,9),R(.017,.047) if i<8 else .014)
    for i in range(13):
        v=R(-.5,.5);x=R(4.5,5.7)
        P=[(x*sign,4,158.6),(x*sign,3.8+v,157),(x*sign,3.72+v,155),(sign*(x+R(-.54,.35)),3.5+v,151+R(-3,1.7))]
        tuft(fuzz,sample(P,10),R(.007,.026),steps=3,cap=False)
# Off-centre coil and pressure wraps
axis=V((-.45,.34,.84)).normalized()
basisU=axis.cross(Y).normalized();basisV=axis.cross(basisU)
baseP=V((-2.25,1.40,174.15))
def kp(u,v,w):return baseP+basisU*u+basisV*v+axis*w
def around(a,z,r):return kp(r*cos(a),r*sin(a),z)
def knotRadius(t):return spl([(-1,2.4),(0,2.64),(1.6,2.68),(2.3,2.63),(4,2.59),(5,3.83),(6,4.08),(7,3.81),(8,3.04),(8.7,2.11),(9.2,.2)],t)
gm.tube([kp(0,0,i-1) for i in range(11)],lambda t:knotRadius(t*10-1),30,'Jet')
for i in range(72):
    aa=tau*i/72;gm.tube([around(aa+j*.025,j*.48-.6,2.72) for j in range(7)],.137,5,random.choice(hairM),cap=False)
    a=tau*i/72;v=R(-.22,.22)
    P=[]
    for j in range(15):
        z=j/14*4.85+4.18
        P.append(around(a+j*.081,z+v,knotRadius(z)+R(.06,.21)))
    gm.tube(P,lambda t:.09+.205*sin(t*pi),6,random.choice(hairM))
    for k in range(5):
        diff=R(-.112,.112);h=R(.12,.45) if k else R(.32,.84)
        tuft(fuzz,[around(a+j*.081+diff,j/14*4.85+4.18+v,knotRadius(j/14*4.85+4.18)+h) for j in range(15)],R(.009,.03),steps=3,cap=False)
gm.finish()
tie=Mesh('Hair | knotted binding','Silk')
for j in range(7):
    a=j/7*tau
    tie.tube([around(i*tau/42,1.84+j*.36+.29*sin(a+i*tau/42),3.0+.2*cos(a+.8)+.06*sin(3*i*tau/42)) for i in range(42)],.355,7,'Silk' if j%3 else 'Cane',cyclic=True)
tie.oval(kp(.04,-3.0,3.35),(1.15,1.32,1.51),14,9,'Silk')
for k in (-1,1):
    P=[kp(0,-3,3.5),V((-4.1+k*1.1,6.4,175.17)),V((-4.73+k*1.33,9.72,172)),V((-4.8+k*2.1,10.5,168.3)),V((-5+k*2.15,10.85,164.92+k*1.6))]
    tie.tube(sample(P,16),lambda t:(.6+.4*t,.175),9,'Silk',hint=X)
    for j in range(10):
        p=P[-1]+X*R(-.95,.95)
        tuft(fuzz,[p,p-Z*.42+Y*.1,p-Z*R(.7,1.4)+Y*.14],.033,'Silk',3,cap=False)
tie.finish(1)
hairdetail=fuzz.finish()
hairdetail['cine_only']=True
group('01 • Portrait')
stubble=Mesh('Groom | brows and stubble','Hair')
def addstrand(x,z,dx,dz,rise,r,m='Hair'):
    p,N=raycast(x,z);p1,n1=raycast(x+dx,z+dz)
    if p.y>-3 or p1.y>-3:return
    tuft(stubble,[p-N*.019,p.lerp(p1,.4)+N*rise,p1+n1*(rise*.92)],r,m,4,cap=False)
for sign in (-1,1):
    for j in range(220):
        t=R(0,1);x=1.14+4.48*t;z=164.73+.72*sin(t*pi*.72)+R(-.37,.31)*sin(t*pi)**.6-.25*t*t
        addstrand(sign*x,z,sign*(t*.53+R(.19,.48)),R(.15,.5)-.48*t,.032,R(.004,.011),random.choice(hairM))
    for j in range(185):
        t=R(0,1);x=sign*(.12+3.17*t);z=157.45-1.78*t*t+R(-.41,.41)
        addstrand(x,z,sign*(.13+.34*t),R(-.73,-.32),.069,R(.006,.014),random.choice(hairM))
    for j in range(285):
        x=R(.01,4.5);z=R(150.55+.23*x*x,152.28+.285*x*x)
        if x>2 and R(0,1)>.35:continue
        addstrand(sign*x,z,sign*R(-.045,.11),-R(.07,.32),.046,R(.005,.013),random.choice(hairM))
    for j in range(53):
        x=R(0,1.11)
        addstrand(sign*x,R(153.1,153.64),sign*R(0,.13),-R(.06,.32),.039,R(.005,.013))
stubble.finish()['cine_only']=True
