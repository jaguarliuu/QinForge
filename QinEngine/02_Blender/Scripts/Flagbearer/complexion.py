def complexion():
    me=head.data
    puv=me.uv_layers.new(name='Pigment')
    me.uv_layers.active_index=0
    mask=me.color_attributes.new(name='Glaze',type='FLOAT_COLOR',domain='POINT')
    pUV=[]
    for i,v in enumerate(me.vertices):
        x,y,z=v.co
        u=.5+x/24;vpx=(177-z)*1120/30
        slope=spl([(0,0),(310,6),(515,12),(702,18),(808,20),(1020,30)],vpx)
        uv=(u,1-(vpx*1.25-slope)/1402)
        pUV.append(uv)
        mix=smooth((-y-2.65)/4.5)*smooth((7.78-abs(x))/1.8)*smooth((z-149.85)/2.75)*smooth((174-z)/3)
        eye=sqrt(((abs(x)-3.12)/1.43)**2+((z-163.2)/.52)**2)
        mix*=.96*(.03+.97*smooth((eye-.69)/.56))
        mask.data[i].color=(mix,mix,mix,1)
    # UV layers are explicitly bound for export and baking.
    puv=me.uv_layers['Pigment']
    for loop in me.loops:puv.data[loop.index].uv=pUV[loop.vertex_index]
    mat=MAT['Skin'].copy();mat.name='QIN • Complexion';MAT['Complexion']=mat
    head.data.materials[0]=mat
    nt=mat.node_tree;wire=nt.links.new
    def node(typ,x,y):
        a=nt.nodes.new('ShaderNode'+typ);a.location=(x,y);return a
    b=nt.nodes.get('Principled BSDF')
    n=node('TexImage',-680,1220);n.image=bpy.data.images.load(str(DATA/'portrait.png'),check_existing=True)
    uv=node('UVMap',-970,1180);uv.uv_map='Pigment';wire(uv.outputs[0],n.inputs[0])
    c=node('VertexColor',-300,1060);c.layer_name='Glaze'
    mix=node('MixRGB',320,690);wire(c.outputs[0],mix.inputs[0])
    wire(b.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    gain=node('MixRGB',-204,1260);gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;gain.inputs[2].default_value=(.82,.81,.78,1)
    wire(n.outputs[0],gain.inputs[1]);wire(gain.outputs[0],mix.inputs[2])
    wire(mix.outputs[0],b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value=.115
    b.inputs['Specular IOR Level'].default_value=.34
    high=node('Bump',420,-650);high.inputs['Strength'].default_value=.24;high.inputs['Distance'].default_value=.085
    wire(b.inputs['Normal'].links[0].from_socket,high.inputs['Normal']);wire(mix.outputs[0],high.inputs['Height']);wire(high.outputs[0],b.inputs['Normal'])
complexion()
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
surface=head.evaluated_get(deps)
def raycast(x,z):
    hit,loc,N,index=surface.ray_cast((x,-36,z),(0,1,0))
    return loc,N

