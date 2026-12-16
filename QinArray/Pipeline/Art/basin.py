"""A sculpted valley around a six-kilometre square array. Height and AO, not imagery."""
from pathlib import Path
import os,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter,maximum_filter,minimum_filter
d=Path(os.environ.get('QIN_BULK','D:/QinForge'))/'Art/Blender'
rng=np.random.default_rng(2165)
F=np.float32
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)
def mound(t,a,w):return np.exp(-np.square((t-a)/w))
def rand(x,y,scale,angle=0.,order=3):
    a,b=np.cos(F(angle)),np.sin(F(angle))
    grid=rng.standard_normal((196,196),dtype=F)*.73
    return map_coordinates(grid,(((x*a-y*b)/scale+93),((x*b+y*a)/scale+92)),order=order,mode='grid-wrap')
def ridge(x,y,size,n=7):
    a=np.zeros_like(x)
    weight=1.
    for k in range(n):
        v=rand(x,y,size,.29*k)
        t=np.maximum(1.-np.abs(v)*.78,0.)**1.7
        a+=weight*t
        weight=np.minimum(1.,1.25*t+.4)*(.523**(k+1))
        size*=.481
    return a
def axis(center,half):
    a=np.linspace(0.,1.,460,dtype=F)
    D=half+9.+10560.*(.61*a+.39*a*a)
    return np.concatenate([-D[::-1],np.linspace(-half,half,164,dtype=F),D])+center
xs=axis(2800,3220)
ys=axis(0,3070)
x,y=np.meshgrid(xs,ys)
dx=np.abs(x-2800)-3220;dy=np.abs(y)-3070
margin=np.maximum(dx,dy)
dist=np.maximum(np.sqrt(np.maximum(0,dx)**2+np.maximum(0,dy)**2),.0)
u=x+rand(x,y,1350)*295+rand(x,y,380)*51
v=y+rand(x,y,1190)*283+rand(x,y,326)*66
p=dist+rand(u,v,1660)*336+rand(u,v,615)*154
# The pass opens over the central return lanes. A second ridge breaks the symmetry.
passage=mound(y+.094*(x-6300),0.,1470.)*smooth((x-4420.)/2800.)
sun=mound(y-.466*(x+90.),0.,1590.)*smooth((x-4420.)/2700.)
edge=.95-.48*passage-.58*sun
peaks=202*mound(p,795,590)+621*mound(p,2320.,974)+1340*mound(p,5010.,1525)+1710*mound(p,8400.,1520)
peaks*=edge
peaks+=355*mound(x,7800.,1940)*mound(y,-2630.,1525)+208*mound(x,6700.,740)*mound(y,3420.,1110)
base=rand(u,v,2250.,1.32)
masses=.52+.35*smooth(base+.5)+ridge(u,v,1950.,7)*.77
z=peaks*masses
z*=.65+.28*ridge(x+u*.12,y+v*.21,593.,6)
z+=31*rand(u,v,188.)+18*rand(x,y,97.)+6.*rand(x,y,35.)
z*=smooth((dist-98.)/612.)
z+=21.*smooth(dist/410.)*(1.1+rand(u,v,350.))
# Carve a drainage channel down the western edge.
river=y+3650.+160.*np.sin(x*.0026)+55.*np.sin(x*.007-.7)+34.*rand(x,y,260.)
valley=smooth((x+1350.)/1250.)*(1.-smooth((x-6410.)/1840.))
z=z*(1.-valley*mound(river,0.,364.))
z+=1.95*rand(x,y,80.)+.6*rand(x,y,33.)
z=z*smooth(margin/73.)-.69-2.45*mound(river,0.,95.)*valley
z[margin<=0.]=-10.
# Heights below are in world metres. The Blender archive retains the sculpt scale.
z*=F(.44)
west=1.-smooth((x+1390.)/6900.)
shoulder=smooth((dist-400.)/2100.)
# Heat, frost and runoff soften excessively steep upper slopes, especially at the
# near western escarpment. Keep the ridges which frame the pass in the east.
z*=1.-west*(.065+.049*smooth((z-500.)/720.))
bedrock=z.copy()
long=gaussian_filter(z,4.2)
z+=((.176+.32*west)*shoulder)*(long-z)
z+=.36*(gaussian_filter(z,.82)-z)
# Creep / scree. Transfer material across steep faces.
dxs=np.diff(xs)[None,:];dys=np.diff(ys)[:,None]
talus=1.23-.48*west+.14*rand(x,y,465.)
for i in range(25):
    change=np.zeros_like(z)
    for a,b,spacing in ((np.s_[:,:-1],np.s_[:,1:],dxs),(np.s_[:-1,:],np.s_[1:,:],dys)):
        dh=z[a]-z[b]
        give=np.sign(dh)*np.maximum(np.abs(dh)-talus[a]*spacing,0.)*.213
        change[b]+=give
        change[a]-=give
    z+=change
# Multiple flow-direction accumulation. Cut tributaries and leave warm fans.
stepx=np.gradient(xs)[None,:];stepy=np.gradient(ys)[:,None]
def catchment(t,steps):
    k=np.zeros_like(t)
    paths=[]
    for iy,ix in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
        a,b=np.s_[max(0,-iy):len(ys)-max(0,iy),max(0,-ix):len(xs)-max(0,ix)],np.s_[max(0,iy):len(ys)-max(0,-iy),max(0,ix):len(xs)-max(0,-ix)]
        dd=np.sqrt((stepx*ix)**2+(stepy*iy)**2)
        w=np.maximum((t[a]-t[b])/dd[a],0.)**3
        k[a]+=w
        paths.append((a,b,w))
    for a,b,w in paths:w/=np.maximum(k[a],.000003)
    flow=np.ones_like(t)
    for j in range(steps):
        f=np.ones_like(t)
        for a,b,w in paths:f[b]+=flow[a]*w
        flow=f
    return np.log(flow)
for i in range(3):
    rain=catchment(z,26)
    sy,sx=np.gradient(z,ys,xs)
    slope=np.hypot(sy,sx)
    carry=smooth((dist-78.)/520.)*smooth((z-8.)/38.)
    cut=(.24*rain+.76*gaussian_filter(rain,.72))*(.37+np.minimum(1.2,slope*1.54))
    z-=3.31*carry*cut
    z+=.48*(gaussian_filter(z,.59)-z)
# Fractures interrupt the smooth drainage contours on the ridges.
accent=smooth((z-12.)/165.)
z+=accent*((.30+.055*west)*(bedrock-gaussian_filter(bedrock,1.77))+.19*(bedrock-z))
z+=accent*(3.7*rand(u,v,49.)+2.9*rand(u,v,32.))
z+=.10*(gaussian_filter(z,.59)-z)
# Above the plain there must be no exposed flat sheet at the foot of a slope.
# This also covers the geometric edge of the apron, including the river ford.
z=np.maximum(z,.3+.65*smooth(margin/223.)-.9*mound(river,0.,73.)*valley)
z=z*smooth(margin/65.)-.32*(1.-smooth(margin/86.))
z[margin<=0.]=-4.4
z=.87*z+.13*gaussian_filter(z,.74)
# Keep a far, soft silhouette even from the survey camera at 2.7 km.
# The outer grid cells get progressively larger. Preserve the inner geometry.
pad=68
def extend(coord):
    curve=np.geomspace(33.,691.,pad,dtype=F).cumsum()
    return np.r_[coord[0]-curve[::-1],coord,coord[-1]+curve].astype(F)
xs,ys=extend(xs),extend(ys)
x,y=np.meshgrid(xs,ys)
rimdist=np.maximum(np.abs(x-2800)-13789.,np.abs(y)-13639.)
outer=smooth((rimdist-35.)/2030.)
backdrop=(.38+.64*ridge(x,y,3090.,4))*(910.+1360.*mound(rimdist,6480.,3250.)+920.*mound(rimdist,12522.,1920.))
# Frame the low sun and open the pass behind the sovereign.
east=smooth((x-4200.)/7000.)
gap=mound(y-.465*(x+90.),0.,4730.)
apex=mound(y+.297*x,0.,3480.)
center=mound(y-.03*x,0.,2460.)
backdrop*=.96-east*(.18+.238*gap+.283*apex+.213*center)
z=np.pad(z,pad,mode='reflect')*(1.-outer)+outer*backdrop
rain=np.pad(rain,pad,mode='reflect')
print('QIN_RANGES',np.percentile(z,[30,60,90,99,99.95]),np.percentile(slope,[30,60,90,99,99.95]),flush=True)

sy,sx=np.gradient(z,ys,xs)
steep=np.sqrt(sx*sx+sy*sy)
cav=np.clip((z-gaussian_filter(z,3.5))/(10.+.024*z),-1.6,1.1)
ambient=.69+.167*cav+.12*smooth((z-gaussian_filter(z,12))/37.)-.036*rain
# Bake broad mountain self-shadow in the actual sun direction (25 degrees, +8).
from scipy.interpolate import RegularGridInterpolator as grid
sample=grid((ys,xs),z,method='linear',bounds_error=False,fill_value=0.)
blocked=np.zeros_like(z)
for offset in [45,93,157,241,390,562,780,1120,1510,2040,2640,3410]:
    h=sample((y+F(.4226*offset),x+F(.9063*offset)))-F(offset*.141)
    blocked=np.maximum(blocked,smooth((h-z)/(.068*offset+6.)))
sunlit=(1.-.74*blocked)
strata=np.clip(.58-.08*rain+.162*rand(x,y,267)+.109*rand(x,y,97)+.084*rand(x,y,39),0.,1.)
c=np.stack([ambient,sunlit,strata],axis=-1).astype(F)
z=(z/F(.44)).astype(F)
print('QIN_BASIN',z.shape,z.min(),z.max(),np.percentile(z,[10,30,90,95]))
np.savez(d/'Hinterland.npz',xs=xs,ys=ys,z=z,c=c)
