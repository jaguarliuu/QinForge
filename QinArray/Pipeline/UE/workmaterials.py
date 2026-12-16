import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

from nodes import *

# Textured materials. Dye lives per vertex so a palace full of timbers needs a
# single slot. Patina, grain and roughness remain distinct across the family.
def surface(key,sample,repeat,metal,r,brightness,modifier='',two=False,motion=None,inst=False):
    m=Material(key,True,two,inst)
    uv=m.expr('Material metres',f'return UV*{repeat:.5f};',m.ins('UV'),2,x=-1470,y=-1180)
    D=m.sample(sample,'D',uv)
    N=m.sample(sample,'N',uv)
    A=m.sample(sample,'A',uv)
    inputs=dict(**m.ins('P','VC','UV'),Albedo=D,Mask=A)
    if key=='Earthwall':
        inputs['Clay']=m.texture('Stain','Surface/T_Loess_D')
        inputs['Dust']=m.texture('Minerals','Surface/T_Soil_D')
    body='''
float l=dot(Albedo,float3(.27,.61,.12));
float soiling=lerp(.51,1.,Mask.r);
float3 color=VC*clamp(.48+2.37*l,.38,1.74);
float z=P.z*.01;
float2 xy=P.xy*.01;
float lichen=sin(xy.x*2.53+sin(xy.y*3.57+1.2)+1.9*z);
float micro=.5+.5*sin(98.2*l+UV.x*74.1+UV.y*192.7);
float wear=.38*lichen+.62*micro;
''' + f'float baseR={r:.3f};float metal={metal:.3f};float scale={brightness:.3f};\n'+modifier+'''
Rough=clamp(baseR-.15+Mask.g*.19+wear*.038,.22,.97);
Metal=saturate(metal);
Occlude=soiling;
return max(.0001,color*scale*soiling);'''
    c=m.expr(key+' / hand rubbed',body,inputs,3,extra=dict(Rough=1,Metal=1,Occlude=1))
    m.outlet(c,'BASE_COLOR')
    m.outlet(c,'ROUGHNESS','Rough');m.outlet(c,'METALLIC','Metal');m.outlet(c,'AMBIENT_OCCLUSION','Occlude')
    m.outlet(N[0],'NORMAL','RGB')
    if key=='Earthwall':m.constant(.09,'SPECULAR')
    if key=='Timber':m.constant(.246,'SPECULAR')
    if key=='Brick':m.constant(.245,'SPECULAR')
    if motion:
        curve=dict(**m.ins('P','UV2'),Wind=m.scalar('Wind',0.),Order=m.scalar('Order',0.))
        if 'MoveXY' in motion:
            for j,k in enumerate(['MoveXY','MoveZA','ArcYZ']):curve[k]=m.node(u.MaterialExpressionTextureCoordinate,coordinate_index=j+2)
        v=m.expr('Driven by wind',motion,curve,3,y=770)
        if 'MoveXY' in motion or key=='Damask':
            # Supply deformation history to the velocity pass for temporal reprojection.
            old={**curve,'Order':m.scalar('PrevOrder',0.),'Wind':m.scalar('PrevWind',0.)}
            before=m.expr('Silk history',motion,old,3,y=1490)
            gate=m.node(u.MaterialExpressionPreviousFrameSwitch,x=-330,y=760)
            m.connect(v,gate,'Current Frame')
            m.connect(before,gate,'Previous Frame')
            v=gate
        m.outlet(v,'WORLD_POSITION_OFFSET')
    m.done()
# Domain-warped staining and horizontal lift lines on the sloping walls.
wall='''
float height=z+.083*sin(xy.x*.341+xy.y*.226)+.065*(l-.27);
float stitch=frac(height*2.47);
float lines=smoothstep(0.,.09,stitch)*(1.-smoothstep(.89,1.,stitch));
float tone=frac(sin(floor(2.47*height)*4.902)*716.335);
float2 w=xy*.021+float2(.41,.33)*z*.012;
float patch=sin(5.1*w.y+sin(w.x*4.+z*.06))+sin(4.*w.x+w.y*1.8+.6*sin(z*.104));
float vertical=xy.x+xy.y+z*.338;
float trickle=sin(.821*vertical+sin(vertical*3.1+.52*l)+.89*sin(vertical*.291));
float wet=pow(abs(trickle),6.)*(.51+.45*cos(vertical*.251+patch))*(.72+.28*sin(z*.627+2.*patch));
float cast=smoothstep(.0,2.9,fmod(max(.001,z),36.));
float lip=1.-smoothstep(30.3,35.,fmod(max(.001,z),36.));
color*=.72+.12*lines+.113*tone-.22*wet;
color*=.92+.062*patch;
float lift=fmod(max(.001,z),36.);
float2 field=float2(vertical,lift);
float3 chips=Dust.Sample(DustSampler,field*float2(.16,.096)).rgb;
float3 clay=Clay.Sample(ClaySampler,field*float2(.017,.036)+chips.rg*.048).rgb;
float3 streak=Clay.Sample(ClaySampler,field*float2(.081,.0081)+chips.bg*.071).rgb;
float water=smoothstep(.069,.287,streak.y+.042*cos(vertical*6.21));
float rim=smoothstep(17.,35.1,lift+2.31*patch+3.27*clay.r);
float erode=water*(.4+rim)*(.77+.49*chips.x);
float shade=1.-.62*exp(-abs(34.52-lift)*.51)-.45*exp(-abs(lift)*.26);
float grain=clamp(.57+1.25*clay.g+.64*chips.x,.52,1.35);
color*=grain*shade*(.84+.16*lines-.23*erode);
color=lerp(color,color*float3(.53,.68,.83),saturate(erode));
color*=.49+.51*cast*lip;
color=lerp(color,color*float3(.64,.71,.86),saturate(.68+.4*(.26-l)));
'''
stone='''
float dry=saturate((.36-l)*2.6);
color*=.76+.24*Mask.r;
color=lerp(color,color*float3(.80,.87,.99),dry);
color+=float3(.046,.033,.017)*max(.0,wear)*dry;'''
metalwear='''
float verdigris=saturate((.28-l)*2.1+.14*lichen);
color=lerp(color,float3(.041,.066,.055),.66*verdigris);
metal*=1.-.61*verdigris;
baseR+=.15*verdigris;'''
pins='''
float w=UV2.y;
float f=P.y*.0027+P.x*.0041-P.z*.0079;
float t=f+Wind*2.12;
float ripple=sin(t+3.*w)+.39*cos(1.61*t+f)+.17*cos(Wind*8.4+P.z*.029);
return float3(22.*ripple*w,29.*sin(t*.67)*w+14.*w,7.*w*cos(t*1.7))*UV2.x;'''
if __name__=='__main__':
    surface('Earthwall','Wall',.127,0.,.94,.633,wall)
    surface('Paving','Limestone',.38,0.,.84,.56,stone)
    surface('Brick','Limestone',.25,0.,.78,.54,stone)
    surface('Timber','Wood',.52,.0,.62,.99,'color*=.73+.36*soiling;')
    surface('Glaze','Limestone',1.,.07,.53,.72,'color*=.75+.26*soiling;')
    surface('Bronze','Bronze',1.26,.79,.51,.98,metalwear)
    surface('Gilt','Bronze',2.41,.78,.39,1.26,'color*=.90+.22*wear;')
    surface('Standard','Silk',1.4,.035,.81,.50,'color*=.83+.28*Mask.r;',True,pins,True)

