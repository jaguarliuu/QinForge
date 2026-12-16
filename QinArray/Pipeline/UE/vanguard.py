"""Three material sections on one instanced foreground soldier."""
import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *
from nodes import *
from foundry import cast
names=['Flesh','Cuirass','Ensign']
for i,key in enumerate(names):
    m=Material(key,True,True,inst=True)
    coords={key:m.node(u.MaterialExpressionTextureCoordinate,coordinate_index=j+2)
            for j,key in enumerate(['B1','B2','B3','C1','C2','C3'])}
    data={key:m.node(u.MaterialExpressionPerInstanceCustomData,data_index=j,const_default_value=fallback)
            for j,(key,fallback)in enumerate([('East',0.),('North',0.),('Salt',.5),('Turn',0.),('Height',1.),('Breadth',1.)])}
    defs=dict(**m.ins('UV','UV2','P'),**m.dynamic(),**coords,**data,Sweep=m.scalar('Sweep',10000.))
    now=m.expr('Five signal poses',code('lift'),defs,3,y=740)
    previous=m.expr('Previous pose',code('lift'),{**defs,'Now':m.scalar('Prior',0.),'Sweep':m.scalar('PriorSweep',10000.)},3,y=1540)
    pair=m.node(u.MaterialExpressionPreviousFrameSwitch,x=-320,y=670)
    m.connect(now,pair,'Current Frame')
    m.connect(previous,pair,'Previous Frame')
    m.outlet(pair,'WORLD_POSITION_OFFSET')
    dye=m.node(u.MaterialExpressionVertexInterpolator,x=-820,y=-625)
    m.connect(data['Salt'],dye,'')
    if i<2:
        tag='Face' if i==0 else 'Kit'
        def al(k,style,x,y):
            return m.node(u.MaterialExpressionTextureSample,x=x,y=y,
                texture=load('CH_SOL_001/Textures/T_SOL_'+tag+'_'+k),sampler_type=style)
        base=al('BaseColor',st.SAMPLERTYPE_COLOR,-1240,-920)
        nor=al('Normal',st.SAMPLERTYPE_NORMAL,-580,236)
        orm=al('ORM',st.SAMPLERTYPE_MASKS,-596,28)
        src=('''float warm=frac(Salt*9.11);
        float3 dye=lerp(float3(1.04,.86,.75),float3(.94,1.,1.09),warm);
        return Base*dye*(.87+.77*Salt)+float3(.0048,.0021,.0012);''' if i==0 else
        '''float3 dye=lerp(float3(1.19,.927,.79),float3(.792,.93,1.29),frac(Salt*5.15));
        float wool=smoothstep(.015,.11,Base.r-Base.b);
        float3 sash=lerp(float3(.72,.83,.86),float3(1.26,.94,.89),Salt);
        float strip=smoothstep(10.,15.,P.z)*(1.-smoothstep(34.,41.,P.z));
        float tuck=.5+.5*cos(P.z*1.49+.52*sin(P.x*.82)+.47*sin(P.y*.53));
        float3 legs=lerp(float3(.109,.071,.043),float3(.162,.126,.091),Salt)*(.79+.31*tuck);
        float3 dark=Base*lerp(dye,sash,wool)*(.741+.74*Salt);
        return lerp(dark,legs+.19*dark,.934*strip);''')
        colour=m.expr('Rank dyes',src,dict(Base=(base,'RGB'),Salt=dye,**m.ins('P')),3,y=-418)
        m.outlet(colour,'BASE_COLOR')
        m.outlet(nor,'NORMAL','RGB')
        macro=m.expr('Leather and dust','''
float leg=smoothstep(10.,15.,P.z)*(1.-smoothstep(34.,41.,P.z));
AO=max(.34+.51*leg,Masks.r);
Alloy=min(.59,Masks.b)*(1.-leg);
return min(.94,max(Masks.g,.54)+.13*leg);''',dict(Masks=(orm,'RGB'),**m.ins('P')),1,extra=dict(AO=1,Alloy=1),x=-362,y=-953)
        m.outlet(macro,'ROUGHNESS')
        m.outlet(macro,'METALLIC','Alloy')
        m.outlet(macro,'AMBIENT_OCCLUSION','AO')
        m.constant(.33 if i==0 else .26,'SPECULAR')
    else:
        src='''
float silk=step(2.5,abs(UV2.x));
float white=step(UV2.x,0.);
float k=UV2.y;
float cloth=.818+.13*sin(6.8*UV.x+2.7*UV.y+1.8*Salt)+.047*sin(23.*UV.x+Salt*8.);
float border=min(min(UV.x,1.-UV.x),min(UV.y,1.-UV.y));
float welt=1.-smoothstep(.013,.044,border);
float rim=smoothstep(.01,.021,border)*(1.-smoothstep(.03,.042,border));
float3 fabric=lerp(float3(.014,.012,.015),float3(.76,.676,.539),white);
float3 thread=lerp(float3(.084,.051,.025),float3(.371,.252,.169),white);
fabric=lerp(fabric,thread,welt);
fabric=lerp(fabric,float3(.286,.168,.068),rim*.48);
float brass=step(.949,k)+step(k,.022);
float3 spar=lerp(float3(.081,.033,.021),float3(.29,.174,.07),saturate(brass));
Glow=silk*float3(.276,.147,.052)*white*cloth*(1.-.64*welt);
return lerp(spar,fabric*cloth,silk);'''
        colour=m.expr('Paired signal flags',src,dict(**m.ins('UV','UV2'),Salt=dye),3,y=-335,extra=dict(Glow=3))
        m.outlet(colour,'BASE_COLOR')
        m.outlet(colour,'EMISSIVE_COLOR','Glow')
        m.constant(.785,'ROUGHNESS')
        m.constant(.247,'SPECULAR')
    m.done()
mesh=cast('SM_Bearer')
assert len(mesh.get_editor_property("static_materials"))==3
for i,k in enumerate(names):
    mesh.set_material(i,load('Shading/M_'+k))
# Vertex buffer channel count is checked in the cooked client (QinTrial).

prop(mesh,positive_bounds_extension=u.Vector(50,47,87),negative_bounds_extension=u.Vector(37,46,5))
save(mesh)
print('QIN_PAIR_SKIN',mesh.get_bounds(),[mesh.get_material(j).get_name() for j in range(3)])
