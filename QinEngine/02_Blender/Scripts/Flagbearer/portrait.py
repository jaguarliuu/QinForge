group('01 • Portrait')
def hw(p,t,j):
    x,y,z=p;side='L' if x>0 else 'R';a=abs(x)
    if 1.66<a<4.9 and y<-10.43 and 161.5<z<165.5:
        mid=spl([(1.8,-.18),(2.22,-.091),(2.43,-.035),(3.37,-.04),(3.74,.021),(4,.11),(4.23,.275),(4.85,.47)],a)
        top=spl([(1.91,-.12),(2.16,.13),(2.32,.324),(2.67,.512),(3.2,.555),(3.54,.55),(3.85,.47),(4.09,.451),(4.33,.322),(4.7,.4)],a)
        bot=spl([(1.9,-.17),(2.35,-.219),(3.4,-.18),(3.7,-.157),(4,.0),(4.23,.208),(4.7,.4)],a)
        mask=smooth((-y-10.43)/.88)*smooth((a-1.7)/.53)*smooth((4.85-a)/.67)
        if z>163+mid:
            val=mask*clamp((top-mid+.095)/.69)*(1-smooth((z-163-top)/1.55))
            return blend('head','lidTop_'+side,val)
        val=mask*clamp((mid-bot+.06)/.255)*(1-smooth((163+bot-z)/.93))
        return blend('head','lidBase_'+side,val)
    return blend('neck','head',smooth((p[2]-148)/8))
headmesh=Mesh('Head | sculpt', 'Skin',hw)
def neck(p):
    u=smooth((148.35-p.z)/5.1)
    return V((p.x*(1-.34*u),p.y*(1-.33*u),p.z))
readmesh(headmesh,anatomy('head'),neck)
head=headmesh.finish(2)
em=Mesh('Eyes | iris','Eye',lambda p,t,j:'eye_L' if p.x>0 else 'eye_R')
readmesh(em,anatomy('eyes'),lambda p:p)
eyeballs=em.finish(1)
include('complexion')
include('hair')
if mode=='study':
    g=Mesh('Grip | hand','Skin')
    readmesh(g,anatomy('grip'),lambda p:p+V((3.65,8.85,111)))
    g.finish(2)
    rod=Mesh('Grip | test','Cane')
    rod.tube([(0,0,90),(0,0,135)],1.54,32);rod.finish()

