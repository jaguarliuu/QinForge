"""Prepare only the head, neck, eyes and hands used by QIN. Run under system Python."""
from pathlib import Path
import gzip,json,numpy as np
from collections import defaultdict
from scipy.spatial.transform import Rotation
here=Path(__file__).resolve().parent
src=here.parents[2]/'_work'/'Source'
out=here/'Data'
def obj(name):
    v=[];t=[];F=defaultdict(list);g='mesh'
    for s in (src/name).read_text(encoding='utf-8-sig').splitlines():
        if s.startswith('g '):g=s.split()[1]
        if s.startswith('v '):v.append([float(z) for z in s.split()[1:4]])
        if s.startswith('vt '):t.append([float(z) for z in s.split()[1:3]])
        if s.startswith('f '):F[g].append([(int(x.split('/')[0])-1,int(x.split('/')[1])-1) for x in s.split()[1:]])
    return np.array(v),np.array(t),F
v,uv,groups=obj('base.obj')
for key,k in [('asian-male-young',.79),('asian-male-old',.21),('universal-male-young-maxmuscle-averageweight',.29),('chin-width-incr',.44),('chin-prominent-incr',.29),('chin-height-incr',.26),('nose-hump-incr',.25),('nose-scale-depth-incr',.30),('eyebrows-angle-down',.22)]+[(side+'-'+key,amt) for side in ('r','l') for key,amt in [('cheek-volume-decr',.52),('cheek-bones-incr',.39),('eye-bag-incr',.37)]]:
    a=np.loadtxt(src/(key+'.target.gz'))
    v[a[:,0].astype(int)]+=a[:,1:]*k
def indices(faces):return np.array(sorted({i for f in faces for i,j in f}))
body=indices(groups['body'])
def to_cm(p):return p[:,[0,2,1]]*np.array([1,-1,1])
base=v[body,1].min()
scale=175/(v[body,1].max()-base)
def world(p):return to_cm(p-[0,base,0])*scale
P=world(v)
J={g:P[indices(faces)].mean(0) for g,faces in groups.items() if g.startswith('joint-')}
print(len(body),scale, P[body].min(0), P[body].max(0))
for name,pos in J.items():
    if any(n in name for n in ('-l-hand','-l-finger','-l-elbow','-l-eye','-head','spine-1','-neck')):print(name,np.round(pos,3))
for z in range(138,176,2):
    p=P[body];p=p[(abs(p[:,2]-z)<1)&(abs(p[:,0])<16)]
    print(z,'w',np.round(p[:,0].max(),2),'y',p[:,1].min().round(2),p[:,1].max().round(2))
V,T,G=obj('high-poly.obj')
conf=(src/'high-poly.mhclo').read_text('utf8').split('verts 0')[1]
mapping=np.array([[float(t) for t in s.split()] for s in conf.splitlines() if len(s.split())==9])
sx=abs(v[5399,0]-v[11998,0])/1.6482
sy=abs(v[791,1]-v[881,1])/2.7213
sz=abs(v[962,2]-v[5320,2])/2.2795
eyes=world(np.einsum('ijn,ij->in',v[mapping[:,:3].astype(int)],mapping[:,3:6])+mapping[:,6:9]*[sx,sy,sz])
print(G.keys(),len(V),len(eyes),eyes.min(0),eyes.max(0),sx,sy,sz)
def norm(a):return a/np.linalg.norm(a)
def jp(i,k):return J[f'joint-l-finger-{i}-{k}']
H=J['joint-l-hand']
ay=norm(H-(jp(3,1)+jp(4,1))/2)
ax=norm(np.cross(ay,jp(2,1)-jp(5,1)))
az=norm(np.cross(ax,ay))
basis=np.stack((ax,ay,az),axis=-1)
local=(P-H)@basis
print('HAND',basis,'arm',(J['joint-l-elbow']-H)@basis)
for i in range(1,6):
 print('digit',i,np.round([(jp(i,k)-H)@basis for k in range(1,5)],2))
weights=json.load(open(src/'weights.default.json'))['weights']
for k in ['wrist.L','finger2-1.L','metacarpal1.L','lowerarm02.L']:
 ii=np.array(weights[k])[:,0].astype(int);print(k,len(ii),local[ii].mean(0))
print('palm sections')
for y in range(0,-18,-1):
 m=local[body];m=m[(abs(m[:,1]-y)<.6)&(abs(m[:,0])<9)&(abs(m[:,2])<1.5)]
 if len(m):print(y,m[:,0].min().round(2),m[:,0].max().round(2))
def save(n,p,uv,fs):
    ix=indices(fs)
    ids=dict(zip(ix,range(len(ix))))
    data=dict(vertex=p[ix].round(6).tolist(),face=[[ids[i] for i,j in f] for f in fs],uv=[uv[j].tolist() for f in fs for i,j in f])
    print(n,len(ix),len(fs),np.min(data['uv'],axis=0),np.max(data['uv'],axis=0))
    if n=='grip':data['digits']=digits
    (out/(n+'.json')).write_text(json.dumps(data,separators=(',',':')))
# Slide the neck slightly back to give an erect listening posture.
def face_adjust(p):
    p=p.copy();x,y,z=p.T
    y+=1.78+.37*np.clip((z-148)/10,0,1)
    x*=1+.04*np.exp(-((z-155)/4)**2)
    y-=.32*np.exp(-((z-166.1)/1.6)**2-((abs(x)-3.5)/3)**2-((y+12)/3)**2)
    return p
save('eyes',face_adjust(eyes)-[0,.066,0],T,[f for f in G['mesh'] if not all(T[j,0]>.87 and T[j,1]<.13 for i,j in f)])
headfaces=[f for f in groups['body'] if all(P[i,2]>142.2 and abs(P[i,0])<12.8 for i,j in f)]
save('head',face_adjust(P),uv,headfaces)
handfaces=[f for f in groups['body'] if all(local[i,1]<12.5 and abs(local[i,0])<11 and abs(local[i,2])<12 for i,j in f)]
grip=local.copy()
digits={}
agenda={
 1:[[-3.31,-5.05,3.45],[-6.45,-7.28,3.59],[-7.51,-10.03,2.12]],
 2:[[-3.1,-11.8,3.82],[-5.51,-11.02,3.75],[-6.18,-8.23,3.44]],
 3:[[-3.5,-12.12,1.33],[-6.06,-10.42,1.28],[-6.16,-7.45,1.05]],
 4:[[-3.1,-11.7,-.95],[-5.68,-10.61,-.91],[-6.05,-7.7,-1.12]],
 5:[[-2.52,-11.1,-3.1],[-4.25,-11.35,-3.11],[-5.9,-9.93,-3.04]]}
for d in range(1,6):
    srcj=np.array([(jp(d,j)-H)@basis for j in range(1,5)])
    dst=srcj[0].copy()
    digits[d]=[dst.tolist()]
    for k in range(3):
        vec=srcj[k+1]-srcj[k]
        goal=norm(agenda[d][k]-dst)*np.linalg.norm(vec)
        axis=norm(np.cross(vec,goal))
        angle=np.arccos(np.clip(norm(vec)@norm(goal),-1,1))
        R=Rotation.from_rotvec(axis*angle).as_matrix()
        if d==1:
            R=Rotation.from_rotvec(norm(goal)*-.54).as_matrix()@R
        a=np.array(weights['finger%d-%d.L'%(d,k+1)])
        ii=a[:,0].astype(int)
        grip[ii]+=((local[ii]-srcj[k])@R.T+dst-local[ii])*a[:,1:2]
        dst+=goal
        digits[d].append(dst.tolist())
# Relax weighted junctions while protecting palm contact.
links=defaultdict(set)
for f in handfaces:
 for k,(i,j) in enumerate(f):links[i].update([f[k-1][0],f[(k+1)%len(f)][0]])
for _ in range(3):
    new=grip.copy()
    for i,nb in links.items():
        if grip[i,1]>-3:continue
        new[i]+=(grip[list(nb)].mean(0)-grip[i])*.16
    grip=new
for i in links:
    r=grip[i,:2]-[-3.65,-8.85]
    if np.linalg.norm(r)<1.56:grip[i,:2]=[-3.65,-8.85]+norm(r)*1.56
save('grip',grip,uv,handfaces)
for d in digits:print(d,np.round(digits[d][-1],3))
print('saved')
