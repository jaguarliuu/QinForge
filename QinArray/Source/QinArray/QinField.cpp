#include "QinMode.h"
#include "QinSignalComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"

void AQinMode::BindState(UMaterialInstanceDynamic* Mat)
{
    if(!Mat)return;
    LiveMaterials.AddUnique(Mat);
    Mat->SetTextureParameterValue(TEXT("States"),Atlas);
}
void AQinMode::InitField()
{
    Pixels.Init(FColor(255,255,0,0),qin::Width*qin::Height);
    Atlas=UTexture2D::CreateTransient(qin::Width,qin::Height,PF_B8G8R8A8);
    Atlas->NeverStream=true;
    Atlas->SRGB=false;
    Atlas->Filter=TF_Nearest;
    Atlas->AddressX=TA_Clamp;
    Atlas->AddressY=TA_Clamp;
    Atlas->UpdateResource();
    Celestial();
    Tallies.SetNum(8);
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
        for(int i=0;i<8;++i)if(It->ActorHasTag(FName(FString::Printf(TEXT("TSReturn%d"),i))))Tallies[i]=*It;
    Orbits.SetNum(3);
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
        for(int j=0;j<3;++j)if(It->ActorHasTag(FName(FString::Printf(TEXT("TSOrbit%d"),j))))Orbits[j]=*It;
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
        if(It->ActorHasTag(TEXT("TSField")))
            BindState(It->GetStaticMeshComponent()->CreateDynamicMaterialInstance(0));
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
        if(It->ActorHasTag(TEXT("TSWind"))){
            auto* Mesh=It->GetStaticMeshComponent();
            for(int k=0;k<Mesh->GetNumMaterials();++k){
                if(auto* Mat=Mesh->CreateDynamicMaterialInstance(k))WindMaterials.Add(Mat);
            }
        }
    UE_LOG(LogTemp,Display,TEXT("QIN_BOARD actors=%d flags=%d footprint=%d"),LiveMaterials.Num(),qin::Soldiers,Pixels.Num());
}
// The feedback mirror displays the last byte actually received at the north end.
// Each dial is a reversible mesh. Read its transform back for the audit.
static constexpr double Tilt=18.675253;
int32 AQinMode::ReadDials()const
{
    if(Tallies.Num()!=8)return -1;
    const auto normal=FRotator(Tilt,0.,0.).Vector();
    int32 value=0;
    for(int i=0;i<8;++i){
        if(!Tallies[i])return -1;
        const double projection=normal.Dot(Tallies[i]->GetActorForwardVector());
        if(FMath::Abs(projection)<.9996)return -1;
        if((projection<0.)!=Swap)value|=1<<i;
    }
    return value;
}
void AQinMode::TurnDials()
{
    if(Tallies.Num()!=8)return;
    const int32 command=Relay.last^(Swap?255:0);
    for(int i=0;i<8;++i){
        if(!Tallies[i])continue;
        int target=(command>>i)&1;
        auto& f=DialPose[i];
        if(f.Mode!=target||bFirst){
            f.Motion=(bFirst||f.Mode<0)?Now-1.:Now+.011*(7-i);
            f.From=f.Amount;
            f.Mode=target;
        }else if(f.Amount==target)continue;
        double span=bMovie?.392:.312;
        double u=FMath::Clamp((Now-f.Motion)/span,0.,1.);
        // A small damped stop in the last quarter of a half-turn.
        double a=FMath::SmoothStep(0.,.86,u)+.018*FMath::SmoothStep(.74,.89,u)*(1.-FMath::SmoothStep(.89,1.,u));
        f.Amount=u>=1.?double(target):FMath::Lerp(f.From,double(target),a);
        Tallies[i]->SetActorRotation(FRotator(Tilt+180.*f.Amount,0.,0.));
    }
}
void AQinMode::MoveSky()
{
    if(Orbits.Num()<3)return;
    FQuat Axis(FVector::UpVector,FMath::DegreesToRadians(23.9));
    double seconds=bMovie?MovieTime:Now;
    const double speed[]={.137,-.26,.416};
    const double initial[]={.73,1.29,-.55};
    for(int i=0;i<3;++i){
        Axis*=FQuat(i==1?FVector::UpVector:FVector::RightVector,initial[i]+seconds*speed[i]);
        if(Orbits[i])Orbits[i]->SetActorRotation(Axis);
    }
}
void AQinMode::UploadField()
{
    MoveSky();
    ProjectSky();
    TurnDials();
    float Time=float(FMath::Fmod(Now,1310.72));
    int32 When=FMath::FloorToInt(Time*50.f)&65535;
    for(UMaterialInstanceDynamic* Mat:LiveMaterials){
        Mat->SetScalarParameterValue(TEXT("Prior"),float(FMath::Fmod(LastWind,1310.72)));
        Mat->SetScalarParameterValue(TEXT("PriorSweep"),PriorSweep);
        Mat->SetScalarParameterValue(TEXT("Now"),Time);
        Mat->SetScalarParameterValue(TEXT("Sweep"),Sweep);
        Mat->SetScalarParameterValue(TEXT("Swap"),Swap?1.f:0.f);
    }
    for(UMaterialInstanceDynamic* Mat:WindMaterials){
        Mat->SetScalarParameterValue(TEXT("PrevOrder"),LastOrder);
        Mat->SetScalarParameterValue(TEXT("PrevWind"),LastWind);
        Mat->SetScalarParameterValue(TEXT("Wind"),float(Now));
        Mat->SetScalarParameterValue(TEXT("Order"),Order);
    }
    LastOrder=Order;LastWind=float(Now);PriorSweep=Sweep;
    auto& Field=Unit->field;
    bool Changed=bFirst;
    // Settle the history once, so the modular timestamp never creates ghost waves.
    for(int32 j=Stale.Num()-1;j>=0;--j){
        FColor& C=Pixels[Stale[j]];
        int32 Age=(When-(int(C.B)+256*int(C.A)))&65535;
        if(Age>=60||C.G==C.R){
            C.G=C.R;Changed=true;
            Stale.RemoveAtSwap(j,1,EAllowShrinking::No);
        }
    }
    for(int Tile:Field.changes())
        for(int p=0;p<100;++p){
            int k=qin::stamp(Tile,p);
            uint8 Value=Field.peek(Tile,p)*255;
            FColor& C=Pixels[k];
            if(!bFirst && C.R==Value)continue;
            if(!bFirst && C.R==C.G)Stale.Add(k);
            C=FColor(Value,bFirst?Value:C.R,When&255,When>>8);
            Changed=true;
        }
    Field.resetDirty();
    if(!Changed)return;
    bFirst=false;
    auto* Area=new FUpdateTextureRegion2D(0,0,0,0,qin::Width,qin::Height);
    const auto Bytes=Pixels.Num()*sizeof(FColor);
    uint8* Copy=static_cast<uint8*>(FMemory::Malloc(Bytes));
    FMemory::Memcpy(Copy,Pixels.GetData(),Bytes);
    Atlas->UpdateTextureRegions(0,1,Area,qin::Width*4,4,Copy,
        [](uint8* Src,const FUpdateTextureRegion2D* Region){FMemory::Free(Src);delete Region;});
}
UQinSignalComponent* AQinMode::SpawnBearer(const FVector& Position)
{
    auto* Skin=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Qin/CH_SOL_001/SK_SOL_001.SK_SOL_001"));
    if(!Skin){UE_LOG(LogTemp,Error,TEXT("QIN_MISSING signalman"));return nullptr;}
    auto* Man=GetWorld()->SpawnActor<ASkeletalMeshActor>(Position,FRotator(0,90,0));
    if(!Man)return nullptr;
    auto* Surface=Man->GetSkeletalMeshComponent();
    Surface->SetSkeletalMeshAsset(Skin);
    Surface->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Surface->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    auto* Flag=NewObject<UQinSignalComponent>(Man);
    Flag->RaiseSeconds=.34f;
    Flag->RegisterComponent();
    return Flag;
}
void AQinMode::Muster()
{
    for(int i=0;i<3;++i){
        FVector P=i==0?FVector(-1090,-245,0):i==1?FVector(-1090,0,0):FVector(-1250,265,0);
        if(auto* Flag=SpawnBearer(P))Speakers.Add(Flag);
    }
}
void AQinMode::Demonstrate()
{
    if(Speakers.Num()<3)return;
    auto Show=[this](int i,bool b){
        // CH_SOL_001 physical axis: black=negative. The book's convention is applied here.
        EQinSignal arm=b!=Swap?EQinSignal::Zero:EQinSignal::One;
        if(Speakers[i]->GetRequestedSignal()!=arm){
            Speakers[i]->SetSignal(arm);
            if(Page==2)Beat(EBeat::Cloth,i==2?.44f:.34f,.88f+.092f*i);
        }
    };
    auto Read=[this](int i,bool& b){
        bool White=false;
        if(!Speakers[i]->ReadBit(White))return false;
        b=White==Swap;return true;
    };
    if(bMovie&&!bSecond&&!bRiver&&MovieTime<25.){
        GateReady=false;
        for(auto* Voice : {Speakers[0].Get(),Speakers[1].Get(),Speakers[2].Get()})
            if(Voice->GetRequestedSignal()!=EQinSignal::Ready)Voice->SetSignal(EQinSignal::Ready);
        return;
    }
    Show(0,GateA);
    if(Gate==4){
        if(Speakers[1]->GetRequestedSignal()!=EQinSignal::Ready)Speakers[1]->SetSignal(EQinSignal::Ready);
    }else Show(1,GateB);
    bool A=false,B=false;
    GateReady=false;
    if(Read(0,A)&&(Gate==4?Speakers[1]->IsSettled():Read(1,B))){
        bool v=qview::Truth(Gate,A,B);
        Show(2,v);
        GateReady=Read(2,GateY);
    }else if(Speakers[2]->GetRequestedSignal()!=EQinSignal::Ready){
        Speakers[2]->SetSignal(EQinSignal::Ready);
    }
}
