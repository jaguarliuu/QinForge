#include "QinSignalComponent.h"
#include "Animation/BlendSpace1D.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

UQinSignalComponent::UQinSignalComponent()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PrePhysics;
    static ConstructorHelpers::FObjectFinderOptional<UBlendSpace1D> DefaultMotion(
        TEXT("/Game/Qin/CH_SOL_001/BS_SOL_001_Commands.BS_SOL_001_Commands"));
    Motion=DefaultMotion.Get();
}
void UQinSignalComponent::BeginPlay()
{
    Super::BeginPlay();
    Mesh=GetOwner()->FindComponentByClass<USkeletalMeshComponent>();
    if(!Mesh || !Motion)
    {
        UE_LOG(LogTemp,Warning,TEXT("Qin signal requires a skeletal mesh and a command Blend Space."));
        SetComponentTickEnabled(false);
        return;
    }
    Mesh->AddTickPrerequisiteComponent(this);
    Mesh->PlayAnimation(Motion,true);
    if(auto* Node=Mesh->GetSingleNodeInstance())
    {
        Node->SetBlendSpacePosition(FVector::ZeroVector);
        bHasMotion=true;
        SetSignal(InitialSignal);
    }
}
void UQinSignalComponent::SetSignal(EQinSignal NewSignal)
{
    PauseSignal(false);
    if(NewSignal==Requested)return;
    Requested=NewSignal;
    From=CurrentAxis;
    To=(Requested==EQinSignal::One?1.f:Requested==EQinSignal::Zero?-1.f:0.f);
    // Travel is continuous, including an interruption halfway through a lift.
    // The axis passes through neutral before the opposite hand can leave the ready pose.
    Duration=FMath::Max(.10f,RaiseSeconds*FMath::Abs(To-From));
    Elapsed=0;HoldTime=0;
}
void UQinSignalComponent::TickComponent(float DeltaSeconds,ELevelTick TickType,FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaSeconds,TickType,ThisTickFunction);
    if(bPaused || !bHasMotion || !IsValid(Mesh))return;
    if(auto* Node=Mesh->GetSingleNodeInstance())
    {
        if(Elapsed<Duration)
        {
            Elapsed=FMath::Min(Elapsed+DeltaSeconds,Duration);
            const float A=Elapsed/Duration;
            CurrentAxis=FMath::Lerp(From,To,A*A*(3.f-2.f*A));
        }
        else HoldTime+=DeltaSeconds;
        Node->SetBlendSpacePosition(FVector(CurrentAxis,0,0));
    }
}
bool UQinSignalComponent::ReadBit(bool& Bit) const
{
    double L,R;
    return ReadRaised(Bit,L,R);
}
bool UQinSignalComponent::ReadRaised(bool& Bit,double& L,double& R) const
{
    Bit=false;L=R=0.;
    if(!IsSettled() || Requested==EQinSignal::Ready || !IsValid(Mesh))return false;
    // Resolve the actual cloth roots in centimetres. A stopped, missing or out-of-sync
    // animation must not publish the requested bit by looking only at a timer.
    static const FName Left(TEXT("fly_L_1_01")), Right(TEXT("fly_R_1_01"));
    if(Mesh->GetBoneIndex(Left)==INDEX_NONE || Mesh->GetBoneIndex(Right)==INDEX_NONE)return false;
    L=Mesh->GetSocketTransform(Left,RTS_Component).GetLocation().Z;
    R=Mesh->GetSocketTransform(Right,RTS_Component).GetLocation().Z;
    if(L>240 && R<140 && Requested==EQinSignal::Zero)return true;
    if(R>240 && L<140 && Requested==EQinSignal::One){Bit=true;return true;}
    return false;
}
void UQinSignalComponent::PauseSignal(bool Pause)
{
    bPaused=Pause;
    if(IsValid(Mesh))
        if(auto* Node=Mesh->GetSingleNodeInstance()) Node->SetPlaying(!Pause);
}
