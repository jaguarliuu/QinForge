import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from common import *

mp=u.MaterialProperty
types=u.CustomMaterialOutputType
st=u.MaterialSamplerType
V=u.LinearColor
def fmt(n):return getattr(types,'CMOT_FLOAT'+str(n))
class Material:
    def __init__(self,name,lit=True,double=False,inst=False,mode=None,sky=False):
        self.dest=base+'/Shading'
        self.name='M_'+name
        path=self.dest+'/'+self.name
        made=els.does_asset_exist(path)
        self.m=load(path) if made else tools.create_asset(self.name,self.dest,u.Material,u.MaterialFactoryNew())
        if made:edit.delete_all_material_expressions(self.m)
        prop(self.m,two_sided=double,shading_model=u.MaterialShadingModel.MSM_DEFAULT_LIT if lit else u.MaterialShadingModel.MSM_UNLIT,
            blend_mode=mode or u.BlendMode.BLEND_OPAQUE)
        if sky:prop(self.m,is_sky=False)
        if inst:
            if hasattr(edit,'set_base_material_usage'):edit.set_base_material_usage(self.m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            else:edit.set_material_usage(self.m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        self.offset=-840
        self.memo={}
    def node(self,cls,x=-1450,y=None,**k):
        if y==None:
            y=self.offset
            self.offset+=195
        return prop(edit.create_material_expression(self.m,cls,x,y),**k)
    def connect(self,src,target,inpin):
        n,p=src if type(src)==tuple else (src,'')
        assert edit.connect_material_expressions(n,p,target,inpin),(self.name,n,p,inpin)
    def outlet(self,n,p,o=''):
        assert edit.connect_material_property(n,o,getattr(mp,'MP_'+p)),(self.name,p,o)
    def expr(self,tag,code,inputs,w=3,extra=None,x=-600,y=0):
        n=self.node(u.MaterialExpressionCustom,x,y,description=tag,output_type=fmt(w),code=code,
            inputs=[prop(u.CustomInput(),input_name=key) for key in inputs],
            additional_outputs=[prop(u.CustomOutput(),output_name=key,output_type=fmt(value))for key,value in (extra or {}).items()])
        for key,o in inputs.items():self.connect(o,n,key)
        return n
    def intrinsic(self,key):
        if key not in self.memo:
            if key=='P':n=self.node(u.MaterialExpressionWorldPosition,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
            elif key=='UV':n=self.node(u.MaterialExpressionTextureCoordinate,coordinate_index=0)
            elif key=='UV2':n=self.node(u.MaterialExpressionTextureCoordinate,coordinate_index=1)
            else:n=self.node(getattr(u,'MaterialExpression'+dict(Cam='CameraVectorWS',Eye='CameraPositionWS',Clock='Time',VC='VertexColor',VN='VertexNormalWS',PN='PixelNormalWS')[key]))
            self.memo[key]=n
        return self.memo[key]
    def ins(self,*keys):return {k:self.intrinsic(k) for k in keys}
    def scalar(self,name,v):
        if name not in self.memo:self.memo[name]=self.node(u.MaterialExpressionScalarParameter,parameter_name=name,default_value=float(v))
        return self.memo[name]
    def vector(self,name,rgb):
        if name not in self.memo:self.memo[name]=self.node(u.MaterialExpressionVectorParameter,parameter_name=name,default_value=V(*rgb,1.))
        return self.memo[name]
    def texture(self,name,src,kind='COLOR'):
        if name not in self.memo:
            self.memo[name]=self.node(u.MaterialExpressionTextureObjectParameter,parameter_name=name,texture=load(src),sampler_type=getattr(st,'SAMPLERTYPE_'+kind))
        return self.memo[name]
    def sample(self,k,fmt='D',coord=None):
        sampler=getattr(st,'SAMPLERTYPE_'+dict(D='COLOR',N='NORMAL',A='MASKS')[fmt])
        n=self.node(u.MaterialExpressionTextureSample,x=-1060,texture=load('Surface/T_'+k+'_'+fmt),sampler_type=sampler)
        if coord:self.connect(coord,n,'UVs')
        return (n,'RGB')
    def constant(self,v,p):
        self.outlet(self.node(u.MaterialExpressionConstant,x=-330,r=float(v)),p)
    def dynamic(self):
        return dict(Flags=self.texture('States','/Engine/EngineResources/WhiteSquareTexture'),Now=self.scalar('Now',0.),Swap=self.scalar('Swap',0.))
    def done(self):
        edit.recompile_material(self.m)
        save(self.m)
        print('QIN_MAT',self.name,edit.get_num_material_expressions(self.m))
def code(name):
    return (project/'Pipeline/UE/HLSL'/(name+'.ush')).read_text(encoding='utf-8-sig')

