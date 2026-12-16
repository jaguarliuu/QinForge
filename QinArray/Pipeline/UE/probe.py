import unreal as u, json
from pathlib import Path
import os
work_measure=Path(os.environ.get('QIN_BULK','D:/QinForge'))/'Work/Measurements'
work_measure.mkdir(exist_ok=True,parents=True)
ans={}
for cls in ['MaterialExpressionCustom','Material','MaterialExpressionWorldPosition','MaterialExpressionVertexColor','MaterialExpressionTextureObjectParameter','CustomInput','CustomOutput','MaterialExpressionTextureSampleParameterCube','MaterialExpressionVectorParameter','CustomMaterialOutputType','MaterialExpressionCameraVectorWS','WorldPositionIncludedOffsets','MaterialShadingModel','MaterialSamplerType','TextureCompressionSettings','MaterialUsage','TextureGroup','MaterialExpressionVertexNormalWS','MaterialExpressionCameraPositionWS','MaterialExpressionTime','MaterialExpressionTextureCoordinate','SkyLightComponent','DirectionalLightComponent','ExponentialHeightFogComponent','SkyLightSourceType','TextureFactory','FbxStaticMeshImportData','VertexColorImportOption']:
    o=getattr(u,cls,None)
    ans[cls]=[x for x in dir(o) if not x.startswith('_')] if o else []
    ans[cls+'D']=str(o.__doc__)[:5000]
(work_measure/'properties.json').write_text(json.dumps(ans,indent=1),encoding='utf8')
print("QIN_PROBE",len(ans))
