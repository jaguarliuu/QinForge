import unreal as u, pathlib,json
root=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
classes=['FbxImportUI','FbxFactory','FbxSkeletalMeshImportData','FbxAnimSequenceImportData','AssetImportTask','SkeletalMesh','EditorLevelLibrary','EditorActorSubsystem','LevelEditorSubsystem','MaterialEditingLibrary','CameraActor','SkeletalMeshComponent','SkeletalMeshEditorSubsystem','AnimSequence','AnimationDataController','CameraComponent','AnimationAsset','MaterialExpressionTextureSample','EditorAssetSubsystem','PointLightComponent','PostProcessSettings','Texture2D','AnimationLibrary','SkeletalMeshActor','BonePose','AnimPoseExtensions','AnimPoseEvaluationOptions']
out={}
for key in classes:
    cls=getattr(u,key,None)
    if cls:out[key]={'names':[k for k in dir(cls) if not k.startswith('_')],'doc':cls.__doc__}
(root/'_work'/'symbols.json').write_text(json.dumps(out,indent=2),encoding='utf8')
reg=u.AssetRegistryHelpers.get_asset_registry()
reg.search_all_assets(True)
print('QIN_PROBE',list(out),reg.get_assets_by_path('/Game',recursive=True))
