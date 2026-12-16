# A pair of textile signal flags with rigid grips and independently driven flys.
group('08 • Binary flags')
FLAG={}
SEG=7
SPAN=65
LO,HI=50.7,100.7
PIVOT=1.37
def rodAxes(sign,t=0):
    A,B,W,O=armcoords(sign,t)
    H=W+O@V((-3.65*sign,-8.85,0))
    return H,O
def tag(side,k,i):return 'fly_'+side+'_'+str(k)+'_'+str(i+1).zfill(2)
for d,side in sides:
    H,O=rodAxes(d)
    key='flag_'+side;kind='Night' if d==1 else 'Ivory'
    FLAG[side]=(H,O)
    def at(x,y,z):return H+O@V((x,y,z))
    rod=Mesh('Signal | shaft '+side,'Cane',key)
    zrad=[(-17,1.41),(-16.68,1.59),(-16,1.6),(-15.4,1.4),(-11,1.39),(-7,1.41),(-6.4,1.51),(7.4,1.51),(8,1.27),(15,1.3),(48,1.15),(50,1.12),(99,.92),(102,.99),(102.8,.97),(103,.86)]
    rod.tube([at(0,0,z) for z,r in zrad],lambda t:zrad[int(round(t*(len(zrad)-1)))][1],20,'Cane',hint=O@X)
    # Wrap and ferrules
    for z,h,r,mat in [(-16.95,1.84,1.66,'Tarnish'),(-7.18,.72,1.62,'Tarnish'),(6.52,.81,1.56,'Tarnish'),(45.6,4.19,1.25,'Black hide'),(46.34,.52,1.34,'Tarnish'),(100.61,2.11,1.08,'Tarnish'),(102.67,.29,1.06,'Tarnish')]:
        rod.tube([at(0,0,z),at(0,0,z+h*.14),at(0,0,z+h*.89),at(0,0,z+h)],lambda t:r*(.961+.053*sin(pi*t)),18,mat,hint=O@X)
    P=[at(1.484*cos(i*.41),1.484*sin(i*.41),-6.57+13.16*i/228) for i in range(229)]
    rod.tube(P,.112,5,'Black hide',cap=False)
    for z in [LO+.65,LO+1.4,LO+12.45,LO+25,LO+37.5,HI-.95,HI-.25]:
        rod.tube([at(1.241*cos(t*tau/16),1.241*sin(t*tau/16),z) for t in range(16)],.165,6,'Lacing',cyclic=True)
        rod.tube([at(.71,.83,z),at(1.38,.38,z),at(1.87,.08,z),at(2.49,-.11,z)],.18,6,'Cord')
        rod.tube([at(.71,-.83,z),at(1.38,-.39,z),at(1.87,-.08,z),at(2.49,.11,z)],.18,6,'Cord')
    rod.finish()
    def fly(p,t,j):
        x,y,z=O.inverted()@(V(p)-H)
        u=clamp((x-PIVOT)/SPAN)*SEG;v=clamp((z-LO)/(HI-LO))
        mid=clamp(u-.5,0,SEG-1.0001)
        i=int(mid);alpha=mid-i
        return {tag(side,k,j):coeff*vv for k,vv in ((0,1-v),(1,v)) for j,coeff in ((i,1-alpha),(i+1,alpha))}
    def pos(t,u,offset=0):
        x=PIVOT+t*SPAN-.56*t*t*sin(5*u+t*2)
        y=t**.52*(1.33*sin(3.5*pi*t+4.32*u+d*.5)+.33*sin(25*t-12*u)+.36*sin(7*t+21*u))
        z=LO+50*u+t**1.3*(-1.37+.73*sin(13*t+3*u)+.43*cos(18*t+6*u))
        return at(x,y+offset,z)
    f=Mesh('Signal | '+kind+' '+side,kind,fly)
    rows=[]
    for j in range(37):
        u=j/36
        rows.append([f.vert(pos(i/48,u)) for i in range(49)])
    def panel(j,i):
        if i==0:return 'Silk' if d==1 else 'Flax'
        return kind
    f.grid(rows,m=panel,tiles=(2.70833,2.083))
    f.finish(1,solid=.069)
    binding=Mesh('Signal | bound seams '+side,kind,fly)
    for k in [0,1]:
        binding.tube([pos(t/48,k) for t in range(49)],.158,6,'Black hide' if d>0 else 'Flax')
        binding.tube([pos(k,u/36) for u in range(37)],.153,6,'Black hide' if d>0 else 'Flax')
    # Woven tramlines and the square return of the loom at each corner.
    for face in (1,-1):
        for u0 in (0,1):
            drift=1-2*u0
            for y in [1.16,1.64]:
                binding.tube([pos(i/75,u0+drift*y/50,face*.106) for i in range(76)],.076,5,'Thread',cap=False)
            for t0 in (0,1):
                edge=1-2*t0
                P=[(1.55,1.6),(1.55,5.5),(5.5,5.5),(5.5,2.97),(2.85,2.97),(2.85,4.13),(4.27,4.13)]
                binding.tube([pos(t0+edge*x/65,u0+drift*y/50,.125*face) for x,y in P],.105,6,'Thread')
        for t in [.024,.977]:
            binding.tube([pos(t,i/36,face*.115) for i in range(37)],.092,6,'Thread',cap=False)
    binding.finish()
    fibers=Mesh('Signal | fray '+side,kind,fly)
    for j in range(57):
        a=R(0,1);p=pos(1,a)
        fibers.tube([p,p+O@V((.25,.06,-.11)),p+O@V((R(.36,1.05),R(-.26,.26),R(-.63,.19)))],.027,3,cap=False)
    fibers.finish()['cine_only']=True

