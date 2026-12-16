import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *

"""10 x 10 formations. Motion.r = 1 for poles and 2 for flag cloth.
   The animation shader keeps the grip in place and waves the trailing edge."""
scene=fresh()
def person(m,lod,i,j):
    rng=random.Random(57831+i*13+j*167)
    h=rng.uniform(.946,1.041)
    x=(i+.5)*1.1328+rng.uniform(-.062,.062)
    y=(j+.5)*.944+rng.uniform(-.058,.058)
    m.origin_at((x,y,0),rng.uniform(-.12,.12))
    m.mat=m.mat@Matrix.Diagonal((1.,1.,h))
    scale=rng.uniform(.74,1.18)
    m.shade=scale
    seed=random.Random(i+61*j+1598).random()*.437
    m.defaultfx=(seed,0.)
    cloth=rng.choice(['252528','272523','25201e','262326','201f23'])
    pants=rng.choice(['514535','49423a','5a5040','403b34'])
    skin=rng.choice(['9c6952','a4775a','885b47','805844'])
    black='141317';skin2='694634';red='65241d';fibre='362c26';bronze='96744b'
    mail='353237'
    # At long range the crossed torso facets and pennant each project a separate silhouette.
    if lod==4:
        pass
    elif lod>=2:
        m.quad((0,-.16,.02),(0,.16,.02),(0,.25,1.53),(0,-.25,1.53),cloth)
        m.quad((-.16,0,.02),(.16,0,.02),(.17,0,1.63),(-.17,0,1.63),cloth)
        if lod==2:
            m.quad((0,-.085,1.4),(0,.085,1.4),(0,.082,1.84),(0,-.082,1.84),fibre)
            m.quad((-.16,-.18,1.54),(.16,-.18,1.54),(.16,.18,1.54),(-.16,.18,1.54),mail)
    elif lod==1:
        m.rings([(0,0,.03,.119,.165),(0,0,.6,.11,.157)],pants,4,False,False,.75)
        m.rings([(0,0,.46,.20,.24),(0,0,1.52,.152,.268)],cloth,5,False,True)
        m.rings([(0,0,1.51,.097,.109),(.012,.017,1.78,.094,.085)],fibre,4,False,True)
        m.rod((0,.22,1.36),(-.26,.24,1.68),.071,mail,4,sm=False,caps=False)
        m.rod((0,-.223,1.4),(-.176,-.23,.95),.07,mail,4,sm=False,caps=False)
    else:
        for b in [-1,1]:
            m.rings([(-.04,.116*b,.01,.17,.078),(-.013,.116*b,.108,.14,.075)],black,6,False,True)
            m.rings([(0,.112*b,.093,.057,.062),(0,.115*b,.368,.08,.067),(-.021,.115*b,.45,.1,.092),(.004,.109*b,.68,.105,.094)],pants,6,True,False)
        m.rings([(0,0,.494,.197,.24),(0,0,.676,.173,.222),(0,0,1.064,.119,.156)],cloth,10)
        m.rings([(0,0,.777,.181,.213),(0,0,1.03,.149,.187),(0,0,1.30,.154,.217),(0,0,1.458,.133,.237),(.012,0,1.502,.11,.114)],mail,8)
        m.rings([(0,0,.984,.16,.197),(0,0,1.058,.157,.194)],red,8,False,False)
        m.rod((0,0,1.47),(0,0,1.57),.08,skin2,6,caps=False)
        m.rings([(-.037,0,1.525,.064,.058),(-.005,0,1.595,.119,.09),(0,0,1.714,.118,.095)],skin,8,True,False)
        m.rings([(.052,0,1.589,.069,.083),(.018,0,1.7,.122,.101),(.021,0,1.765,.088,.085)],black,8,True,True)
        m.rod((.053,-.026,1.731),(.088,-.044,1.822),.051,black,6,.044)
        for b in [-1,1]:
            elbow=(-.126,.293*b,1.29 if b>0 else 1.164)
            fist=(-.276,.247*b,1.59 if b>0 else .998)
            m.rod((0,.191*b,1.427),elbow,.09,cloth,6,.086)
            m.rod(elbow,fist,.088,cloth,6,.065)
            m.rod((.012,.2*b,1.451),(-.044,.272*b,1.352),.116,mail,6,.108,False)
            m.rod(fist,V(fist)+V((-.024,0,.081)),.05,skin,6,.045)
        m.rod((-.235,-.235,.83),(-.32,-.23,1.282),.017,fibre,4)
        m.rod((-.175,.036,1.0),(-.184,.078,.564),.038,red,4,.026,caps=False)
        m.rod((-.126,.05,1.4),(-.114,-.045,1.513),.016,bronze,4,caps=False)
    # A hinged staff. The far model compresses the two arm positions into
    # a dip and change at the bottom of each stroke.
    z=2.70+rng.uniform(-.065,.074)
    h=.532
    lean=rng.uniform(-.12,.052)
    poleY=.248
    a=(-.291,poleY,1.262)
    b=(-.305+lean,poleY,z+.04)
    if lod<2:
        m.rod(a,b,.017,'553927',4,.014,sm=False,caps=False,fx=((1.+seed,0.),(1.+seed,1.)))
    elif lod==2:
        m.quad(V(a)+V((0,-.016,0)),V(a)+V((0,.016,0)),V(b)+V((0,.015,0)),V(b)-V((0,.015,0)),'5b412b',fx=[(1.+seed,0.),(1.+seed,0.),(1.+seed,1.),(1.+seed,1.)])
    wind=rng.uniform(-.1,.13)
    N,M=[(6,3),(2,1),(1,1),(1,1),(1,1)][lod]
    prev=None
    for k in range(M+1):
        row=[]
        for j in range(N+1):
            u,v=j/N,k/M
            p=V((-.305+lean*(1.-v*.4)+(.264+wind)*u+.05*sin(u*7.5+v)*u,
                poleY+.554*u,z-h*v-.106*u+.055*sin(5.*u+wind)))
            if lod==4:
                p+=V((-.22*v,.087*u,.18-.48*v))
            row.append(m.vert(p,'eadcc2',(u,v),(2.+seed,u)))
        if prev:m.strip(prev,row,False,True)
        prev=row
for lod,label in enumerate(['Guard','Company','File','Distant','Horizon']):
    m=Model('SM_'+label,'Ranks')
    for i in range(10):
        for j in range(10):person(m,lod,i,j)
    o=exchange(m.create(),loc=(0,12*lod,0))
save("Ranks")
