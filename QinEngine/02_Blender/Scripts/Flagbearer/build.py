"""CH_SOL_001 • build with Blender --background --factory-startup -P build.py -- [final,validate,commands,draft]"""
import sys,math,random,os,json,time,traceback
from pathlib import Path
from math import sin,cos,tau,pi,atan2,asin,acos,sqrt,exp,radians,atan
import bpy,bmesh,numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
DATA=D/'Data'
OUT=ROOT/'02_Blender'/'Characters'/'CH_SOL_001'
PRE=ROOT/'05_Cinematics'/'CH_SOL_001'
EXP=ROOT/'03_Exports'/'CH_SOL_001'
TMP=ROOT/'_work'/'Checks'
for folder in [OUT,EXP,PRE,TMP,ROOT/'00_Documentation'/'CH_SOL_001']:folder.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['full']
mode=args[0]
def include(n):
    f=D/(n+'.py')
    exec(compile(f.read_text('utf-8-sig'),str(f),'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.01;s.unit_settings.length_unit='CENTIMETERS'
s.render.fps=30
s.render.engine='CYCLES'
s.cycles.samples=12;s.cycles.use_denoising=True
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=6
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
try:
    cp=bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type='OPTIX';cp.refresh_devices()
    for dev in cp.devices:dev.use=dev.type=='OPTIX'
    if any(d.use for d in cp.devices):s.cycles.device='GPU'
    print('Device:',[(d.name,d.use) for d in cp.devices])
except Exception as e:print('Cycles device',e)
bpy.context.preferences.filepaths.save_version=0
random.seed(1820)
R=random.uniform
def collection(label,parent=None):
    o=bpy.data.collections.new(label);(parent or s.collection).children.link(o);return o
CHAR=collection('01  |  CH_SOL_001   •   Qin signalman')
STAGE=collection('02  |  Studio   •   do not export')
CC={}
def group(n):
    global current
    if n not in CC:CC[n]=collection(n,CHAR)
    current=CC[n]
def link(o,c=None):
    (c if c!=None else current).objects.link(o)
    return o
def clamp(x,a=0,b=1):return max(a,min(x,b))
def smooth(x):
    x=clamp(x);return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
def spl(tab,t):
    if t<=tab[0][0]:return tab[0][1]
    for i in range(1,len(tab)):
        if tab[i][0]>=t:
            a,x=tab[i-1];b,y=tab[i];return lerp(x,y,(t-a)/(b-a))
    return tab[-1][1]
def cubic(P,t):
    t=clamp(t)*(len(P)-1)
    i=min(int(t),len(P)-2);t-=i
    a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(i+2,len(P)-1)]
    return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d)))
def sample(P,n):
    P=[V(p) for p in P];return [cubic(P,i/n) for i in range(n+1)]
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def qrot(a,d):return Q(V(a),radians(d))
def weights(w):
    if isinstance(w,str):return {w:1.0}
    if not w:return {}
    w={k:v for k,v in w.items() if v>.0001}
    total=sum(w.values());return {k:v/total for k,v in w.items()}
def blend(a,b,t):return {a:1-clamp(t),b:clamp(t)}
def choose(w,p,t=0,j=0):return weights(w(p,t,j) if callable(w) else w)
def lin(hex):
    if isinstance(hex,str):
        return tuple(((int(hex[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
    return tuple(hex)
class Mesh:
    def __init__(self,name,mat,w='head'):
        self.name=name;self.default=mat;self.w=w
        self.v=[];self.f=[];self.m=[];self.uv=[];self.vg=[];self.col=[]
    def vert(self,p,w=None,col=(1,1,1,1),t=0,j=0):
        self.v.append(tuple(p));self.vg.append(choose(self.w if w is None else w,p,t,j));self.col.append(col)
        return len(self.v)-1
    def face(self,idx,m=None,uv=None,rev=False):
        if len(idx)<3:return
        if uv is None:
            p=np.asarray([self.v[i] for i in idx])
            u=p[1]-p[0];u/=max(np.linalg.norm(u),.0001)
            n=np.cross(u,p[-1]-p[0]);n/=max(np.linalg.norm(n),.0001)
            uv=np.stack((p@u,p@np.cross(n,u)),axis=-1)/32.
        self.f.append(list(reversed(idx)) if rev else idx);self.m.append(m or self.default)
        self.uv.extend(reversed(uv) if rev else uv)
    def grid(self,rows,wrap=False,m=None,rev=False,tiles=(1,1),cap=False,cyclic=False):
        N=len(rows[0]);K=len(rows)
        for i in range(K if cyclic else K-1):
            for j in range(N if wrap else N-1):
                r=(j+1)%N;k=(i+1)%K
                a=tiles[0]/(N if wrap else N-1);b=tiles[1]/(K if cyclic else K-1)
                self.face([rows[i][j],rows[i][r],rows[k][r],rows[k][j]],m(i,j) if callable(m) else m,[(j*a,i*b),((j+1)*a,i*b),((j+1)*a,(i+1)*b),(j*a,(i+1)*b)],rev)
        if cap:
            self.face(rows[0],m if isinstance(m,str) else None,rev=not rev)
            self.face(rows[-1],m if isinstance(m,str) else None,rev=rev)
    def tube(self,pts,r,n=7,m=None,w=None,hint=None,cap=True,cyclic=False,col=None):
        pts=[V(p) for p in pts];rows=[];x=V(hint) if hint is not None else None;length=0
        for i,p in enumerate(pts):
            t=i/(len(pts)-1);d=(pts[(i+1)%len(pts) if cyclic else min(i+1,len(pts)-1)]-pts[i-1 if cyclic else max(i-1,0)]).normalized()
            if x is None or abs(d.dot(x))>.995:x=d.orthogonal().normalized()
            y=d.cross(x).normalized();x=y.cross(d).normalized()
            rad=r(t) if callable(r) else r
            rx,ry=rad if type(rad) in (tuple,list) else (rad,rad)
            if i:length+=(p-pts[i-1]).length
            rows.append([self.vert(p+x*(rx*cos(j*tau/n))+y*(ry*sin(j*tau/n)),w,col or (1,1,1,1),t,j) for j in range(n)])
        self.grid(rows,True,m,tiles=(tau*rx/24,length/24),cap=cap and not cyclic,cyclic=cyclic)
    def oval(self,ctr,radii,n=16,k=10,m=None,w=None,rot=None):
        c=V(ctr);rx,ry,rz=radii
        rows=[]
        for i in range(k+1):
            a=lerp(-pi/2+.021,pi/2-.021,i/k)
            row=[]
            for j in range(n):
                b=j*tau/n;p=V((rx*cos(a)*cos(b),ry*cos(a)*sin(b),rz*sin(a)))
                row.append(self.vert(c+(rot@p if rot else p),w))
            rows.append(row)
        self.grid(rows,True,m,tiles=(tau*rx/24,pi*rz/24),cap=True)
    def finish(self,sub=0,smooth_faces=True,bevel=0,c=None,solid=0):
        assert self.f,self.name
        me=bpy.data.meshes.new(self.name);me.from_pydata(self.v,[],self.f);me.update()
        obj=link(bpy.data.objects.new(self.name,me),c)
        order=list(dict.fromkeys(self.m))
        for m in order:me.materials.append(MAT[m])
        me.polygons.foreach_set('material_index',np.array([order.index(m) for m in self.m],dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),bool(smooth_faces),dtype=bool))
        assert len(self.uv)==len(me.loops),(self.name,len(self.uv),len(me.loops))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(self.uv,dtype=np.float32).ravel())
        if any(col!=(1,1,1,1) for col in self.col):
            me.color_attributes.new(name='Dye',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',np.array(self.col,dtype=np.float32).ravel())
        wg={}
        for i,w in enumerate(self.vg):
            for k,val in w.items():wg.setdefault(k,{}).setdefault(round(val,5),[]).append(i)
        for k,ws in wg.items():
            g=obj.vertex_groups.new(name=k)
            for val,ids in ws.items():g.add(ids,val,'REPLACE')
        if sub:
            mod=obj.modifiers.new('Silhouette','SUBSURF');mod.levels=1;mod.render_levels=sub
        if solid:
            mod=obj.modifiers.new('Selvedge','SOLIDIFY');mod.thickness=solid;mod.offset=-1;mod.use_even_offset=False
        if bevel:
            mod=obj.modifiers.new('Worn edge','BEVEL');mod.width=bevel;mod.segments=2;mod.harden_normals=True
            mod=obj.modifiers.new('Face normals','WEIGHTED_NORMAL');mod.keep_sharp=True
        return obj
def readmesh(m,data,func,rev=False):
    for p in data['vertex']:m.vert(func(V(p)))
    u=iter(data['uv'])
    for face in data['face']:m.face(face,uv=[next(u) for j in face],rev=rev)
def anatomy(n):return json.loads((DATA/(n+'.json')).read_text())
def light(name,pos,target,watts,size,rgb):
    l=bpy.data.lights.new(name,'AREA');l.energy=watts*10000;l.shape='DISK';l.size=size;l.color=rgb
    a=link(bpy.data.objects.new(name,l),STAGE);a.location=pos;a.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    return a
def camera(name,pos,target,focal,ortho=None):
    cd=bpy.data.cameras.new(name);cd.lens=focal;cd.clip_start=.2;cd.clip_end=9000;cd.sensor_fit='HORIZONTAL'
    if ortho:cd.type='ORTHO';cd.ortho_scale=ortho
    a=link(bpy.data.objects.new(name,cd),STAGE);a.location=pos;a.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    return a
def render(c,n,w,h,samples=12,dest=TMP):
    s.camera=c;s.cycles.samples=samples
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=str(dest/(n+'.png'));bpy.ops.render.render(write_still=True)
def world():
    s.world=bpy.data.worlds.new('Porcelain');s.world.color=(.33,.301,.28)
    light('A • High softbox',(-170,-220,310),(0,0,133),135,180,(1,.849,.715))
    light('B • Silk',(190,-155,172),(0,0,120),61,180,(.79,.875,1))
    light('C • Sunset',(90,136,225),(0,0,150),194,108,(1,.768,.546))
    light('D • Eye',(-23,-138,170),(0,0,160),4,46,(1,.95,.9))
include('surfaces')
world()
include('portrait')
if mode=='hair':
    render(camera('Front',(-9,-115,164),(0,-2,164),101),'hair',800,970,18)
    render(camera('Side',(98,-39,164),(0,-1,164),95),'profile',730,870)
    render(camera('Rear',(-70,80,174),(0,1,164),93),'rear',730,870)
elif mode=='study':
    render(camera('Face',(0,-95,162),(0,-4,162),96,24),'face',896,1120,24)
    render(camera('Profile',(92,-35,161),(0,-2,162),94),'side',730,840)
    render(camera('Grasp',(-23,-49,111),(0,0,111),88),'grasp',690,690)
else:include('figure')
