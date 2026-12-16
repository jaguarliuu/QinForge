import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
import bmesh,numpy as np
scene=fresh()
rng=random.Random(298002)
JET='101116'; SILK='171719'; WINE='711e16'; RED='92281b'; COAL='0a0c10'; LAC='22181a'
BROC='262022'; THREAD='88603b'; AGED='9a6c3a'; COPPER='6c482a'; JADE='698579'
INK='1b1919'; BRIM='4b3526'; SKIN='85432b'
STAND=(-129.04,-1.033,108.006)
# Part of our original signalman's anatomy, shaped to fit the court costume.
def portrait():
    source=Path(__file__).resolve().parents[3]/'QinEngine'/'03_Exports'/'CH_SOL_001'/'CH_SOL_001_Game.blend'
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        dst.objects=['SK_SOL_001']
    o=dst.objects[0]
    o.name='SM_Visage'
    bpy.context.collection.objects.link(o)
    o.modifiers.clear();o.parent=None;o.matrix_world=Matrix.Identity(4)
    me=o.data
    wanted={g.index for g in o.vertex_groups if g.name.startswith(('head','eye','lid','neck'))}
    keep={v.index for v in me.vertices if v.co.z>142 and any(g.group in wanted and g.weight>.25 for g in v.groups)}
    bm=bmesh.new();bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context='VERTS')
    bm.to_mesh(me);bm.free()
    for v in me.vertices:
        x,y,z=v.co
        jaw=max(0.,1.-abs((z-155.)/6.))
        v.co=(-y*1.058-1.82+jaw*.44,x*(1.078+jaw*.088),159.+(z-150.)*1.034)
    me.update()
    exchange(o,loc=STAND)
portrait()
class Tailor(Model):
    def __init__(self,name):
        super().__init__(name,'Royal')
        self.keys=[];self.deform=None
    def vert(self,p,col,uv=(0.,0.),fx=None):
        idx=super().vert(p,col,uv,fx)
        if self.deform:
            delta,arc=self.deform(V(p),self.fx[idx])
            self.keys.append(tuple(delta)+tuple(arc))
        else:self.keys.append((0.,)*6)
        return idx
    def stitch(self):
        o=self.create()
        me=o.data
        ids=np.zeros(len(me.loops),dtype=np.int32)
        me.loops.foreach_get('vertex_index',ids)
        poses=np.asarray(self.keys,dtype='f')[ids]*100.
        for j in range(3):
            uv=me.uv_layers.new(name='Cue '+str(j))
            buf=poses[:,j*2:j*2+2].copy()
            buf[:,1]=1.-buf[:,1]
            uv.data.foreach_set('uv',buf.ravel())
        me.uv_layers.active_index=0
        me.update()
        return exchange(o,loc=STAND,tags=['TSWind'])
m=Tailor('SM_Regent')
def sheet(func,nu,nv,color,uv=None,fx=None,rev=False,sm=True):
    prev=None
    for j in range(nv+1):
        row=[]
        v=j/nv
        for i in range(nu+1):
            u=i/nu
            c=color(u,v) if callable(color) else color
            coords=uv(u,v)if uv else (u,v)
            key=fx(u,v) if callable(fx) else fx
            row.append(m.vert(func(u,v),c,coords,key))
        if prev:m.strip(prev,row,False,sm,rev)
        prev=row
# Revolved, tailored panels. Extra course length towards the back forms the train.
sil=[(0.,.343,.488,.0,1.09),(.032,.34,.48,.022,.946),(.085,.323,.464,.047,.66),
(.15,.298,.425,.096,.425),(.23,.266,.378,.195,.24),(.36,.225,.308,.397,.094),
(.55,.191,.248,.714,.027),(.705,.162,.205,1.009,0.),(.77,.171,.212,1.157,0.),
(.87,.179,.244,1.371,0.),(.947,.157,.253,1.484,0.),(.98,.121,.158,1.546,0.),(1.,.097,.108,1.57,0.)]
def interp(v,keys):
    for j in range(1,len(keys)):
        b=keys[j]
        if v<=b[0]+.00001:
            a=keys[j-1]
            t=(v-a[0])/(b[0]-a[0])
            return [mix(x,y,t)for x,y in zip(a[1:],b[1:])]
    return keys[-1][1:]
def body(theta,v,lift=0):
    dx,dy,z,train=interp(v,sil)
    back=max(0.,-cos(theta))
    f=(1.-ease(ramp(v,.09,.70)))
    phase=theta+.056*sin(3.7*v+theta*3)
    w=.55*cos(12.*phase+.4)+.31*cos(19.*phase+1.2)+.26*sin(28.*phase-v*6)
    fold=(.009+.037*f)*w
    x=.007+cos(theta)*(dx+fold+lift)
    y=sin(theta)*(dy+fold+lift)
    x-=train*pow(back,2.23)*(.98+.046*cos(6.*theta))
    y+=train*.27*sin(theta)*back+.055*train*sin(3.9*v-.2)
    backfloor=(1.-ramp(v,.0,.29))*back
    z+=.008+f*(1.-back)*.017+.025*backfloor*(w+.94)+lift*backfloor
    z+=.006*sin(theta*7+v*18)*f
    # Fine compression immediately above and below the belt.
    if .59<v<.86:
        x+=.0085*cos(theta)*sin(v*99.+sin(5.*theta)+v*2)*sin(pi*(v-.59)/.27)
    return V((x,y,z))
def coatMask(v):return (1.,1.-ease(ramp(v,.04,.69)))
def patch(t0,t1,v0,v1,lift,col,steps,rows,slot='Royal',fx=None):
    m.use(slot)
    sheet(lambda u,v:body(mix(t0,t1,u),mix(v0,v1,v),lift),steps,rows,col,
          uv=lambda u,v:(mix(t0,t1,u)*.238,mix(v0,v1,v)*1.68),
          fx=lambda u,v:coatMask(mix(v0,v1,v)) if fx==None else fx)
patch(0,tau,0,1,0,lambda u,v:tint(SILK,.82+.19*sin(u*35.)+.08*cos(v*8.)),192,98)
# Lower border, double-turned vermilion facing and a hairline of gold.
for a,b,l,c,slot in [(0,.018,.004,WINE,'Royal'),(.0179,.021,.006,Gold,'Filament'),(.0209,.067,.005,LAC,'Royal'),(.065,.069,.007,AGED,'Filament'),(.068,.075,.006,WINE,'Royal')]:
    patch(0,tau,a,b,l,c,192,5,slot)
for sign in [-1,1]:
    for u,w,l,c,slot in [(.49,.246,.006,WINE,'Royal'),(.58,.128,.009,RED,'Royal'),(.50,.012,.011,Gold,'Filament'),(.686,.012,.013,AGED,'Filament'),(.75,.28,.004,JET,'Royal'),(1.008,.018,.008,BRIM,'Filament')]:
        a,b=sorted((pi+sign*u,pi+sign*(u+w)))
        patch(a,b,.022,.704,l,c,max(3,int(w*37)),68,slot)
    # Tall panel on the front of the skirt.
    a,b=sorted((sign*.157,sign*.37))
    patch(a,b,.075,.69,.007,WINE,13,56)
patch(pi-.523,pi+.523,.025,.72,.012,BROC,55,80)
for s in [-1,1]:
    for aa,w,c,slot in [(.449,.064,BRIM,'Royal'),(.476,.012,THREAD,'Filament'),(.439,.008,Gold,'Filament'),(.52,.008,COPPER,'Filament')]:
        a,b=sorted((pi+s*aa,pi+s*(aa+w)))
        patch(a,b,.025,.71,.016,c,3,76,slot)
patch(pi-.62,pi+.62,.725,.945,.009,JET,64,33)


# Thread is laid on the actual folds using panel coordinates.
def broider(points,y0,y1,width=.022,span=.403,lift=.0195,col=THREAD):
    m.use('Filament')
    last=None
    for a,b in zip(points,points[1:]):
        h=max(1,int(abs(b[1]-a[1])*(y1-y0)*151+abs(b[0]-a[0])*span*48))
        for j in range(h+1):
            if j==0 and last:continue
            u=mix(a[0],b[0],j/h);v=mix(y0,y1,mix(a[1],b[1],j/h))
            t=pi+u*span
            dtheta=width if a[1]!=b[1] else 0.
            dv=width*.137 if a[0]!=b[0] else 0.
            # Filaments have a ridge and two darker edges.
            strip=[m.vert(body(t+dtheta*k,v+dv*k,lift+.001*(1.-abs(k))),tint(col,1.-.23*abs(k)),(t*.32,v*1.7),coatMask(v))for k in (-1.,0.,1.)]
            if last:m.strip(last,strip,False,True,False)
            last=strip
def glyph(base,top,i,scale=1.):
    for side in [-1,1]:
        def chain(coords,w,col):broider([(x*.1*side,y*.05)for x,y in coords],base,top,w,.405*scale,.0188 if i<6 else .014,col)
        chain([(1,1),(1,6),(4,6),(4,9),(9,9),(9,3),(6,3),(6,6),(7.5,6),(7.5,4.7)],.022,THREAD)
        chain([(3,1),(9.8,1),(9.8,12),(6,12),(6,16),(3,16),(3,12),(4.5,12),(4.5,14)],.017,COPPER)
        chain([(1.2,8),(1.2,18),(7.8,18),(7.8,14),(9.5,14),(9.5,19.4),(2,19.4)],.022,AGED if i==7 else THREAD)
        chain([(2,8.8),(2,10.7),(8.3,10.7)],.013,AGED)
for k in range(6):glyph(.067+k*.101,.159+k*.101,k)
glyph(.78,.932,7,1.36)
# Circular breast clasp, vermilion inner collar and layered lapels.
def band(rows,c,slot='Royal',n=80):
    m.use(slot)
    m.rings([(x,0,z,a,b)for z,x,a,b in rows],c,n,caps=False)
band([(1.462,.006,.122,.131),(1.584,.004,.098,.108),(1.616,.0,.085,.093)],'d0b68a')
band([(1.46,-.002,.157,.18),(1.58,-.015,.113,.124),(1.611,-.006,.091,.103)],WINE)
band([(1.464,-.018,.158,.204),(1.565,-.026,.119,.153),(1.591,-.024,.111,.135)],JET)
band([(1.568,-.026,.122,.1535),(1.578,-.026,.120,.149)],THREAD,'Filament')
# Gold lapel edges over crossed black brocade.
for sign in (-1,1):
    def lapel(u,v,offset=.0):
        t=min(1.,v*1.02)
        y=sign*mix(.121,-.154,t)+(u-.5)*.055
        z=1.576-.523*v
        drape=ease(ramp(v,.04,.33))
        hem=ease(ramp(v,.64,.96))
        trim=(.013 if sign<0 else .002)
        x=.008+(.128+.064*drape-.031*hem)*sqrt(max(.04,1.-(y/(.236-.021*hem))**2))
        x+=trim*(1.-hem)-.020*ease(ramp(v,.85,1.))
        x+=.0025*sin(v*17.+u*3.5)
        return V((x+offset,y,z))
    m.use('Royal')
    sheet(lapel,8,26,LAC)
    sheet(lambda u,v:lapel(u*.22,v,.006),2,26,WINE)
    m.use('Filament');sheet(lambda u,v:lapel(u*.049+.22,v,.007),2,36,THREAD)
    sheet(lambda u,v:lapel(u*.052+.871,v,.009),2,32,COPPER)
    for j in range(14):
        a=.098+j*.056
        if sign>0 and .36<a<.57:continue
        path=[lapel(u,v,.008)for u,v in [(.565,a),(.765,a+.016),(.567,a+.033),(.33,a+.016),(.565,a)]]
        line(m,path,THREAD,.0016,.0018)
# Waist, wrapped leather, stitched piping, and plaques.
band([(.955,0,.186,.224),(1.036,.0,.183,.219),(1.115,.0,.185,.229)],WINE)
band([(.976,0,.193,.228),(1.08,.0,.193,.228)],LAC)
for z in [.978,.990,1.062,1.077]:
    band([(z-.002,0,.194,.229),(z+.002,0,.194,.229)],Gold,'Filament')
for j in range(16):
    t=tau*j/16.
    pivot=V((cos(t)*.196,sin(t)*.231,1.028))
    basis=Matrix.Rotation(t,3,'Z')
    if j in (0,8):
        wh=.112
        m.use('Filament').box(pivot,(.022,.129,.107),AGED,basis)
        m.use('Royal').box(pivot+basis@V((.014,0,0)),(.009,.109,.09),LAC,basis)
        m.use('Filament')
        for q in range(3):
            size=.082-.021*q
            for sign in (-1,1):
                m.box(pivot+basis@V((.023,sign*size*.5,0)),(.008,.005,size+.002),Gold,basis)
                m.box(pivot+basis@V((.023,0,sign*size*.5)),(.008,size-.002,.005),AGED,basis)
        m.ball(pivot+basis@V((.025,0,0)),(.016,.016,.016),JADE,12,8)
    else:
        m.use('Filament').box(pivot,(.012,.055,.054),COPPER,basis)
        m.box(pivot+basis@V((.006,0,0)),(.007,.031,.031),Gold,basis@Matrix.Rotation(pi/4,3,'X'))
        for sy in (-1,1):m.ball(pivot+basis@V((.009,.032*sy,0)),.004,AGED,8,4)


# A two-pose presentation sleeve with a gravity-dependent fold and a bowed
# path between rest and salute. t measures distance along the arm.
sleeve_profile=[
 (0.,-.018,.204,1.510,.055,.062,.086),
 (.097,-.015,.23,1.447,.096,.124,.136),
 (.25,-.006,.293,1.355,.107,.111,.147),
 (.425,.0,.337,1.231,.132,.139,.197),
 (.56,.014,.36,1.158,.143,.134,.276),
 (.76,.138,.347,1.117,.137,.134,.404),
 (.93,.242,.338,1.092,.137,.136,.478),
 (1.0,.299,.338,1.081,.141,.144,.521)]
salute_profile=[
 (0.,-.018,.204,1.510,.055,.062,.086),
 (.097,-.007,.236,1.456,.098,.126,.135),
 (.25,.038,.331,1.447,.11,.109,.158),
 (.425,.081,.439,1.417,.125,.112,.224),
 (.56,.122,.495,1.396,.139,.118,.361),
 (.76,.194,.568,1.465,.147,.124,.480),
 (.93,.258,.632,1.531,.15,.134,.534),
 (1.,.289,.657,1.566,.151,.134,.585)]
def sleeve(t,angle,side,cue=False,relief=0.):
    x,y,z,width,high,low=interp(t,salute_profile if cue else sleeve_profile)
    drape=.5-.5*sin(angle)
    p=angle+.083*sin(t*6.-angle*3.)
    wr=.008*sin(6.*p+3.*t)+.007*sin(10.*p+6.*t)+drape*.012*sin(16.*p+t*7.)
    wr+=.012*cos(5.*angle-12.*t)*sin(t*pi)**2
    spread=(width+wr+relief)*cos(angle)
    dz=(high+wr+relief)*max(0.,sin(angle))+(low+.026*sin(angle*7.+t*3.)+relief)*min(0.,sin(angle))
    root=1.-ease(ramp(t,.02,.54))
    dx=sin(angle)*root*(.07+.04*sin(pi*t))+.022*cos(angle*6.)*drape
    if cue:
        dx+=-.65*spread-.066*drape*t
        dy=.79*spread
    else:
        dx-=.095*drape*t+.14*spread
        dy=spread
    return V((x+dx,(y+dy)*side,z+dz*(1.-.68*root)))
def arm_motion(p,fx):
    t,a=fx[0]-2.,fx[1]
    return sleeve(t,a,1,True)-sleeve(t,a,1),V((.05,.09,.052))*sin(t*pi*.61)
for s in [-1,1]:
    if s==1:m.deform=arm_motion
    def layer(a,b,c,off,n,slot):
        m.use(slot)
        sheet(lambda u,v:sleeve(mix(a,b,v),u*tau,s,False,off),64,n,c,
            uv=lambda u,v:(u,mix(a,b,v)),fx=lambda u,v:(2.+mix(a,b,v),u*tau),rev=s<0)
    layer(0.,1.,JET,0,53,'Royal')
    # The sleeve cap tucks under the shoulder seam.
    def upper(u,v):
        p=sleeve(0.,u*tau,s,False)
        return p.lerp(V((-.011,s*.117,1.467)),v)
    m.use('Royal')
    sheet(upper,64,6,JET,fx=lambda u,v:(2.,u*tau),rev=s>0)
    for a,b,c,off,n,slot in [(.78,.96,BROC,.004,19,'Royal'),(.80,.817,THREAD,.006,3,'Filament'),(.868,.876,BRIM,.007,2,'Filament'),(.928,.943,AGED,.008,2,'Filament'),(.952,1.,WINE,.009,5,'Royal'),(.978,.987,Gold,.011,2,'Filament')]:
        layer(a,b,c,off,n,slot)
    m.use("Royal")
    # Bring the inner lining to a converging sleeve rather than a folded star.
    def liner_motion(p,fx):
        t,a=fx[0]-2.,fx[1]
        dv=1.-t
        hand=(V((.213,.611,1.362))-V((.232,.341,.98)))
        return (sleeve(1.,a,1,True)-sleeve(1.,a,1))*(1.-dv)+hand*dv,V((.05,.09,.052))*.94
    if s==1:m.deform=liner_motion
    def lining(u,v):
        p=sleeve(1.,u*tau,s)
        return p.lerp(V((.232,s*.341,.98)),v)
    sheet(lining,64,8,COAL,fx=lambda u,v:(3.-v,u*tau),rev=s<0)
    m.deform=None
    if s==1:
        def hand_move(p,fx):
            pivot=V((.267,.337,1.077))
            turn=Matrix.Rotation(.72,3,'Z')@Matrix.Rotation(-.53,3,'Y')
            return (V((.28,.652,1.562))+turn@(p-pivot))-p,V((.084,.095,.10))
        m.deform=hand_move
    m.defaultfx=(4.,1.)
    m.use('Royal')
    # The fingers close around a broad ivory court tablet.
    # Shape an articulated cuff around the complete wrist line.
    C=V((.335,.321*s,1.100));D=V((.223,.308*s,1.067));T=(C-D).normalized()
    m.rod(D,C,.053,COAL,24,.051)
    m.rod(C-.043*T,C,.064,WINE,24,.054)
    m.use('Filament')
    for h,radius in [(.002,.055),(.009,.057),(.041,.065)]:
        m.rod(C-h*T,C-(h+.0034)*T,radius,AGED,26,caps=False)
    m.use('Royal')
    hand=json.loads((Path(__file__).parent/'Grip.json').read_text())
    # Local grip coordinates in centimetres. Align the knuckles with the tally.
    ids=[]
    turn=Matrix.Rotation(.36,3,'Y')
    r=Matrix.Rotation(atan2(3.65,8.85),3,'Z')
    for px,py,pz in hand['vertex']:
        a,b,c=r@V((px+3.65,py+8.85,pz))
        p=V((-.01014*b,.01014*s*a,.01014*c))
        p=V((.396,.336*s,1.086))+turn@p
        if p.x<.318:
            t=ease(ramp(p.x,.214,.318))
            goal=V((.248,.311*s,1.078)).lerp(V((p.x,.321*s,1.1)),t)
            p=goal.lerp(p,t)
        ids.append(m.vert(p,tint(SKIN,.91+.08*cos(c*.78)),(p.x,p.z)))
    for f in hand['face']:
        m.face([ids[k]for k in f],sm=True,rev=s<0)
    if s==1:
        # Lacquer command tally with jade insets and three narrow bands.
        turn=Matrix.Rotation(.36,3,'Y')
        P=V((.396,.336,1.086))
        m.use('Royal').box(P+turn@V((0,0,.182)),(.020,.068,.246),LAC,turn)
        m.rod(P+turn@V((0,0,-.13)),P+turn@V((0,0,.081)),.015,LAC,12)
        m.use('Filament')
        for dz in [-.111,-.097,.063,.075]:
            m.rod(P+turn@V((0,0,dz)),P+turn@V((0,0,dz+.006)),.0175,AGED,12)
        m.use('Filament')
        for h,w,c in [(-.128,.014,AGED),(.144,.012,AGED),(.172,.012,Gold),(.198,.011,AGED),(.294,.028,JADE)]:
            m.box(P+turn@V((0,0,h)),(.022,.055,w),c,turn)
        for sign in (-1,1):
            m.box(P+turn@V((0,.032*sign,.182)),(.024,.004,.246),Gold,turn)
    if s==-1:
        # A ring of carved jade hanging by its vermilion braided loop.
        fast=V((.396,-.336,1.086));face=Matrix.Rotation(.21,3,'Z')
        disc=V((.407,-.343,.946))
        knot=disc+V((0,0,.057))
        for b in [-1,1]:
            m.use('Royal').rod(fast+V((0,b*.004,.008)),knot+V((0,b*.008,0)),.0035,RED,7)
        m.use('Filament').ball(knot,.009,Gold,12,6)
        for j in range(4):
            m.rod(knot+V((0,0,.003*j)),knot+V((0,0,.003*j+.002)),.0085,AGED,8)
        def disk(u,v):
            a=tau*u
            return disc+face@V((.006*cos(tau*v),(.032+.014*sin(tau*v))*cos(a),(.032+.014*sin(tau*v))*sin(a)))
        m.use('Royal')
        sheet(disk,56,16,'608378')
        for R in (.0175,.046):
            m.use('Filament')
            line(m,[disc+face@V((.001,R*cos(tau*i/48),R*sin(tau*i/48)))for i in range(49)],AGED,.0024,.0034)
        tie=disc-V((0,0,.044))
        m.use('Filament').ball(tie,.007,Gold,10,6)
        m.use('Royal')
        for j in range(22):
            a=tau*j/22.
            tail=V((.008+.014*sin(a),.014*cos(a),-.089-.016*rng.random()))
            m.rod(tie,tie+tail,.0028,tint(WINE,1+rng.random()),7,.0016,True)
    m.deform=None
    m.defaultfx=(0.,0.)


# Crown. Nine strands each side, black lacquered ash with gilded corner shoes.
m.use('Royal')
m.rings([(-.018,0,1.772,.119,.103),(-.018,0,1.799,.126,.105),(-.026,0,1.884,.118,.102),(-.027,0,1.94,.131,.111)],COAL,48,sm=True,caps=False)
for z,dx,dy,w in [(1.783,.126,.109,.006),(1.799,.129,.108,.005),(1.884,.122,.104,.006),(1.925,.134,.113,.013)]:
    m.use('Filament')
    m.rings([(-.02,0,z,dx,dy),(-.02,0,z+w,dx,dy)],THREAD,48,caps=False)
for k in range(22):
    t=k*tau/22.
    p=V((-.023+.123*cos(t),.108*sin(t),1.844))
    m.box(p,(.006,.011,.071),BRIM,Matrix.Rotation(t,3,'Z'))
    m.ball(p+V((0,0,.016)),.0048,AGED,8,4)
m.rod((-.046,-.144,1.85),(-.046,.144,1.85),.006,Gold,9)
for side in (-1,1):
    m.ball((-.046,side*.145,1.85),(.013,.016,.013),JADE,14,8)
    m.rod((-.046,side*.147,1.85),(-.033,side*.139,1.727),.002,Red,6)
    m.ball((-.033,side*.139,1.721),(.007,.007,.017),Gold,12,7)
m.box((-.149,0,1.849),(.016,.067,.112),BRIM)
m.use('Royal').box((-.16,0,1.849),(.007,.057,.099),COAL)
m.use('Filament')
for k in (-1,1):
    m.box((-.166,k*.022,1.849),(.005,.003,.091),AGED)
    m.box((-.166,0,1.849+k*.044),(.005,.042,.003),AGED)
    line(m,[(-.166,0,1.849+k*.034),(-.166,.013,1.849+k*.021),(-.166,0.,1.849),(-.166,-.013,1.849+k*.021),(-.166,0,1.849+k*.034)],Gold,.003,.0025)
def crown_point(x,y):
    return V((x,y,1.951-.059*x+.019*(x/.263)**2+.003*(y/.149)**2))
for j,(z,w,h,c,slot)in enumerate([(-.014,.264,.144,BRIM,'Filament'),(-.012,.269,.147,Gold,'Filament'),(-.009,.27,.148,COAL,'Royal'),(.001,.269,.148,COAL,'Royal'),(.004,.269,.148,AGED,'Filament'),(.008,.258,.143,COAL,'Royal')]):
    m.use(slot)
    sheet(lambda u,v:crown_point(w*(2*u-1.),h*(2*v-1.))+V((0,0,z)),24,10,c)
    if j in (1,2,4,5):
        for sign in [-1,1]:
            for axis in [0,1]:
                pts=[crown_point(w*(i/16.-1.)if axis==0 else sign*w,h*(i/16.-1.)if axis==1 else sign*h)+V((0,0,z-.003))for i in range(33)]
                line(m,pts,c,.004,.006 if j!=2 else .012)
for side in (-1,1):
    for k in range(9):
        y=(k-4)*.032
        first=crown_point(.249*side,y)-V((0,0,.011))
        prev=first
        count=16 if side<0 else 17
        for j in range(count):
            u=(j+1.)/count
            m.defaultfx=(5.,u)
            cur=first+V((-.006*u*u,.008*u*u,-u*(.284+.0013*(4-abs(k-4)))))
            m.use('Royal').rod(prev,cur,.00168,BRIM,5,caps=False)
            c=[Gild,LAC,Verde,Gild,LAC,LAC,JADE,LAC][j%8]
            if j==count-1:c=JADE
            size=.0064 if j<count-1 else .0092
            m.use('Filament' if c in [Gild,JADE]else 'Royal')
            m.ball(cur,(size,size,size*1.22),c,9,5)
            prev=cur
m.defaultfx=(0.,0.)
# A beard ending inside the collar. Individual silk strands temper the silhouette.
m.use('Royal')
m.rings([(.116,0.,1.507,.008,.010),(.103,0.,1.565,.029,.038),(.085,0.,1.62,.035,.061),(.082,0.,1.646,.023,.051)],COAL,28,True,False)
for j in range(49):
    y=rng.uniform(-.05,.05)
    m.rod((.117-abs(y)*.32,y,1.632),(.125,.66*y,1.545+rng.uniform(-.019,.022)),.00156,tint('221c1a',rng.uniform(.55,1.4)),4,top=.00019,caps=False)
m.stitch()
for img in tuple(bpy.data.images):
    if img.source=='FILE' and not img.packed_file and img.users:
        try:img.pack()
        except RuntimeError:print("QIN_OPTIONAL_IMAGE",img.name)
bpy.ops.file.pack_all()
save('Regent')
