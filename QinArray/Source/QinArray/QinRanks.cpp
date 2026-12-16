#include "QinMode.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/World.h"

void AQinMode::MakeRanks()
{
    auto* Rack=GetWorld()->SpawnActor<AActor>();
    USceneComponent* Station=NewObject<USceneComponent>(Rack);
    Rack->SetRootComponent(Station);
    Station->RegisterComponent();
    for(const TCHAR* Name:{TEXT("Guard"),TEXT("Company"),TEXT("File"),TEXT("Distant"),TEXT("Bearer"),TEXT("Horizon")}){
        const FString Asset=FString::Printf(TEXT("/Game/Qin/Geometry/SM_%s.SM_%s"),Name,Name);
        UStaticMesh* Model=LoadObject<UStaticMesh>(nullptr,*Asset);
        if(!Model){UE_LOG(LogTemp,Error,TEXT("QIN_MISSING %s"),Name);return;}
        auto* B=NewObject<UInstancedStaticMeshComponent>(Rack);
        B->SetMobility(EComponentMobility::Movable);
        B->SetStaticMesh(Model);
        B->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        B->SetCanEverAffectNavigation(false);
        B->SetCastShadow(Regiments.Num()<3 || Regiments.Num()==4);
        B->SetupAttachment(Station);
        B->RegisterComponent();
        if(Regiments.Num()==4){
            B->SetNumCustomDataFloats(6);
            for(int k=0;k<3;++k)BindState(B->CreateDynamicMaterialInstance(k));
        }else BindState(B->CreateDynamicMaterialInstance(0));
        Regiments.Add(B);
    }
}
void AQinMode::TrackRanks()
{
    if(Regiments.Num()!=6)return;
    FVector P=Pose.Position*.01;
    const FVector Look=Pose.Aim.Vector();
    double L=P.Z>280.?93.0:P.Z>75.?44.:P.Z>23.?21.:8.;
    if(FVector::DistSquared(P,Anchor)<L*L && (Look|Sight)>.982)return;
    bool High=P.Z>1410.||(!bMovie&&Page==3&&P.Z>800.);
    if(High && Anchor.Z>1410.)return;
    Anchor=P;
    Sight=Look;
    TArray<FTransform> Targets[6];
    TArray<float> Poses;
    if(!High){
        // Only platoons within visual range need geometry. The cell addresses
        // do not move. All distances include altitude to bound aerial cost.
        const int FirstV=FMath::Max(0,FMath::FloorToInt((P.X-1460.)/120.));
        const int LastV=FMath::Min(49,FMath::FloorToInt((P.X+1460.)/120.));
        const int FirstU=FMath::Max(0,FMath::FloorToInt((P.Y+3000.-1460.)/100.));
        const int LastU=FMath::Min(59,FMath::FloorToInt((P.Y+3000.+1460.)/100.));
        for(int v=FirstV;v<=LastV;++v)
            for(int u=FirstU;u<=LastU;++u)
                for(int j=0;j<10;++j)
                    for(int i=0;i<10;++i){
                        FVector Base(v*120.+3.36+j*11.328,u*100.-3000.+2.80+i*9.44,0.);
                        double R2=FVector::DistSquared(P,Base+FVector(5.664,4.72,1.25));
                        if(R2>=1410.*1410.)continue;
                        uint32 hash=uint32((v*10+j)*600+u*10+i)+712439u;
                        hash^=hash>>16;hash*=0x7feb352du;hash^=hash>>15;hash*=0x846ca68bu;hash^=hash>>16;
                        const double split=double(hash&0xffff)/65535.;
                        const double horizon=584.+594.*split;
                        const double standard=279.+149.*split;
                        if(R2>177.*177. && ((Base-P)|Look)<FMath::Sqrt(R2)*.285)continue;
                        const int Band=R2<43.*43.?0:R2<143.*143.?1:R2<standard*standard?2:R2<horizon*horizon?3:5;
                        if(R2<39.*39. && (j==0 || i==0 || i==9 || R2<16.*16.)){
                            FRandomStream Salt(((v*10+j)*600+u*10+i)+13);
                            for(int row=0;row<10;++row)for(int man=0;man<10;++man){
                                FVector Where=Base+FVector((row+.5)*1.1328+Salt.FRandRange(-.026f,.026f),
                                    (man+.5)*.944+Salt.FRandRange(-.027f,.027f),0.);
                                const double H=Salt.FRandRange(.954f,1.041f);
                                float yaw=Salt.FRandRange(-1.96f,1.96f);
                                const float W=Salt.FRandRange(.941f,1.015f);
                                FRotator Turn(0,90.+yaw,0);
                                Targets[4].Emplace(Turn,Where*100.,FVector(W,W,H));
                                Poses.Append({float(Where.Y),float(Where.X),Salt.FRand(),FMath::DegreesToRadians(yaw),float(H),W});
                            }
                        }else Targets[Band].Emplace(Base*100.);
                    }
    }
    for(int b=0;b<6;++b){
        UInstancedStaticMeshComponent* C=Regiments[b];
        C->ClearInstances();
        if(!Targets[b].IsEmpty()){
            C->AddInstances(Targets[b],false,false,false);
            if(b==4)C->SetCustomData(0,Targets[b].Num()-1,Poses,true);
        }
    }
    if(bRecord)UE_LOG(LogTemp,Display,TEXT("QIN_BANDS %d %d %d %d %d %d"),Targets[0].Num(),Targets[1].Num(),Targets[2].Num(),Targets[3].Num(),Targets[4].Num(),Targets[5].Num());
}
