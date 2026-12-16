using UnrealBuildTool;
public class QinArray : ModuleRules {
 public QinArray(ReadOnlyTargetRules Target):base(Target){
 PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
 PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","SlateCore","Slate","RHI","RenderCore","Projects","DeveloperSettings","AudioMixer"});
 }
}
