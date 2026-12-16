#include "QinMode.h"
#include "QinOverlay.h"
#include "QinSignalComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/GameViewportClient.h"
#include "EngineUtils.h"
#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"
#include "Misc/App.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

AQinMode::AQinMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=AQinOverlay::StaticClass();
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=true;
    PrimaryActorTick.TickGroup=TG_PostPhysics;
}
void AQinMode::BeginPlay()
{
    Super::BeginPlay();
    const TCHAR* Args=FCommandLine::Get();
    bEdictTest=FParse::Param(Args,TEXT("QinEdictTest"));
    bTrial=bEdictTest||FParse::Param(Args,TEXT("QinTrial"));
    bProfile=FParse::Param(Args,TEXT("QinPerf"));
    FParse::Value(Args,TEXT("QinSamples="),PerfLength);
    PerfLength=FMath::Clamp(PerfLength,120,12000);
    bRecord=FParse::Param(Args,TEXT("QinPlates"));
    FParse::Value(Args,TEXT("QinOrder="),Order);
    bShowUI=FParse::Param(Args,TEXT("QinUI"));
    bQuiet=(bRecord&&!bShowUI)||FParse::Param(Args,TEXT("QinClean"));
    Storage=FPaths::ProjectSavedDir()/TEXT("Qin");
    FParse::Value(Args,TEXT("QinStorage="),Storage);
    Run=TEXT("look");
    FParse::Value(Args,TEXT("QinRun="),Run);
    FParse::Value(Args,TEXT("QinWarm="),Warm);
    CaptureConfig(Args);
    // Maintain a cinema-friendly pace on the desktop even when a fresh
    // GameUserSettings has no local frame cap. Benchmarks are uncapped by default.
    if(GetWorld()->WorldType==EWorldType::Game&&!bTrial&&!bAutoCapture&&!bRecord&&!FParse::Param(Args,TEXT("QinListen"))){
        int ceiling=bProfile?0:60;
        bool custom=FParse::Value(Args,TEXT("QinCap="),ceiling);
        if(GEngine&&(bProfile||custom||GEngine->GetMaxFPS()<=0.))
            GEngine->SetMaxFPS(float(FMath::Clamp(ceiling,0,240)));
        if(bProfile&&FParse::Param(Args,TEXT("QinFinish")))
            if(auto* fence=IConsoleManager::Get().FindConsoleVariable(TEXT("r.FinishCurrentFrame")))
                fence->Set(1,ECVF_SetByCode);
    }
    if((bTrial||bAutoCapture||bRecord||FParse::Param(Args,TEXT("QinListen")))&&GetWorld()->WorldType==EWorldType::Game){
        // The headless audio renderer latches the boot tick (1/30) during InitializeHardware.
        FApp::SetFixedDeltaTime(1./(FParse::Param(Args,TEXT("QinListen"))?30:FramesPerSecond*Subsamples));
        FApp::SetUseFixedTimeStep(true);
    }
    FString List=TEXT("1,2,3,4,5,6");
    FParse::Value(Args,TEXT("QinShots="),List);
    TArray<FString> Words;
    List.Replace(TEXT("+"),TEXT(",")).ParseIntoArray(Words,TEXT(","));
    for(const auto& Word:Words)Plates.Add(FMath::Clamp(FCString::Atoi(*Word),bShowUI?0:1,bShowUI?9:31));
    if(Plates.IsEmpty())Plates.Add(1);
    Driver=GetWorld()->GetFirstPlayerController();
    if(!Driver){UE_LOG(LogTemp,Error,TEXT("QIN_MISSING camera driver"));return;}
    Driver->bAutoManageActiveCameraTarget=false;
    for(TActorIterator<ACameraActor> It(GetWorld());It;++It)
        if(It->ActorHasTag(TEXT("TSStandby"))){Lens=*It;break;}
    if(!Lens)Lens=GetWorld()->SpawnActor<ACameraActor>();
    Driver->SetViewTarget(Lens);
    Unit=MakeUnique<qin::Machine>();
    FParse::Value(Args,TEXT("QinSkyShot="),Zodiac);
    FParse::Value(Args,TEXT("QinSkyCase="),Orbital);
    Orbital=FMath::Clamp(Orbital,0,2);
    bTwin=FParse::Param(Args,TEXT("QinTwin"));
    LoadBench(true);
    InitField();
    MakeRanks();
    Muster();
    if(bShowUI)OpenView(Plates[0]);else Select(Plates[0]);
    if(bRecord&&Page==0){
        if(FParse::Param(Args,TEXT("QinPlot")))Apply(EQinCmd::Illustrate);
        if(FParse::Param(Args,TEXT("QinRule")))Apply(EQinCmd::Banner,2);
        int32 angle=0;if(FParse::Value(Args,TEXT("QinPoint="),angle))FlagCamera(angle);
    }
    if(FParse::Param(Args,TEXT("QinClean")))bQuiet=true;
    SetMouse(!bQuiet);
    StartSound();
    if(bAutoCapture||bInReel){
        if(bRequestRiver&&FParse::Param(Args,TEXT("QinEdict"))){
            int32 op=0,first=1,second=0;
            FParse::Value(Args,TEXT("QinOp="),op);
            FParse::Value(Args,TEXT("QinA="),first);
            FParse::Value(Args,TEXT("QinB="),second);
            if(op<0||op>=9||first<0||first>255||second<0||second>255){
                UE_LOG(LogTemp,Error,TEXT("QIN_CAPTURE invalid live order"));
                if(bAutoCapture)FPlatformMisc::RequestExit(false);
            }else BeginEdict(op,first,second,FParse::Param(Args,TEXT("QinReverse")));
        }else ShowFilm(true,bRequestSecond,bRequestRiver);
    }
    Demonstrate();
    UploadField();
    TrackRanks();
#if WITH_EDITOR
    if(bRecord||bTrial||bProfile||bAutoCapture)FAssetCompilingManager::Get().FinishAllCompilation();
#endif
    UE_LOG(LogTemp,Display,TEXT("QIN_SYSTEM ready @%s shots=%d"),*GetWorld()->GetName(),Plates.Num());
}
void AQinMode::SetPose(const FQinPose& View,bool Cut)
{
    Pose=View;
    Lens->SetActorLocationAndRotation(View.Position,View.Aim);
    auto* Cam=Lens->GetCameraComponent();
    int W=0,H=0;
    Driver->GetViewportSize(W,H);
    Cam->bConstrainAspectRatio=false;
    Cam->bOverrideAspectRatioAxisConstraint=true;
    Cam->SetAspectRatioAxisConstraint(AspectRatio_MaintainXFOV);
    const float Aspect=H>0&&W>0?float(W)/H:16.f/9.f;
    Cam->SetAspectRatio(Aspect);
    const float Expand=FMath::Max(1.f,Aspect*9.f/16.f);
    Cam->SetFieldOfView(FMath::RadiansToDegrees(2.f*FMath::Atan(Expand*FMath::Tan(FMath::DegreesToRadians(View.Field*.5f)))));
    if(Cut && Driver->PlayerCameraManager)
        Driver->PlayerCameraManager->SetGameCameraCutThisFrame();
}
void AQinMode::Select(int32 Shot)
{
    Angle=Shot;
    switch(Shot){
        case 1:SetPose(FQinPose({-133.81,.3,109.63},FRotator(-9.0,1.9,0),68),true);break;
        case 2:SetPose(FQinPose({-20.6,-.6,1.55},FVector(-11.2,.13,1.40),54),true);break;
        case 3:SetPose(FQinPose({-30.,-24.,13.},FRotator(-11,18,0),62),true);break;
        case 4:SetPose(FQinPose({3000.,0.,7650.},FRotator(-89.99,0,0),74),true);break;
        case 5:SetPose(FQinPose({188.,201.,39.},FVector(-137.,0.,65.),66),true);break;
        case 6:SetPose(FQinPose({-1560.,-2050.,2220.},FVector(2400.,280.,0.),76),true);break;
        case 7:SetPose(FQinPose({2100.,-15.,620.},FRotator(-47,13,0),62),true);break;
        case 8:SetPose(FQinPose({-14.2,-2.73,1.36},FVector(-10.9,-2.45,1.54),38),true);break;
        case 10:SetPose(FQinPose({-130.90,1.23,109.54},FVector(-129.03,-.71,109.32),54),true);break;
        case 11:SetPose(FQinPose({64.,-132.,205.},FVector(-179.,0.,77.),68),true);break;
        case 12:SetPose(FQinPose({-126.25,1.47,109.28},FVector(-129.02,-.8,109.19),50),true);break;
        case 13:SetPose(FQinPose({-85.,85.,128.},FVector(-200.,0.,116.),55),true);break;
        case 14:SetPose(FQinPose({-133.7,.66,109.98},FRotator(-10.6,-6.0,0.),74),true);break;
        case 16:SetPose(FQinPose({-148.8,-10.13,110.07},FVector(-143.78,-7.83,110.03),53),true);break;
        case 17:SetPose(FQinPose({-146.47,-9.171,109.861},FVector(-143.85,-7.68,110.02),48),true);break;
        case 18:SetPose(FQinPose({-175.03,-1.31,110.09},FVector(-128.64,0.,109.44),43),true);break;
        case 19:SetPose(FQinPose({-132.87,7.49,109.94},FVector(-130.10,6.13,109.85),42),true);break;
        case 20:SetPose(FQinPose({-124.26,-4.73,109.55},FVector(-131.24,-.45,109.36),42),true);break;
        case 21:SetPose(FQinPose({-137.14,-1.704,110.22},FVector(-129.22,-.80,109.20),43),true);break;
        case 22:SetPose(FQinPose({-3.,2.88,1.88},FVector(41.,11.6,1.57),45),true);break;
        case 23:SetPose(FQinPose({-17.58,1.63,1.186},FVector(-12.34,2.71,1.65),42),true);break;
        case 24:SetPose(FQinPose({-148.46,-1.99,112.15},FVector(-114.,-.49,107.07),49),true);break;
        case 25:SetPose(FQinPose({-27.2,2.37,6.07},FVector(-106.,0.,64.74),73),true);break;
        case 31:SetPose(FQinPose({-63.47,-.32,62.38},FVector(-93.28,0.,54.16),57),true);break;
        case 26:SetPose(FQinPose({-133.51,2.89,109.45},FVector(-137.34,5.22,109.099),47),true);break;
        case 27:SetPose(FQinPose({-144.71,-.22,109.24},FVector(-140.24,-5.21,109.256),38),true);break;
        case 28:SetPose(FQinPose({-158.05,2.58,108.94},FVector(-127.12,.611,109.51),54),true);break;
        case 29:SetPose(FQinPose({.38,-7.27,1.35},FVector(3.22,-6.719,1.506),55),true);break;
        case 30:SetPose(FQinPose({3.31,.9,1.21},FVector(5.07,5.44,1.374),44),true);break;
        case 15:SetPose(FQinPose({-7.22,-21.34,1.36},FVector(14.,-12.,1.52),55),true);break;
        case 9:SetPose(FQinPose({-130.95,-2.24,109.52},FVector(-129.03,-1.10,109.52),54),true);break;
    }
}
void AQinMode::Take(const FString& Name)
{
    FString Path=FPaths::ConvertRelativePathToFull(Storage/TEXT("Preview")/Name+TEXT(".png"));
    IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true);
    FScreenshotRequest::RequestScreenshot(Path,false,false);
    UE_LOG(LogTemp,Display,TEXT("QIN_SHOT %s frame=%d A=%d B=%d ready=%d Y=%d axis=%.2f out=%d pose=%.3f"),
        *Path,Frame,GateA,GateB,GateReady,GateY,Speakers.Num()?Speakers[2]->GetAxis():0.f,Unit->out,Order);
}
void AQinMode::Verify()
{
    if(!bRecord)return;
    const int Wait=Warm+PlateIndex*30;
    if(Frame==Wait)Take(FString::Printf(TEXT("%s_%d"),*Run,bShowUI?Page:Angle));
    if(Frame==Wait+4){
        if(PlateIndex+1>=Plates.Num()){FPlatformMisc::RequestExit(false);return;}
        ++PlateIndex;
        if(bShowUI)OpenView(Plates[PlateIndex]);else Select(Plates[PlateIndex]);
    }
}
void AQinMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if(!Driver||!Unit||!Lens)return;
    ++Frame;
    if(Frame==50)UE_LOG(LogTemp,Display,TEXT("QIN_TIMING world=%.6f app=%.6f fixed=%.6f"),DeltaSeconds,FApp::GetDeltaTime(),FApp::GetFixedDeltaTime());
    if(!bAutoCapture&&!bRecord&&!bProfile){
        int32 Width=0,Height=0;
        Driver->GetViewportSize(Width,Height);
        if(Height>0&&Width>0&&FMath::Abs(Lens->GetCameraComponent()->AspectRatio-float(Width)/Height)>.0001f)
            SetPose(Pose,true);
    }
    const double cpuStart=bProfile?FPlatformTime::Seconds():0.;
    if(!bMovie&&(!Rig.active()||!Rig.paused))Now+=DeltaSeconds;
    if(!bRecord&&!bAutoCapture&&!bProfile)ReadController(DeltaSeconds);
    if(Rig.active())DriveHands(DeltaSeconds);
    else{
        Play(DeltaSeconds);
        Demonstrate();
        AuditGate(DeltaSeconds);
        if(!bHold&&!bMenu&&!bExit&&!bMovie&&!Study.IsValid())Link(DeltaSeconds);
    }
    UploadField();
    if(bProfile)Cost=(FPlatformTime::Seconds()-cpuStart)*1.e3;
    TrackRanks();
    if(bProfile)BuildTime=(FPlatformTime::Seconds()-cpuStart)*1.e3-Cost;
    Verify();
    if(bAutoCapture)FilmOutput();
    if(bEdictTest)EdictTest();else if(bTrial)Exercise();
    if(bListen)TestSound();
    if(bProfile)Profile();
#if !UE_BUILD_SHIPPING
    static const bool bWitness=FParse::Param(FCommandLine::Get(),TEXT("QinWitness"));
    if(bWitness&&GetWorld()->WorldType==EWorldType::Game)RecordWitness();
#endif
}
