# Each laced plate is a separate island. Rolled edges, dark eyelets and
# interrupted stitching give the sheet a legible construction in raking light.
group('06 • Lacquer & lacing')
def armourRad(z):
    return spl([(88,21.8),(96,20.04),(105,18.5),(109,17.55),(116,17.74),(122,18.98),(129,19.56),(136,20.45),(144,20.26)],z),spl([(88,17.6),(96,16.44),(105,15.31),(109,14.69),(116,14.43),(123,14.77),(129,15.01),(136,14.02),(144,12)],z)
def armourskin(a,z,delta=0):
    rx,ry=armourRad(z)
    return radial(a,rx+delta,ry+delta,z,.03)
def lamellae(name,loc,bone,tiles,rows,rev=False,seams=True,paused=(),base=False,small=False):
    m=Mesh(name+' | plates','Lacquer',bone)
    laces=Mesh(name+' | thong','Lacing',bone)
    detail=Mesh(name+' | eyelets','Piercing',bone)
    l=1/tiles;h=1/rows
    for row in range(rows):
        for col in range(tiles):
            k=col*l
            idle=.012*R(-1,1)
            def p(u,v,dep=0):
                return loc(k+u*l,(row+v+idle)*h,dep+.132*cos((u-.5)*pi)+.29*(1-v))
            material=random.choices(['Lacquer','Iron'],[.68,.32])[0]
            # Rectangular lamella with a broken chamfer, rounded lower corners,
            # and very slightly crowned faces.
            poly=[(.10,.001),(.5,.001),(.90,.001),(.976,.039),(.976,.54),(.976,.985),(.916,1),(.5,1),(.084,1),(.024,.985),(.024,.54),(.024,.039)]
            loops=[]
            for ix,(inset,deep) in enumerate([(.026,-.31),(0,-.244),(0,-.075),(.023,0)]):
                inds=[]
                for i,(u,v) in enumerate(poly):
                    a=u+(1-2*u)*inset;b=v+(1-2*v)*inset*.55
                    wear=clamp((.19+.16*R(0,1)+.37*(v<.06)+.16*(ix==2))*(.94 if row==0 else .77))
                    inds.append(m.vert(p(a,b,deep),col=(wear,0,0,1)))
                loops.append(inds)
            # Backs and chamfers use a separate edge material.
            for layer in range(3):
                for jj in range(len(poly)):
                    kk=(jj+1)%len(poly);uvh=.009 if layer!=1 else .022
                    m.face([loops[layer][jj],loops[layer][kk],loops[layer+1][kk],loops[layer+1][jj]],'Edge' if layer==2 and (jj in (0,1) or R(0,1)<.23) else material,[(0,0),(.17,0),(.17,uvh),(0,uvh)],rev)
            m.face(loops[0],material,[(u*.19,v*.31) for u,v in poly],not rev)
            ctr=m.vert(p(.5,.51,.04),col=(.134,0,0,1))
            for i in range(12):
                j=(i+1)%12;uv0=.13*(col%3)
                m.face([loops[-1][i],loops[-1][j],ctr],material,[(u*.19+uv0,v*.31) for u,v in (poly[i],poly[j],(.5,.51))],rev)
            for a in (.194,.806):
                for b in ([.885] if row==0 and not base else [.124,.885]):
                    dep=.012
                    norm=(p(a,b,.25)-p(a,b,0)).normalized()
                    ctr=p(a,b,dep)
                    detail.tube([ctr-norm*.061,ctr+norm*.025],.249 if small else .285,7,'Piercing',cap=True)
                    if (.12<b<.14):continue
                    # A double loop bridges the two neighbouring rows.
                    if row==rows-1:
                        P=[p(a,.87,-.034),p(a,.90,.214),p(a,.968,.224),p(a,1.036,.129),p(a,1.041,-.395)]
                    else:
                        def upper(y,r):return loc(k+l*a,(row+1+y)*h,r+.34)
                        P=[p(a,.88,-.03),p(a,.904,.217),p(a,.98,.4),upper(.039,.235),upper(.112,.172),upper(.122,-.122)]
                    laces.tube(P,.153 if small else .17,6,'Lacing' if (col+row)%4 else 'Cord',cap=False)
            if row==0 and not base:
                for a in (.212,.788):
                    c0=p(a,.125,.011);n=(p(a,.125,.58)-c0).normalized()
                    detail.tube([c0-n*.08,c0+n*.061,c0+n*.109],lambda t:.135-.068*t,7,'Tarnish')
            if seams and (col<tiles-1 or base):
                # Transverse knotted stitch across the vertical plate seam.
                a=.83;b=.74
                col2=(col+1)%tiles
                def np2(v,r):return loc((col2+.17)*l,(row+v)*h,r+.123)
                laces.tube([p(a,b,-.033),p(.868,b,.14),p(1,b+.008,.18),np2(.744,.14),np2(.744,-.068)],.093,5,'Lacing',cap=False)
    mo=m.finish(smooth_faces=False)
    laces.finish();detail.finish(smooth_faces=True)
def panel(u,v,dep):
    return armourskin(u*tau,88.9+16.1*v-.65*cos(u*tau*2),dep)
lamellae('Tassets',panel,gown,32,2,base=False)
# Front/back upper panels stop below the arm socket, with skirts around the ribs.
for key,offset in [('Front',0),('Back',pi)]:
    def loc(u,v,h):
        a=offset+(u-.5)*(2.16-.34*v)
        z=109.92+29.32*v-.36*cos(a*2)
        return armourskin(a,z,h-.39*smooth((112.98-z)/2.84))
    lamellae('Cuirass '+key,loc,trunk,9,4)
    def pad(u,v):return loc(u,v,-.39)
    band('Cuirass | linen bed '+key,'Black hide',trunk,lambda t,u:pad(u,t),14,22,False,.19,(1.65,1.31))
for key,offset in [('Left',pi/2),('Right',pi*1.5)]:
    def loc(u,v,h):
        a=offset+(u-.5)*(.989+.16*v)
        return armourskin(a,109.91+15.05*v-.36*cos(2*a),h-.38-.26*smooth((.21-v)*5))
    lamellae('Rib '+key,loc,trunk,4,2)
# Strap and retaining cords.
for d,side in sides:
    path=[(12.05*d,-10.57,137.65),(12.98*d,-9.69,140.12),(13.83*d,-6.91,144.14),(14.6*d,-4.12,146.55),(15*d,.19,147.43),(14.46*d,4.12,146.76),(13.95*d,7.42,144.11),(13*d,9.98,141.25),(12.03*d,10.6,137.73)]
    strap=Mesh('Yoke | '+side,'Black hide','chest')
    track=sample(path,32)
    strap.tube(track,(1.91,.66),12,hint=X)
    for dx in (-1.28,1.28):
        braid=[p+V((dx,0,max(0,1-abs(p.y)/10)*.45)) for p in track]
        strap.tube(braid, .253,8,'Lacing',cap=False)
    for sideY in (-1,1):
        for v in (-1,1):
            x=12.13*d+v*.76
            opening=[(x,sideY*8.76,142.3),(x,sideY*10.26,140.3),(x,sideY*11.47,138.83),(x,sideY*11.55,137.45)]
            strap.tube(sample(opening,12),.227,7,'Lacing')
            grip=V(opening[-1])
            strap.oval(grip,(.52,.53,.42),8,6,'Lacing')
            strap.tube(sample([grip,grip+V((d*.28,sideY*.4,-.35)),grip+V((d*.51,sideY*.28,-1.56)),grip+V((d*.64,sideY*.51,-2.17))],9),.16,6,'Lacing')
    strap.finish()
    anchor=Mesh('Pauldron | webbing '+side,'Black hide','upperarm_'+side)
    start,elbow,_,_=armcoords(d)
    tangent=(elbow-start).normalized()
    pu,pv=frame(tangent)
    def sleeveBelt(i,h):
        phi=i*tau/38
        return start+tangent*h+(pu*cos(phi)+pv*sin(phi))*(7.78+.32*sin(3*phi+.12*h))
    for center in [5.63]:
        anchor.tube([sleeveBelt(j,center) for j in range(38)],(1.64,.34),10,'Black hide',hint=tangent,cyclic=True)
        for dt in [-1.26,1.26]:
            anchor.tube([sleeveBelt(j,center+dt) for j in range(38)],.185,6,'Cord',cyclic=True)
    anchor.finish()
    # Independent overlapping shoulder wings, weighted to auxiliary bones.
    def wing(u,v,dep):
        angle=(u-.5)*2.73
        bend=radians(91*v-21)
        dist=9.89+dep
        x=19.35+dist*cos(angle)*cos(bend)-2.42*v+1.26*(1-v)
        y=.08+dist*sin(angle)
        z=140.42+(dist-1.14)*sin(bend)*(1-.46*abs(sin(angle)))-1.15*abs(sin(angle))**2
        return V((d*x,y,z))
    liner=Mesh('Pauldron | quilt '+side,'Ink hem','pad_'+side)
    liner.oval(V((d*21.7,-.37,140.1)),(6.66,8.72,6.9),26,16)
    liner.finish(1)
    lamellae('Pauldron '+side,wing,'pad_'+side,7,3,rev=d<0,small=True)
    band('Pauldron | backing '+side,'Black hide','pad_'+side,lambda t,u:wing(u,t,-.39),13,22,rev=d<0,thick=1.51,tiles=(1.05,.6))
include('sash')
