#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "QinSignalComponent.generated.h"

class UBlendSpace1D;
class USkeletalMeshComponent;

UENUM(BlueprintType)
enum class EQinSignal : uint8
{
    Ready UMETA(DisplayName="Ready"),
    Zero  UMETA(DisplayName="0 - Left black flag"),
    One   UMETA(DisplayName="1 - Right ivory flag")
};

/** Attach to an actor carrying SK_SOL_001. The same driver works without the review map or camera. */
UCLASS(ClassGroup=(Qin), meta=(BlueprintSpawnableComponent))
class QINARRAY_API UQinSignalComponent final : public UActorComponent
{
    GENERATED_BODY()
public:
    UQinSignalComponent();

    /** -1 = black, 0 = both lowered, +1 = ivory. Values between keys describe actual arm travel. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Qin")
    TObjectPtr<UBlendSpace1D> Motion;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Qin", meta=(ClampMin="0.1",ClampMax="5"))
    float RaiseSeconds = 0.76f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Qin")
    EQinSignal InitialSignal = EQinSignal::Ready;

    UFUNCTION(BlueprintCallable, Category="Qin")
    void SetSignal(EQinSignal NewSignal);

    UFUNCTION(BlueprintPure, Category="Qin")
    EQinSignal GetRequestedSignal() const {return Requested;}

    UFUNCTION(BlueprintPure, Category="Qin")
    float GetAxis() const {return CurrentAxis;}

    /** During a change no bit is valid. ReadBit returns false for Ready as well. */
    UFUNCTION(BlueprintPure, Category="Qin")
    bool ReadBit(bool& Bit) const;

    UFUNCTION(BlueprintPure, Category="Qin")
    bool IsSettled() const {return bHasMotion && Elapsed >= Duration && HoldTime >= .067f;}

    UFUNCTION(BlueprintCallable, Category="Qin")
    bool ReadRaised(bool& White,double& LeftCm,double& RightCm) const;
    void PauseSignal(bool Pause);

    virtual void TickComponent(float DeltaSeconds,ELevelTick TickType,FActorComponentTickFunction* ThisTickFunction) override;

protected:
    virtual void BeginPlay() override;
private:
    UPROPERTY(Transient)
    TObjectPtr<USkeletalMeshComponent> Mesh;

    EQinSignal Requested = EQinSignal::Ready;
    float CurrentAxis=0, From=0, To=0, Duration=0, Elapsed=0, HoldTime=0;
    bool bHasMotion=false, bPaused=false;
};
