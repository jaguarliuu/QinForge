# Rest space is centimetres, +Z up, -Y forward. L/R are the wearer's own sides.
sides=[(1,'L'),(-1,'R')]
def matrix_cols(a,b,c):return M((a,b,c)).transposed()
def frame(v,ex=X):
    u=v.normalized();b=u.cross(ex).normalized();a=b.cross(u).normalized();return a,b
def mirror(p,sign):return V((p[0]*sign,p[1],p[2]))
def armcoords(d,amount=0):
    # Tilt changes independently at the wrist so the leading end clears the jaw.
    t=amount
    A=V((18.85*d,.32,142.3))
    def aim(bend,spread):
        return V((sin(radians(spread))*d,-cos(radians(spread))*sin(radians(bend)),-cos(radians(spread))*cos(radians(bend))))
    B=A+aim(lerp(4,81,t),lerp(16,30,t))*31.3
    W=B+aim(lerp(33,132,t),lerp(11,1,t))*25.7
    # Symmetric hand bases are mirrored explicitly when constructing the bind mesh.
    O=qrot(Z,d*lerp(12,3,t))@qrot(X,lerp(68,-19,t))
    return A,B,W,O
def radial(a,x,y,z,off=0):return V((sin(a)*x,off-cos(a)*y,z))
def sinecrease(a,z):
    return .52*sin(11*a+.12*z)+.26*sin(17*a-.036*z)+.18*cos(28*a+.07*z)+.08*sin(53*a+.14*z)
def fabric(n,material,w,pos,nr=40,na=84,tiles=(3,2),cap=False,sub=1,thick=0,wear=None,rev=False,arc=(0,tau),edge=None):
    mesh=Mesh(n,material,w);rows=[]
    for i in range(nr+1):
        t=i/nr;row=[]
        for j in range(na if arc[1]-arc[0]==tau else na+1):
            a=lerp(*arc,j/na);p=pos(a,t)
            col=(clamp(0 if wear is None else wear(a,t)),0,0,1)
            row.append(mesh.vert(p,t=t,j=j,col=col))
        rows.append(row)
    mesh.grid(rows,arc[1]-arc[0]==tau,m=edge,rev=rev,tiles=tiles,cap=cap)
    return mesh.finish(sub,solid=thick)
def stitch(mesh,p,rad=.041,count=65,col='Thread',t0=0,t1=1):
    for k in range(count):
        a=lerp(t0,t1,k/count);b=lerp(t0,t1,(k+.63)/count)
        mesh.tube([p(a),p(b)],rad,4,col,cap=False)
def band(n,mat,bone,f,steps=32,height=7,rev=False,thick=.18,tiles=(.22,2),sub=1):
    m=Mesh(n,mat,bone);rows=[]
    for j in range(steps+1):
        row=[]
        for k in range(height+1):
            t=j/steps;u=k/height
            row.append(m.vert(f(t,u),t=t,j=k))
        rows.append(row)
    m.grid(rows,False,rev=rev,tiles=tiles);return m.finish(sub,solid=thick)
def ribbon(n,mat,bone,p,q,wrinkles=.04,rev=False,width=10,steps=22,thick=.21):
    aa=sample(p,steps);bb=sample(q,steps)
    def fn(t,u):
        j=round(t*steps)
        a,b=aa[j],bb[j];normal=(b-a).cross(aa[min(j+1,steps)]-aa[max(j-1,0)]).normalized()
        return a.lerp(b,u)+normal*(wrinkles*(cos(12*u+.9*t)+.67*sin(18*u-7*t)))
    return band(n,mat,bone,fn,steps,width,rev,thick)
def trunk(p,t=0,j=0):
    z=p[2]
    return blend('pelvis','spine',smooth((z-98)/13)) if z<112 else blend('spine','chest',smooth((z-112)/15))
def beltWeight(p,t=0,j=0):return blend('pelvis','spine',.69)
def gown(p,t=0,j=0):
    x,y,z=p
    if z>98:return trunk(p)
    a=smooth((97-z)/28);side='L' if x>0 else 'R'
    return blend('pelvis','skirt_'+side,a*smooth((abs(x)+2)/11))
group('03 • Crossed robe')
def skirtRad(t):
    return spl([(0,23.6),(.21,22.65),(.38,21.55),(.72,19.75),(.91,17.8),(1,15.3)],t),lerp(17.8,12.2,t)
def skirt(a,t,offset=0):
    rx,ry=skirtRad(t)
    z=lerp(55.35,111.2,t)+(.37*sin(a*5)+.19*cos(a*11)+.28*sin(a*3))*(1-t)**3
    folds=(.34+.57*(1-t))*(.98*sin(15*a+.077*z+.7*sin(4*a+2*t))+.59*sin(9*a-.058*z)+.34*cos(31*a+.074*z)+.19*sin(37*a+.11*z))
    folds+=.23*sin(7*a+.12*z)+.26*sin(2*a-.29*z)+.056*sin(2.7*z+6*a)
    w=folds+offset
    return radial(a,rx+w,ry+w,z,.24)
fabric('Robe | pleated hem','Charcoal',gown,skirt,54,130,(4.9,2.32),thick=.21,wear=lambda a,t:.11+.84*(1-t)**9+.12*sin(20*a))
def hem(a,t):return skirt(a,.012+t*.068,.25)
fabric('Robe | reverse facing','Ink hem',gown,hem,6,130,(5.2,.16),thick=.13,wear=lambda a,t:.51+.18*cos(a*6)+.1*cos(a*11))
hems=Mesh('Robe | running stitch','Thread',gown)
for t in (.019,.071):
    stitch(hems,lambda v:skirt(v*tau,t,.31),.037,129)
# Crossing seam folds left panel over right. C04's lower border is worn and interrupted.
def fly(t,u):
    a=.48+.31*t+.060*sin(4*t)+.106*u
    return skirt(a,t*.8,.20+.11*sin(pi*u))
band('Robe | overlapping front','Ash',gown,fly,50,4,False,.14,(.11,1.8))
hems.tube([fly(t/55,0) for t in range(56)],.069,5,'Ink hem')
hems.finish()['cine_only']=True
def chest_profile(z):
    rx=spl([(100,16.3),(108,15.05),(117,15.72),(128,17.72),(136,18.36),(141,19.32),(144,18.86),(147,13),(150,7.6)],z)
    ry=spl([(100,12.4),(108,11.56),(117,11.95),(127,12.68),(134,12.34),(140,11),(144,9.3),(147,8.47),(150,6.26)],z)
    return rx,ry
def shirt(a,t):
    z=lerp(102,150,t)
    x,y=chest_profile(z);w=.39*sinecrease(a,z)+.16*cos(4*a+.95*z)
    return radial(a,x+w,y+w,z-6.85*smooth((t-.78)/.22)*max(cos(a),0)**3,.32)
fabric('Robe | chest','Charcoal',trunk,shirt,36,72,(4.3,2.1),cap=True,wear=lambda a,t:.18)
# Two layers of a crossed neckband with a stitched outer fold.
for layer in range(2):
    col='Bone linen' if layer==0 else 'Ash'
    shift=layer*1.31
    for d,side in sides:
        high=0 if d>0 else .37
        def control(u):
            a=shift+u*(2.12 if layer==0 else 3.87);yshift=layer*.52+high
            return [V((-.5*d,5.22+a*.34,152.3-a*.95)),V((d*(5.05+a*.43),3+a*.32,151.9-a*.84)),V((d*(6.55+a*.58),-.7,151.38-a*.89)),V((d*(6.09+a*.72),-4.86-a*.35,149.43-a*.68)),V((d*(3.45+a*.81),-8.01-yshift-a*.226,145.92-a*.63)),V((d*(.01+.81*a),-10.2-yshift-a*.22,141.20-.63*a)),V((d*(-5+.73*a),-11.97-yshift-.055*a,134.2-.48*a)),V((d*(-9.5+.49*a),-10.16-yshift-.18*a,129.7-.52*a))]
        ribbon('Robe | lapel '+side+str(layer),col,'chest',control(0),control(1),.036,rev=d<0,thick=.24,steps=40)
        seam=Mesh('Collar | folded piping '+side+str(layer),col,'chest')
        seam.tube(sample(control(0),40),.107,6)
        if layer:
            seam.tube(sample(control(.89),40),.085,6,'Ink hem')
        seam.finish()
include('legs')
include('sleeve')
if mode not in ('tailor',):include('lamellar')
if mode not in ('tailor','dress'):
    include('signal')
    include('rig')
include('review')
