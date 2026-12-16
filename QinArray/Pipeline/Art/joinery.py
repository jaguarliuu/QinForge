from workshop import *
from mathutils import Quaternion
Earth='9b7555';Umber='422e24';Brick='726155';Stone='927e69';Cap='b6a18a'
Glaze='393536';Coal='242025';Red='7d2820';Redwood='5e261e';Dark='302222'
Gold='c49a59';Gild='e0b76d';Age='816642';Bronze='665445';Verde='41504b'
Oxide='702119';Cream='dbc093';Ink='242326'
def beam(m,a,b,d,w,c,vert=None):
    a,b=V(a),V(b)
    t=(b-a).normalized()
    if vert is None:vert=(0,0,1) if abs(t.z)<.98 else (0,1,0)
    n=V(vert).cross(t).normalized();v=t.cross(n)
    matrix=Matrix((t,n,v)).transposed()
    m.box((a+b)*.5,((a-b).length,d,w),c,matrix)
def line(m,points,c,w=.012,d=.012):
    for a,b in zip(points,points[1:]):beam(m,a,b,w,d,c)
def slope(m,x0,x1,y0,y1,a,b,dx,dy,c,top=Stone):
    lower=[V((x,y,a))for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
    upper=[V((x,y,b))for x,y in [(x0+dx,y0+dy),(x1-dx,y0+dy),(x1-dx,y1-dy),(x0+dx,y1-dy)]]
    for j in range(4):
        k=(j+1)%4
        m.poly([lower[j],lower[k],upper[k],upper[j]],c)
    if top:m.poly(upper,top)
def stanchion(m,x,y,z,s=1.0):
    m.use('Brick')
    for dz,w,h,c in [(0,1.82,.26,Brick),(.26,1.55,.19,Cap),(.45,1.4,.12,Stone)]:
        m.box((x,y,z+(dz+h/2)*s),(w*s,w*s,h*s),c)
    slope(m,x-.62*s,x+.62*s,y-.62*s,y+.62*s,z+.57*s,z+1.88*s,.143*s,.143*s,Stone)
    m.use('Timber').box((x,y,z+1.94*s),(1.18*s,1.18*s,.19*s),Dark)
    m.use('Glaze')
    slope(m,x-.871*s,x+.871*s,y-.871*s,y+.871*s,z+2.04*s,z+2.35*s,.45*s,.45*s,Coal)
    m.use('Bronze').box((x,y,z+2.38*s),(.96*s,.96*s,.105*s),Age)
def rail(m,a,b,s=1.):
    a,b=V(a),V(b);n=max(1,round((b-a).length/(2.8*s)))
    up=V((0,0,s))
    m.use('Timber')
    for j in range(n+1):
        p=a.lerp(b,j/n)
        m.box(p+.565*up,(.16*s,.16*s,1.13*s),Redwood)
        m.box(p+1.14*up,(.192*s,.192*s,.084*s),Age)
    for height,size,c in [(.34,.107,Dark),(.918,.132,Redwood)]:
        beam(m,a+height*up,b+height*up,.12*s,size*s,c)
def slab(m,x,y,z,w,l,h,color,chamfer=.016,seed=7,damage=.8):
    rng=random.Random(seed)
    a,b=w/2,l/2
    edge=[]
    # Separate corner chips and joint widths. No duplicated coplanar faces.
    for (u,v),(t,o) in [((-a,-b),(a,-b)),((a,-b),(a,b)),((a,b),(-a,b)),((-a,b),(-a,-b))]:
        k=min(.13,chamfer*1.47/min(a,b))*(.37+.82*rng.random())
        for f in sorted([k,1-k,rng.uniform(.18,.84)]):
            edge.append((mix(u,t,f),mix(v,o,f)))
    rows=[]
    tilt=rng.uniform(-.0026,.0026)*damage
    for offset,dz,gain in [(0.,-h,.46),(0.,-chamfer,.84),(chamfer,0.,1.)]:
        ring=[]
        for i,(u,v) in enumerate(edge):
            scale=offset*(1.+rng.uniform(-.57,.99)*damage)
            X=x+u*(1.-scale/a);Y=y+v*(1.-scale/b)
            Z=z+dz+tilt*u+damage*rng.random()*(.0008 if dz==0 else .001)
            ring.append(m.vert((X,Y,Z),tint(color,gain),(X+seed*.201,Y+seed*.377)))
        rows.append(ring)
    m.strip(rows[0],rows[1],True,False)
    m.strip(rows[1],rows[2],True,False)
    center=m.vert((x,y,z+.0003),color,(x+seed*.201,y+seed*.377))
    for i,p in enumerate(rows[2]):m.face((center,p,rows[2][(i+1)%len(rows[2])]),True)
def fret(m,start,xaxis,yaxis,c,w=.011):
    # Twin square spirals fitted to a local panel.
    points=[(0,.1),(.45,.1),(.45,.9),(.1,.9),(.1,.31),(.30,.31),(.30,.68),(.21,.68),(.21,.50)]
    for xflip in [1,-1]:
        path=[V(start)+V(xaxis)*(u if xflip==1 else 1.-u)+V(yaxis)*v for u,v in points]
        line(m,path,c,w,w)
def pennant(m,p,length,width,col,seed=1,kind=0):
    # Bearing flags have a weighted top bar and two forked tails.
    x,y,z=p;rng=random.Random(seed);side=1 if y>0 else -1
    top=z+length
    m.use('Timber')
    m.rod(p,(x,y,top+.26),max(.038,.0105*length),Dark,8,top=.006*length)
    m.use('Bronze')
    for h in [.215,.77,length-.16]:
        m.rod((x,y,z+h-.11),(x,y,z+h+.09),.013*length,Age,8)
    m.rod((x,y,top+.18),(x,y,top+.54),.052,Gold,7,top=.012)
    m.rod((x+.14,y-.63*width,top-.35),(x+.14,y+.63*width,top-.35),width*.028,Bronze,7)
    m.use('Standard')
    h=length*rng.uniform(.56,.72)
    phase=rng.random()*tau;freq=rng.uniform(.8,1.27)
    def sample(u,v):
        a=sin(v*6.*freq+phase+u*.93)
        b=sin(2.7*u+phase+5.2*v)
        dx=width*(.116*a+.063*b+.20*v+.25*v*v)*v
        dy=width*(u-.5)+h*(.26*v*v+.05*b*v)
        tail=ramp(v,.74,1.)
        notch=(1.-abs(u-.5)*2.)*.22*tail if kind!=1 else 0.
        return V((x+.21+dx,y+dy,top-.39-h*(v-notch)+v*(.124*a-.046*sin(u*16+phase))))
    nu=12;nv=26
    prev=None
    for j in range(nv+1):
        layer=[];v=j/nv
        for i in range(nu+1):
            u=i/nu
            c=col
            if i in (1,nu-1) or j in (1,nv-1):c=tint(col,.46)
            if j==3 or j==nv-3:c=tint(Gold,.62)
            # A heraldic stepped lozenge around a small black square.
            delta=abs(i-6)+abs(j-11)
            if delta in (4,5) or (abs(i-6)<1 and j in (9,10,11,12,13)):c=Age if col!=Cream else Coal
            layer.append(m.vert(sample(u,v),c,(u*width,v*h),(min(1.42,length*.125),v)))
        if prev:m.strip(prev,layer,False,True)
        prev=layer
