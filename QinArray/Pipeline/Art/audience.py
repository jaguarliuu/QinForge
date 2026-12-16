"""Court attendants, red silk walkway, palace attendants and the drum of command."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *
from joinery import *
import bmesh
s=fresh()
rng=random.Random(29016)
# Reuse the single soldier's own face atlas for mid-ground figures.
src=blend/'Regent.blend'
with bpy.data.libraries.load(str(src),link=False) as (a,b):
    b.objects=['SM_Visage']
head=b.objects[0]
bpy.context.collection.objects.link(head)
bpy.context.view_layer.objects.active=head
head.select_set(True)
mod=head.modifiers.new('Medium distance','DECIMATE')
mod.ratio=.316
mod.use_collapse_triangulate=True
bpy.ops.object.modifier_apply(modifier=mod.name)
me=head.data
P=[V((v.co.x,-v.co.y,v.co.z))*.01 for v in me.vertices]
uv=me.uv_layers[0].data
ref=[([me.loops[i].vertex_index for i in p.loop_indices],[tuple(uv[i].uv)for i in p.loop_indices],me.materials[p.material_index].name)for p in me.polygons]
print('QIN_COURT_HEAD',len(P),len(ref),set(k for a,b,k in ref),flush=True)
bpy.data.objects.remove(head,do_unlink=True)
m=Model('SM_Audience','Damask')

def courtier(x,y,z,yaw,tone,elite=False,quality=1):
    m.origin_at((x,y,z),yaw)
    h=rng.uniform(.924,1.012)
    m.mat=m.mat@Matrix.Diagonal((.952,rng.uniform(.934,1.043),h))
    m.shade=rng.uniform(.83,1.16)
    N=42 if quality else 12
    trim='ac733a' if elite else '765434'
    bar=rng.choice(['57201a','671d19','45211f']) if tone not in ['71251b','49231d']else '221a1a'
    dark='121119';edge='251e1a'; thread='9d8059'
    hat=rng.randrange(3)
    phase=rng.uniform(0.,tau)
    bent=rng.uniform(.033,.106)
    leg=rng.choice([-1,1])
    fat=rng.uniform(.889,1.094)
    m.use('Damask')
    for sign in [-1,1]:
        shoe=.033+sign*leg*.019
        m.rings([(shoe,.105*sign,.009,.159,.063),(shoe,.105*sign,.029,.163,.064),
            (shoe+.021,.105*sign,.043,.166,.065),(shoe,.105*sign,.061,.121,.056),
            (shoe-.042,.105*sign,.141,.073,.054)],'151417',12 if quality else 7)
        if quality:
            m.rings([(shoe,.105*sign,.015,.164,.066),(shoe,.105*sign,.025,.166,.068)],'604336',14,True,False)
    # The ceremonial gown changes curvature below the sash and bunches at the nape.
    # zs, front-back, chest, fall at back
    shape=[(.081,.238,.332,.133),(.129,.232,.318,.114),(.21,.21,.289,.081),
        (.39,.191,.257,.057),(.665,.168,.213,.022),(.868,.155,.199,.006),
        (.934,.148,.178,.0),(1.021,.15,.182,0.),(1.051,.163,.185,0.),
        (1.169,.17,.209,0.),(1.323,.152,.224,0.),(1.42,.128,.243,0.),
        (1.485,.112,.224,0.),(1.532,.112,.131,0.),(1.565,.086,.084,0.)]
    def form(t,v,layer=0.):
        f=min(int(v),len(shape)-2)
        z,r,w,train=[mix(a,b,v-f) for a,b in zip(shape[f],shape[f+1])]
        rear=max(-cos(t),0.)
        hem=1.-ease(ramp(z,.086,.933))
        f=t+.03*sin(4.*t+z*4+phase)
        creases=(.006+.013*hem)*(.85*cos(11.*f+phase)+.47*cos(16.*f+.71*z)+.47*sin(7.*t+z*5))
        creases+=.005*sin(z*73+4*t+phase)*ramp(z,.97,1.23)
        lean=bent*ramp(z,.851,1.56)
        lift=bent*.43*rear*ramp(z,.996,1.512)
        return V((lean+cos(t)*(r*fat+creases+layer)-train*rear**2.34,
                 sin(t)*(w+creases+layer)+hem*.028*sin(z*4+phase),
                 z+.012*hem*sin(5*t+phase)+lift))
    def panel(a,b,rows,layer,shade,nu):
        prev=None
        for vi in rows:
            vertices=[]
            for k in range(nu+1):
                t=mix(a,b,k/nu)
                q=form(t,vi,layer)
                c=tint(shade,1.+.112*cos(t*9+phase))
                vertices.append(m.vert(q,c,(.27*t,q.z),fx=(phase,1.-ease(ramp(q.z,.1,.84)))))
            if prev:m.strip(prev,vertices,False,True)
            prev=vertices
    panel(0,tau,list(range(15)) if quality else [0,2,4,6,7,9,11,13,14],0,tone,N)
    if quality:
        for low,high,col in [(0,.344,edge),(.344,.465,trim),(.465,1.01,bar),(1.01,1.097,trim)]:
            panel(0,tau,[low,high],.005,col,N)
        for c in (pi,0.):
            length=.394 if c==pi else .27
            for l,r,col,nn in [(-length,length,bar,14),(-length,-length+.047,trim,2),
                               (length-.047,length,trim,2),(-length+.1,length-.1,dark,10)]:
                panel(c+l,c+r,[1.18,2,3,4,5,6,6.6],.009 if col==bar else .013,col,nn)
        for c in (pi,):
            m.use('Damask')
            panel(c-.52,c+.52,[7,8,9,10,11,12,12.5],.016,tint(tone,.49),15)
            for sign in (-1,1):
                panel(c+sign*.434-.013,c+sign*.434+.013,[7,8,9,10,11,12,12.53],.019,trim,2)
            for q in [7.91,8.15,8.39]:
                panel(c-.24,c+.24,[q,q+.065],.019,thread,7)
    else:
        panel(0,tau,[0,1.07],.006,bar,N)
    # Wrap collar sits on the robe, leaving one panel on top.
    m.rings([(bent-.012,0,1.484,.128,.15),(bent-.003,0,1.541,.123,.134),
          (bent+.003,0,1.584,.089,.096)],dark,20 if quality else 8)
    m.rings([(bent,0,1.566,.107,.111),(bent+.002,0,1.578,.101,.102)],'af8960',18 if quality else 8,True,False)
    for side in [-1,1]:
        def cross(a,b,layer,col):
            prev=None
            for v in range(12 if quality else 4):
                t=v/(11 if quality else 3)
                vi=mix(13.83,9.04 if side==1 else 10.69,t)
                center=mix(1.54*side,-.716 if side==1 else .039,t**.742)
                row=[]
                for u in range(4):
                    az=center+mix(a,b,u/3)
                    pt=form(az,vi,layer+(.015 if side==1 else .008))
                    pt.z+=.016*(1-t)
                    row.append(m.vert(pt,col,(az,pt.z)))
                if prev:m.strip(prev,row,False,True,True)
                prev=row
        cross(-.24,.24,.002,bar)
        if quality:
            cross(-.189,-.148,.006,trim)
            cross(.151,.19,.006,trim)
    for lo,hi,l,c in [(5.69,7.04,.014,bar),(5.78,6.86,.018,'392420'),(5.89,6.70,.021,edge)]:
        panel(0,tau,[lo,6,hi],l,c,N)
    if quality:
        for j in range(16):
            a=j*tau/16
            m.use('Bronze')
            p=form(a,6.32,.031)
            m.box(p,(.015,.054,.047),Age if elite else '614427',Matrix.Rotation(a,3,'Z'))
            m.ball(p+V((.01*cos(a),.01*sin(a),0)),.008,Gold,6,3)
        m.use('Damask')
        # Corded pendants hang in twos from the belt at the right hip.
        for i in range(2):
            pt=form(-1.67-.23*i,6.28,.041)
            counter=pt+V((-.07*i,-.078,-.329+.07*i))
            m.rod(pt,counter,.0068,bar,6)
            m.use('Bronze').ball(counter,(.029,.018,.041),Verde,10,6)
            m.use('Damask')
            m.rod(counter,counter+V((-.015,-.031,-.186)),.013,bar,7,.023)
    m.use('Damask')
    # One continuously draped sleeve per side, tucked around the hands.
    wrist_z=1.17+rng.uniform(-.069,.101)+(.047 if elite else 0.)
    for sign in (-1,1):
        data=[
          (bent*.86,.144,1.453,.091,.102,0.,.61,0.),
          (bent*.87,.193,1.419,.094,.101,0.,.65,0.),
          (bent*.85,.223,1.361,.107,.133,.06,.556,.015),
          (.084,.247,1.238,.111,.134,.21,.329,.041),
          (.123,.282,1.13,.11,.128,.62,.702,.178),
          (.15,.272,1.087,.097,.132,1.361,1.11,.31),
          (.189,.264,1.032,.109,.146,1.65,1.31,.382),
          (.248,.187,mix(1.048,wrist_z,.43),.109,.152,1.82,1.42,.457),
          (.294,.117,mix(1.076,wrist_z,.81),.106,.145,2.21,1.51,.485),
          (.303,.081,wrist_z,.108,.146,2.39,1.49,.497),
          (.315,.026,wrist_z+.004,.109,.147,2.62,1.544,.476),
          (.314,-.006,wrist_z-.003,.099,.131,2.77,1.549,.456)]
        def cuff(v,layer,col,S):
            n=min(10,int(v))
            xx,yy,zz,w,d,t,p,sag=[mix(a,b,v-n)for a,b in zip(data[n],data[n+1])]
            row=[]
            for j in range(S+1):
                a=tau*j/S
                drop=max(0.,-sin(a))**1.74
                dy=cos(a)*(w+layer+.008*sin(7*a+phase+.34*v))
                dz=sin(a)*(d+layer+.012*cos(4*a-.33*v))
                fall=sag*drop*.867
                u=xx+cos(t)*dy+sin(t)*cos(p)*dz-fall*.112
                k=yy+sin(t)*dy-cos(t)*cos(p)*dz+fall*.069
                h=zz+sin(p)*dz-fall+.008*sin(7*a+.62*v)*drop
                row.append(m.vert((u,sign*k,h),tint(col,.93+.18*cos(6*a+.64*v)),(a*.164,v*.105),(phase,sag*drop)))
            return row
        S=27 if quality else 8
        for seq,height,col in [(list(range(12))if quality else[0,1,3,5,7,9,11],0.,tone),
                       ([8.05,8.61,9.,10.,11.],.004,bar),([8.21,8.44],.006,trim),([10.,10.34],.006,edge)]:
            prev=None
            for v in seq:
                row=cuff(v,height,col,S)
                if prev:m.strip(prev,row,False,True,sign<0)
                prev=row
        m.face(row[:-1],True)
    if quality and elite:
        m.use('Damask')
        m.box((.342,0,wrist_z+.134),(.016,.061,.306),'b1a683',Matrix.Rotation(.173,3,'Y'))
        m.box((.363,0,wrist_z+.252),(.017,.065,.014),trim,Matrix.Rotation(.173,3,'Y'))

    # Head, cap, side pins and facial hair share a pivot below the chin.
    base=m.mat.copy();o=m.origin.copy()
    tilt=Matrix.Rotation(rng.uniform(.058,.191),3,'Y')
    turn=Matrix.Rotation(rng.uniform(-.176,.151),3,'Z')
    m.origin=o+base@V((bent+.012,0.,1.569))
    m.mat=base@turn@tilt@Matrix.Diagonal((rng.uniform(.953,1.007),rng.uniform(.944,1.04),1.))
    m.origin-=m.mat@V((0.,0.,1.6))
    if quality:
        seen={}
        for ids,uvs,slot in ref:
            m.use(slot)
            face=[]
            for i,coords in zip(ids,uvs):
                key=i,coords
                if key not in seen:seen[key]=m.vert(P[i],'ffffff',(coords[0],1.-coords[1]))
                face.append(seen[key])
            m.face(face,sm=True,rev=True)
    else:
        m.ball((.032,0,1.695),(.099,.09,.121),'905b42',9,6)
        m.ball((-.024,0,1.766),(.113,.108,.138),'191718',8,5)
        m.rod((.02,0,1.498),(.031,0,1.689),.075,'734537',8,.073)
    m.use('Damask')
    # Dark linen bound to the forehead. Shape changes with the rank.
    H=1.978 if elite else (1.924+.027*hat)
    shift=[.022,.061,.084][hat]
    cap=[(0.,0.,1.759,.138,.111),(.002,0.,1.792,.139,.116),
         (-.008,0.,1.834,.134,.119),(-.028,0.,1.886,.111,.099),
         (-shift,0.,H-.018,.092 if not elite else .126,.079),
         (-shift-.006,0.,H,.091 if not elite else .126,.078)]
    S=26 if quality else 8
    m.rings(cap,'15151b',S)
    m.rings([(0,0,1.766,.142,.116),(0,0,1.795,.143,.119)],bar,S,True,False)
    if quality:
        m.rings([(0,0,1.792,.144,.12),(0,0,1.799,.144,.12)],trim,S,True,False)
        for sg in (-1,1):
            m.rod((-.048,.091*sg,1.848),(.036,.093*sg,1.781),.007,edge,5)
            m.rod((.036,.093*sg,1.781),(.073,.074*sg,1.613),.004,edge,5)
            m.rod((.073,.074*sg,1.613),(.086,.00,1.573),.004,edge,5)
        m.use('Bronze').rod((-.039,-.177,1.851),(-.039,.177,1.851),.0068,Age,8)
        for sg in (-1,1):m.ball((-.039,.171*sg,1.851),.013,trim,10,6)
        m.box((.142,.0,1.786),(.008,.053,.036),trim)
        m.ball((.148,0.,1.789),(.007,.012,.013),Verde,8,5)
        if elite:
            m.use('Damask').box((-shift,0,H+.005),(.297,.157,.018),Coal)
            m.box((-shift,0,H+.009),(.299,.16,.005),Age)
            m.box((-shift,0,H+.016),(.298,.16,.009),'161416')
        elif hat==1:
            m.use('Damask').box((-shift,0,H+.012),(.133,.109,.04),Dark)
        m.use('Damask')
        # Narrow loops and trailing ribbons, fixed to the pierced bar.
        for sg in (-1,1):
            a=V((-.104,.057*sg,1.807))
            b=V((-.152,.065*sg,1.693))
            c=V((-.173-rng.random()*.018,.057*sg,1.466))
            beam(m,a,b,.018,.009,bar)
            beam(m,b,c,.022,.01,bar)
            m.rod(c,c-V((.017,0,.115)),.008,bar,7,.013)
        if elite or hat:
            color=rng.choice(['190f0e','1e1a18','28221d','37312c'])
            L=rng.uniform(.133,.242) if elite else rng.uniform(.044,.103)
            for i in range(24):
                t=i/23
                a=(.112-.089*(t-.5)**2,(t-.5)*.081,1.619)
                b=(.107-.091*(t-.5)**2,(t-.5)*.06,1.58)
                c=(.114+L*.083-.061*(t-.5)**2,(t-.5)*.025,1.611-L*(1.-2.11*(t-.5)**2)+rng.uniform(-.01,.01))
                m.rod(a,b,.009,tint(color,rng.uniform(.72,1.24)),5,.008)
                m.rod(b,c,.008,color,5,.0016)
    m.origin=o;m.mat=base
    m.origin_at((0,0,0));m.shade=1.
count=0
for side in [-1,1]:
    for j in range(14):
        x=-137.3-j*3.39
        courtier(x,side*(5.22+.32*(j%2)),108.,-side*.72+rng.uniform(-.22,.22),
           ('21222a','3a2724','1e2120','211e20','17302d')[j%5],j<3,1 if j<11 else 0)
        count+=1
    for k in range(3):
        for j in range(8):
            courtier(-170.1-4.6*k,side*(16.4+j*3.4),108.,-.24*side,'49231d' if j%3==0 else '232126',False,0)
            count+=1
    for row,(x,z,start,n) in enumerate([(-78.,36,23.,8),(-106.3,72.,59.,7),(-131.,108.,17.,8)]):
        for j in range(n):
            courtier(x,side*(start+2.66*j),z,.0,'262326',False,0)
            count+=1
print("QIN_COURTIERS",count)
exchange(m.create())
m=Model("SM_Ceremonies","Damask")
def rug(m,start,xaxis,yaxis,c,w):
    points=[(0,.1),(.45,.1),(.45,.9),(.1,.9),(.1,.31),(.30,.31),(.30,.68),(.21,.68),(.21,.5)]
    for d in [-1,1]:
        path=[V(start)+V(xaxis)*(u if d==1 else 1.-u)+V(yaxis)*v for u,v in points]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            t=(b-a).normalized()
            beam(m,a-t*w*.501,b+t*w*.499,w,.0028+.0008*(i%2),c)
# A single vermilion runner, well behind the clear view from the front parapet.
m.box((-160.69,.0,108.027),(52.7,6.17,.041),"75241a")
for side in [-1,1]:
    for y,w,c in [(2.995,.11,'351b18'),(2.887,.037,Age),(2.48,.042,Age),(2.396,.066,'33191a')]:
        m.box((-160.7,y*side,108.0487),(52.66,w,.0035),c)
    for j in range(64):
        rug(m,(-186.92+.82*j,2.521*side,108.050),(.80,0,0),(0,.331*side,0),Age,.027)
for j in range(8):
    x=-138.48-j*6.1
    for r in (1.51,1.63):
        path=[(x+r*cos(tau*k/40),r*sin(tau*k/40),108.050)for k in range(41)]
        line(m,path,'ac6b3a',.034,.0038)
    for side in (-1,1):
        rug(m,(x-1.076,.11*side,108.0498),(2.15,0,0),(0,.89*side,0),Age,.058)
# A pair of suspended drums and two smaller timekeepers on each landing.
def drum(p,heading,sc):
    m.origin_at(p,heading)
    m.mat=m.mat@Matrix.Diagonal((sc,sc,sc))
    for sg in [-1,1]:
        y=sg*1.29
        m.use('Brick').box((0,y,.124),(1.64,.76,.25),Coal)
        m.use('Timber').box((0,y,1.78),(.194,.196,3.25),Redwood)
        m.rod((0,y,3.41),(0,y,3.87),.141,Age,9,.03)
        for d in (-1,1):
            beam(m,(d*.61,y,.18),(0,y,1.22),.113,.111,Coal)
        beam(m,(0,y*.69,3.07),(0,y*.45,2.21),.042,.054,Bronze)
    m.use('Timber').box((0,0,3.23),(.31,3.63,.28),Dark)
    m.box((0,0,3.38),(.32,3.81,.061),Age)
    m.rod((-.596,0,1.69),(.596,0,1.69),.945,Oxide,28)
    for sg in [-1,1]:
        m.use('Damask').rod((.6*sg,0,1.69),(.613*sg,0,1.69),.89,'ac926d',32)
        m.use('Bronze').rod((.513*sg,0,1.69),(.568*sg,0,1.69),.973,Age,28)
        for k in range(28):
            a=tau*k/28.
            m.ball((sg*.619,.852*cos(a),1.69+.852*sin(a)),.035,Gold,6,3)
        fret(m,(sg*.629,-.573,1.202),(0,1.14,0),(0,0,1.014),Dark,.039)
    m.origin_at((0,0,0))
for side in [-1,1]:
    drum((-137.,side*13.83,108.01),-side*.26,1.16)
    drum((-81.,side*81.,36.),0.,1.03)
    drum((-105.,side*31.,72.),0.,1.02)
exchange(m.create())
bpy.ops.file.pack_all()
save('Assembly')

