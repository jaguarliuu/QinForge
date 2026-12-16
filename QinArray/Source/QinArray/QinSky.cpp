#include "QinMode.h"
#include "QinOverlay.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/DirectionalLight.h"
#include "Engine/World.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"

void AQinMode::Celestial()
{
    for(TActorIterator<AActor> It(GetWorld());It;++It){
        if(It->ActorHasTag(TEXT("TSDome"))){
            if(auto* Mesh=It->FindComponentByClass<UStaticMeshComponent>())Skydome=Mesh->CreateDynamicMaterialInstance(0);
        }
        if(It->ActorHasTag(TEXT("TSRidge"))){
            if(auto* Mesh=It->FindComponentByClass<UStaticMeshComponent>())Ridge=Mesh->CreateDynamicMaterialInstance(0);
        }
        if(It->ActorHasTag(TEXT("TSSun")))Sunset=It->FindComponentByClass<UDirectionalLightComponent>();
        if(It->ActorHasTag(TEXT("TSSkylight")))Skylight=It->FindComponentByClass<USkyLightComponent>();
        if(It->ActorHasTag(TEXT("TSHaze")))Mist=It->FindComponentByClass<UExponentialHeightFogComponent>();
    }
    if(!Skydome||!Ridge||!Sunset||!Skylight||!Mist){
        UE_LOG(LogTemp,Error,TEXT("QIN_MISSING transit lights, mist or sky material"));return;
    }
    Original.Rotation=Sunset->GetComponentRotation();
    Original.Sun=Sunset->GetLightColor();
    Original.Key=Sunset->Intensity;
    Original.Fill=Skylight->Intensity;
    Original.Ambient=Skylight->GetLightColor();
    Original.Fog=Mist->FogInscatteringLuminance;
    Original.Scatter=Mist->DirectionalInscatteringLuminance;
    for(int i=0;i<2;++i){
        ADirectionalLight* Lamp=GetWorld()->SpawnActor<ADirectionalLight>();
        if(!Lamp)continue;
        UDirectionalLightComponent* L=Lamp->FindComponentByClass<UDirectionalLightComponent>();
        if(!L)continue;
        L->SetMobility(EComponentMobility::Movable);
        L->SetVisibility(false);
        L->SetCastShadows(false);
        L->SetAtmosphereSunLight(false);
        L->SetIntensity(0.f);
        L->SetLightColor(i?FLinearColor(1.f,.361f,.153f):FLinearColor(.476f,.709f,1.f),false);
        Companions.Add(L);
    }
}
void AQinMode::SkyCamera(int32 Slot)
{
    Zodiac=qview::Wrap(Slot,5);
    switch(Zodiac){
        case 0:SetPose(FQinPose({-135.22,.65,109.49},FRotator(4.4,.0,0.),76),true);break;
        case 1:SetPose(FQinPose({-5.36,-2.1,1.33},FRotator(8.2,1.45,0.),76),true);break;
        case 2:SetPose(FQinPose({-151.4,-9.06,109.59},FRotator(6.,3.,0.),76),true);break;
        case 3:SetPose(FQinPose({-164.,.304,109.29},FRotator(7.,2.,0.),72),true);break;
        case 4:SetPose(FQinPose({1342.,302.,138.},FRotator(3.,2.,0.),78),true);break;
    }
}
void AQinMode::ProjectSky()
{
    if(!Skydome||!Ridge||!Sunset||!Skylight||!Mist)return;
    const bool active=(bMovie?bSecond:Page==9&&IsSky())&&Sky.samples>0;
    if(!active){
        if(!bTransit)return;
        bTransit=false;
        Skydome->SetScalarParameterValue(TEXT("Transit"),0.f);
        Ridge->SetScalarParameterValue(TEXT("Transit"),0.f);
        Sunset->SetWorldRotation(Original.Rotation);
        Sunset->SetLightColor(Original.Sun,false);
        Sunset->SetIntensity(Original.Key);
        Skylight->SetLightColor(Original.Ambient);
        Skylight->SetIntensity(Original.Fill);
        Mist->SetFogInscatteringColor(Original.Fog);
        Mist->SetDirectionalInscatteringColor(Original.Scatter);
        for(auto& L:Companions)L->SetVisibility(false);
        return;
    }
    if(!bTransit){
        Skydome->SetScalarParameterValue(TEXT("Transit"),1.f);
        Ridge->SetScalarParameterValue(TEXT("Transit"),1.f);
        for(auto& L:Companions)L->SetVisibility(true);
        Sunset->SetLightColor(FLinearColor(1.f,.644f,.353f),false);
        Skylight->SetLightColor(FLinearColor(.641f,.732f,1.f));
        Skylight->SetIntensity(1.95f);
        Mist->SetFogInscatteringColor(FLinearColor(.304f,.264f,.258f));
        Mist->SetDirectionalInscatteringColor(FLinearColor(.041f,.028f,.018f));
        bTransit=true;
    }
    Skydome->SetScalarParameterValue(TEXT("SkyTime"),float(Now));
    const auto& b=Sky.back().actual;
    const auto& a=Sky.back(Sky.samples>1?1:0).actual;
    // Smooth only the projected lights between *completed* outputs. The dial
    // and the CPU always use exact integer samples. A freeze presents the endpoint.
    const double t=bMovie?TransitPhase:bAuto?FMath::Clamp((Now-EpochAt)*qview::OrbitRates[OrbitSpeed],0.,1.):1.;
    const TCHAR* names[]={TEXT("GoldSun"),TEXT("JadeSun"),TEXT("CinnabarSun")};
    constexpr double power[]={27.,3.49,4.56};
    for(int j=0;j<3;++j){
        double dx=FMath::Lerp(double(a[2*j]),double(b[2*j]),t)-128.;
        double dy=FMath::Lerp(double(a[2*j+1]),double(b[2*j+1]),t)-128.;
        const FVector dir=FRotator(13.6+.199*dy,4.7+.292*dx,0.).Vector();
        Spheres[j]=dir;
        Skydome->SetVectorParameterValue(names[j],FLinearColor(float(dir.X),float(dir.Y),float(dir.Z)));
        Ridge->SetVectorParameterValue(names[j],FLinearColor(float(dir.X),float(dir.Y),float(dir.Z)));
        auto* Light=j==0?Sunset.Get():(Companions.IsValidIndex(j-1)?Companions[j-1].Get():nullptr);
        if(Light){
            Light->SetWorldRotation((-dir).Rotation());
            Light->SetIntensity(float(power[j]*FMath::SmoothStep(-.048,.162,dir.Z)));
        }
    }
}

void AQinOverlay::HeavenPage()
{
    if(!D->Sky.samples||!D->IsSky())return;
    const Ink rice(.99f,.88f,.69f,1),ash(.74f,.684f,.609f,1),gold(.97f,.627f,.263f,1);
    const Ink colors[]={gold,Ink(.29f,.871f,.814f,1),Ink(.969f,.292f,.137f,1)};
    const TCHAR* views[]={TEXT("王台"),TEXT("旗阵"),TEXT("浑仪"),TEXT("朝会"),TEXT("平原")};
    const auto& actual=D->Sky.back().actual;
    const auto& cpu=*D->Unit;
    Shade(0,H-241,W,241,.97f,true);
    float y=H-87;
    Print(39,y-28,FString::Printf(TEXT("天 象    ·    %s"),views[D->Zodiac]),27,rice,0,2);
    Print(40,y+14,FString::Printf(TEXT("%s    /    第  %04llu  步"),qview::Orbits[D->Orbital],cpu.issued),18,ash,0,2);
    Print(40,y+51,D->Waiting()?TEXT("已到推演边界，Enter 重算"):D->bTwin?TEXT("甲星横坐标初值已翻转一位"):TEXT("由八位阵坐标投影至天空"),15,D->Waiting()?gold:ash,0,2);
    float x=W*.5f-508;
    for(int j=0;j<3;++j){
        float a=x+j*136;
        Print(a,y-18,j==0?TEXT("甲"):j==1?TEXT("乙"):TEXT("丙"),18,colors[j],0,2);
        Print(a,y+22,FString::Printf(TEXT("%d,   %d"),actual[2*j],actual[2*j+1]),19,rice);
    }
    x=W-847;
    Button(x,y-10,147,45,D->bAuto?TEXT("空格   暂停"):D->Waiting()?TEXT("空格   重算"):TEXT("空格   继续"),K::Pause,0,D->bAuto,17);
    Button(x+159,y-10,128,45,TEXT("N   推一步"),K::Epoch,0,false,17);
    Button(x+299,y-10,145,45,TEXT("G   换初值"),K::Orbit,-1,false,17);
    Button(x+456,y-10,144,45,TEXT("C   换机位"),K::WatchSky,1,false,17);
    Button(x+612,y-10,196,45,TEXT("Z   回推演台"),K::View,8,false,17,2);
}

