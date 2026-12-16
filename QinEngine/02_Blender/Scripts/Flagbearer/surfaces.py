MAT={}
def material(name,colour,rough=.58,metal=0,fibre=0,grain=None,tex=None,tone=1,tint=None):
    mat=bpy.data.materials.new('QIN • '+name);MAT[name]=mat
    mat.use_nodes=True;mat.diffuse_color=(*lin(colour),1);mat.roughness=rough;mat.metallic=metal
    nt=mat.node_tree
    def node(typ,x,y):
        a=nt.nodes.new('ShaderNode'+typ);a.location=(x,y);return a
    def wire(o,i):nt.links.new(o,i)
    b=nt.nodes.get('Principled BSDF');b.location=(690,280);nt.nodes.get('Material Output').location=(1010,280)
    b.inputs['Base Color'].default_value=(*lin(colour),1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if fibre:
        b.inputs['Sheen Weight'].default_value=fibre;b.inputs['Sheen Roughness'].default_value=.63
    t=node('TexCoord',-1330,100)
    def noise(sc,x,y,detail=3):
        n=node('TexNoise',x,y);n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.69
        wire(t.outputs['Generated'],n.inputs[0]);return n.outputs[0]
    def ramp(src,x,y,cols):
        n=node('ValToRGB',x,y);cr=n.color_ramp
        for i,(p,c) in enumerate(cols):
            e=cr.elements[i] if i<2 else cr.elements.new(p);e.position=p;e.color=(*lin(c),1)
        wire(src,n.inputs[0]);return n.outputs[0]
    def mult(a,c,x,y,strength=1):
        n=node('MixRGB',x,y);n.blend_type='MULTIPLY';n.inputs[0].default_value=strength
        wire(a,n.inputs[1])
        if isinstance(c,tuple) or isinstance(c,str):n.inputs[2].default_value=(*lin(c),1)
        else:wire(c,n.inputs[2])
        return n.outputs[0]
    source=None
    if tex:
        n=node('TexImage',-1030,705);n.image=bpy.data.images.load(str(DATA/tex),check_existing=True);wire(t.outputs['UV'],n.inputs[0]);source=n.outputs[0]
        if tint:source=mult(source,tint,-620,720)
    if name=='Skin':
        b.inputs['Subsurface Weight'].default_value=.18;b.inputs['Subsurface Scale'].default_value=.16
        source=mult(source,ramp(noise(23,-980,200),-720,270,[(.29,'b07456'),(.69,'f6d5b1')]),-160,450,.26)
    if grain:
        sc,strength,dist=grain
        n=noise(sc,-970,-420,2.5)
        bump=node('Bump',315,-320);bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
        wire(n,bump.inputs['Height']);wire(bump.outputs[0],b.inputs['Normal'])
        roughout=ramp(n,-415,-450,[(.21,(rough*.73,)*3),(.74,(min(rough*1.27,1),)*3)])
        wire(roughout,b.inputs['Roughness'])
    if source:wire(source,b.inputs['Base Color'])
    return mat
material('Skin','ad7754',.51,grain=(220,.29,.035),tex='skin.png',tint=(.52,.46,.36))
material('Eye','46321d',.19,tex='eyes.png',tint=(.46,.58,.54))
material('Cane','5e3427',.41,grain=(127,.32,.042))
material('Hair','191612',.59,grain=(139,.27,.055))
material('Sable','251911',.57,grain=(177,.28,.046))
material('Jet','0e0e0d',.57,grain=(112,.27,.035))
for key in ('Hair','Jet','Sable'):
    b=MAT[key].node_tree.nodes.get('Principled BSDF')
    b.inputs['Specular IOR Level'].default_value=.19
material('Wine','6b2920',.68,fibre=.14,grain=(90,.25,.06))
# Layered textile and lacquer. Noise is evaluated in rest (ORCO) space.
def patina(name,dark,mid,lit,rough=.7,metal=0,fibre=.16,sc=6,weave=True,dust=0,polish=.34):
    mat=material(name,mid,rough,metal,fibre)
    nt=mat.node_tree;wire=nt.links.new
    def node(typ,x,y):
        a=nt.nodes.new('ShaderNode'+typ);a.location=(x,y);return a
    b=nt.nodes.get('Principled BSDF')
    b.inputs['Specular IOR Level'].default_value=polish
    t=nt.nodes.get('Texture Coordinate')
    def noise(scale,x,y,detail=3.3,kind='Generated'):
        n=node('TexNoise',x,y);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.72
        wire(t.outputs[kind],n.inputs['Vector']);return n.outputs[0]
    def ramp(what,x,y,vals):
        n=node('ValToRGB',x,y);cr=n.color_ramp
        for i,(p,c) in enumerate(vals):
            e=cr.elements[i] if i<2 else cr.elements.new(p);e.position=p;e.color=(*lin(c),1)
        wire(what,n.inputs[0]);return n.outputs[0]
    def mix(a,c,x,y,fac,op='MIX'):
        n=node('MixRGB',x,y);n.blend_type=op
        for k,val in enumerate((fac,a,c)):
            if type(val)==str:n.inputs[k].default_value=(*lin(val),1)
            elif type(val) in (float,int):n.inputs[k].default_value=val
            else:wire(val,n.inputs[k])
        return n.outputs[0]
    grain=noise(90,-1010,410,3.1,'UV')
    broad=noise(sc,-1010,810,5)
    mot=mix(grain,broad,-711,470,.59)
    dye=ramp(mot,-386,590,[(.29,dark),(.50,mid),(.72,lit)])
    if dust:
        col=node('VertexColor',-740,1050);col.layer_name='Dye'
        sep=node('SeparateColor',-530,1050);wire(col.outputs[0],sep.inputs[0])
        d=mix(grain,broad,-410,950,.4)
        work=mix(d,sep.outputs[0],-159,911,1,'MULTIPLY')
        mud=ramp(work,66,1030,[(.31,'000000'),(.44,'504135'),(.64,'dadada')])
        dye=mix(dye,'b39065',300,850,mud)
    height=grain
    if weave:
        def thread(axis,y):
            n=node('TexWave',-970,y);n.wave_type='BANDS';n.bands_direction=axis;n.inputs['Scale'].default_value=79 if axis=='X' else 96
            n.inputs['Distortion'].default_value=2.51;n.inputs['Detail Scale'].default_value=4.9
            wire(t.outputs['UV'],n.inputs[0])
            return n.outputs[0]
        warp,weft=thread('X',-30),thread('Y',-405)
        warp=mix(warp,weft,-573,-242,.51)
        height=mix(warp,grain,-322,-150,.46)
        dye=mix(dye,warp,323,467,.38,'MULTIPLY')
    bump=node('Bump',193,-45);bump.inputs['Strength'].default_value=.41 if weave else .32;bump.inputs['Distance'].default_value=.06 if weave else .026
    wire(height,bump.inputs['Height']);wire(bump.outputs[0],b.inputs['Normal'])
    wire(dye,b.inputs['Base Color'])
    wire(ramp(mot,0,235,[(.25,(max(.19,rough-.18),)*3),(.66,(min(.96,rough+.15),)*3)]),b.inputs['Roughness'])
    return mat
patina('Charcoal','141313','302f2d','514e46',dust=1)
patina('Ash','2a2724','494039','827665')
patina('Ink hem','131414','242423','524841',dust=1)
patina('Bone linen','77634d','b5a389','dfc9a6')
patina('Flax','483a31','736454','ac9674',sc=9,dust=1)
patina('Leg ties','564333','8e795e','b59c7c',sc=12)
patina('Sole','281f18','493829','685342',.79,0,0,12,False)
patina('Black hide','110f0e','2b2420','595047',.52,0,0,16,False)
patina('Sash','210f11','491d20','803d35',.74,0,.12,9)
patina('Cord','2f1512','53251e','994634',.65,0,.04,21)
patina('Lacing','210d0b','4c1e15','a0472e',.59,0,.04,69)
patina('Tarnish','36230f','74502d','ae8954',.47,.52,0,60,False)
patina('Piercing','0b0807','17110f','302720',.72,0,0,26,False)
patina('Lacquer','0e0d0e','28282a','585651',.405,.13,0,22,False,1,.41)
patina('Iron','151414','302f2d','53504a',.46,.16,0,25,False,1,.36)
patina('Edge','201914','493a2e','846842',.48,.31,0,29,False)
patina('Thread','483626','866047','bc9363',.79,0,.06,28,False)
patina('Night','090909','141414','3d3932',.64,0,.115,6)
patina('Ivory','796648','e2d4b6','f5edda',.72,0,.14,5)
patina('Silk','291916','593d33','9a7964',.7,0,.1,11)
