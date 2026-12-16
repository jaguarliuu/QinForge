group('04 • Trousers & puttees')
def lowerXY(d,z):
    return V((d*spl([(0,12.7),(39,12.0),(52,11.54),(80,10.2),(100,9)],z),spl([(0,1.94),(30,1.59),(53,-2.03),(90,.72)],z),z))
for d,side in sides:
    def trouser_weight(p,t,j):return blend('calf_'+side,'thigh_'+side,smooth((p[2]-43)/15))
    def leg(a,t):
        z=lerp(36.5,87,t)
        u=1.87*cos(a*2+d*.1*z)+.81*sin(a*4+.13*z)
        radius=spl([(36,5.5),(38,7.7),(40,8.58),(42,9.4),(48,9.28),(53,8.76),(64,7.84),(71,7.33),(87,6.58)],z)
        z+=u*(1-t)**3
        k=1.2*sin(7*a+.087*z+d)+.49*cos(11*a-.12*z)+.37*cos(16*a+.21*z)
        k*=.63+.14*cos(.38*z+3*a)
        k+=.63*sin(.94*z+.87*u+3*a)*exp(-((z-42)/7.3)**2)+.35*cos(.6*z+5*a)
        return lowerXY(d,z)+radial(a,radius+.8*k,radius+.89*k+.21,0)
    fabric('Trousers | bloused '+side,'Flax',trouser_weight,leg,44,58,(2.33,2.1),cap=True,wear=lambda a,t:.38+.23*cos(a*3))
    def shin(a,z,pad=0):
        rad=spl([(4,4.96),(10,4.68),(14,4.6),(19,5.12),(27,6.23),(33,6.32),(37,6.10),(39,5.86),(42,5.43)],z)+pad-1.2*(1-smooth((z-9.22)/2))
        f=.22*cos(z*2.15+sin(a*3))+.11*sin(z*3.1+a)+.12*sin(a*5+z*.4)
        return lowerXY(d,z)+radial(a,rad+f,rad*1.082+f,0,.32+.41*sin((z-13)*.15))
    calf='calf_'+side
    fabric('Puttee | underwrap '+side,'Flax',calf,lambda a,t:shin(a,5+t*35),66,36,(1.53,1.47),cap=True,wear=lambda a,t:.41+.35*(1-t))
    for path in (1,-1):
        # The bands form two interleaved spirals around the calf.
        count=4.04 if path==1 else 3.38
        def spiral(t,u):
            a=path*(t*tau*count+.72+d*.61)
            z=11.28+t*26.82+3.55*(u-.5)+.37*sin(a*2+1.76*t)+.62*cos(a*1.03+t*2+d)
            return shin(a,z,(.58 if path<0 else .34)+.084*cos(5.32*pi*u+t*7))
        band('Puttee | spiral '+str(path)+' '+side,'Leg ties',calf,spiral,180,6,rev=path==1,thick=.148,tiles=(.158,count*1.61))
    fabric('Puttee | cuff '+side,'Leg ties',calf,lambda a,t:shin(a,36.77+t*2.76+.83*cos(a+.6*d),.78+.08*cos(t*8)),6,48,(1.7,.12),thick=.14)
    gr=Mesh('Puttee | fastening '+side,'Flax',calf)
    p=shin(d*1.34,37.55,.83);gr.oval(p,(.73,1.52,1.04),9,6)
    gr.tube([p,p+V((.52*d,1.4,-.33)),p+V((.47*d,2.33,-1.72)),p+V((.21*d,2.96,-3.3))],(.73,.21),7,'Leg ties',hint=Y)
    gr.finish(1)
    def foot(x,y,z):
        return V((12.7*d,2,0))+qrot(Z,8.4*d)@V((x,y,z))
    def spow(x,n):return math.copysign(abs(x)**n,x)
    def sole(a,t):
        y=-6.05-14.32*spow(cos(a),.70)
        w=5.31+.63*cos(a)-.89*exp(-((y+1.4)/4.5)**2)
        x=w*spow(sin(a),.66)
        z=spl([(0,-.055),(.15,-.047),(.3,.11),(.68,1.37),(1,1.77)],t)+(1.55*max(cos(a),0)**8+.055*max(0,sin(a))**10)*(.61+.39*t)
        return foot(x*(.978+.04*sin(t*pi)),y,z)
    bone='foot_'+side
    fabric('Shoe | layered sole '+side,'Sole',bone,sole,8,52,(2.9,.09),cap=True)
    def boot(a,t):
        y0=-6.11-14.31*spow(cos(a),.70);toe=max(cos(a),0)
        w=5.16+.64*cos(a)-.79*exp(-((y0+1.4)/4.5)**2)
        shift=smooth((t-.295)/.705)
        y=lerp(y0,-7.38*cos(a)+1.24,shift)
        x=lerp(w*spow(sin(a),.66),5.79*sin(a),shift)
        x*=1-.06*t+.047*sin(pi*t)+.026*sin(9*a+4*t)*sin(t*pi)
        z0=1.38+1.72*toe**8
        z=spl([(0,z0),(.25,4.32+1.53*toe**8),(.35,5.92+.74*toe**8),(.51,7.14),(.74,8.67+1.42*toe),(1,10.53+2.28*toe)],t)
        return foot(x,y,z+.22*sin(5*a+4*t)*sin(t*pi))
    fabric('Shoe | cloth upper '+side,'Ink hem',bone,boot,23,54,(2.74,.53),thick=.26,wear=lambda a,t:.33+.53*(1-t)+.11*cos(13*a))
    welts=Mesh('Shoe | piping '+side,'Black hide',bone)
    for t,r,mt in [(.04,.16,'Flax'),(.91,.14,'Black hide'),(.99,.26,'Black hide')]:
        welts.tube([boot(tau*i/72,t) for i in range(72)],r,6,mt,cyclic=True)
    welts.tube([boot(0,i/18) for i in range(19)],.154,6,'Black hide')
    for a in (2.09,-2.09):
        welts.tube([boot(a,i/14) for i in range(15)],.091,6,'Flax')
    stitch(welts,lambda t:boot(t*tau,.1),.054,62,'Thread')
    welts.finish()
