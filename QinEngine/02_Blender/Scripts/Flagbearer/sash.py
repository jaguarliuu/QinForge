group('07 • Sash')
def obi(a,t,inflate=0):
    z=104.05+7.76*t-.51*cos(a*2)+.26*sin(3*a+t)
    w=.224*sin(t*8.3*pi+.4*cos(a*4)+.96*sin(a*2))+.21*sin(2*pi*t+2*a)+.08*sin(61*t+4*a)
    return armourskin(a,z,.87+w+inflate)
fabric('Sash | weft','Sash',beltWeight,obi,34,85,(4.33,.38),thick=1.04)
def wrapband(a,t):
    v=.62+.26*sin(a+.4)+.042*cos(a*3)+.29*(t-.5)
    return obi(a,v,.28+.12*sin(pi*t))
fabric('Sash | crossed binding','Sash',beltWeight,wrapband,8,82,(4.42,.18),thick=.15)
knot=Mesh('Sash | knot','Sash',beltWeight)
for i in range(5):
    x=5.78+i*.95
    P=sample([(x+.48,-13.13,111.32),(x,-14.85,110.57),(x-.13,-15.29,109.02),(x+.6,-15.85,106.7),(x+1.23,-15.39,104.37),(x+.66,-13.78,104.12)],13)
    knot.tube(P,(.78,.63),8,'Sash',hint=X)
knot.finish(1)
tassel=Mesh('Sash | loose ends','Sash',gown)
for k,side in sides:
    right=k==1
    end=66 if right else 72.2
    def tail(t,u):
        z=105.31-(105.31-end)*t+.29*sin(u*9)*t**6+1.46*u*t**4
        x=7.89+2.62*k*t+(-1.2 if right else .32)*sin(t*pi)+5.32*(u-.5)+.31*cos(t*7+k)
        y=-16.04-2.14*sin(pi*t*.96)-1.41*t-.59*k+.25*sin(12*u+5*t)+.22*cos(21*u-2*t)+.18*sin(23*t)
        return V((x,y,z))
    band('Sash | tails '+side,'Sash',gown,tail,42,16,rev=True,thick=.17,tiles=(.22,1.55))
    for j in range(42):
        p=tail(1,j/42)
        tassel.tube([p+Z*.23,p-Z*.41,p+V((R(-.16,.16),R(-.26,.26),R(-1.66,-.54)))],.041,4,cap=False)
tassel.finish()['cine_only']=True
