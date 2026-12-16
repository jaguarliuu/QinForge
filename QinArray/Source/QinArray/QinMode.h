#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "ConsoleKeys.h"
#include "Computer/Experiment.h"
#include "Computer/Orbit.h"
#include "Computer/Banner.h"
#include "Computer/Hands.h"
#include "Computer/Edict.h"
#include "Serialization/Archive.h"
#include "QinMode.generated.h"

class UQinSignalComponent;
class UAudioComponent;
class USoundWave;
enum class EBeat : uint8 { Court,Film,Order,Cloth,Stone,Tap,Seal,Wind,Alert,Second,Third,Count };
class UTexture2D;
class UMaterialInstanceDynamic;
class ACameraActor;
class AStaticMeshActor;
class UDirectionalLightComponent;
class USkyLightComponent;
class UExponentialHeightFogComponent;
class AQinOverlay;
class UInstancedStaticMeshComponent;

struct FQinPose
{
    FVector Position;
    FRotator Aim;
    float Field;
    FQinPose():Position(FVector::ZeroVector),Aim(FRotator::ZeroRotator),Field(64){}
    FQinPose(FVector Meters,FRotator Angle,float Deg)
        :Position(Meters*100.),Aim(Angle),Field(Deg){}
    FQinPose(FVector Meters,FVector Target,float Deg)
        :Position(Meters*100.),Aim((Target-Meters).Rotation()),Field(Deg){}
};

struct FQinMemory
{
    TUniquePtr<qin::Machine> Machine;
    qin::Dispatch Relay;
    FQinPose Pose;
    qin::sky::Record Sky;
    double EpochAt=-1.;
    double Time=0.,Accumulator=0.,Age=0.,Launch=0.;
    int Gate=0,Collected=0;
    bool A=false,B=false,Auto=false,Quiet=false,Swap=false,Sent=false;
    float Order=0;
};
UCLASS()
class QINARRAY_API AQinMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AQinMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    friend class AQinOverlay;
    friend class SQinStudy;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    UPROPERTY() TObjectPtr<ACameraActor> Lens;
    UPROPERTY() TArray<TObjectPtr<AStaticMeshActor>> Orbits;
    void MoveSky();
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Skydome;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Ridge;
    UPROPERTY() TObjectPtr<UDirectionalLightComponent> Sunset;
    UPROPERTY() TObjectPtr<USkyLightComponent> Skylight;
    UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Mist;
    UPROPERTY() TArray<TObjectPtr<UDirectionalLightComponent>> Companions;
    bool bTransit=false;
    double EpochAt=-1.;
    int32 Zodiac=0;
    FVector Spheres[3]{};
    struct FSunset {
        FRotator Rotation;
        FLinearColor Sun,Fog,Scatter,Ambient;
        float Key=28.f,Fill=2.4f;
    } Original;
    void Celestial();
    void ProjectSky();
    void SkyCamera(int32 Slot);
    UPROPERTY() TArray<TObjectPtr<AStaticMeshActor>> Tallies;
    struct FDial {double Motion=0.,Amount=0.,From=0.;int Mode=-1;};
    FDial DialPose[8];
    void TurnDials();
    int32 ReadDials()const;
    UPROPERTY() TObjectPtr<APlayerController> Driver;
    UPROPERTY() TObjectPtr<UTexture2D> Atlas;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> LiveMaterials;
    UPROPERTY() TArray<TObjectPtr<UQinSignalComponent>> Speakers;
    UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Regiments;
    FVector Sight=FVector::UpVector;
    FVector Anchor=FVector(-1.e8);
    void MakeRanks();
    void TrackRanks();
    float Order=0,LastOrder=0,LastWind=0;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> WindMaterials;
    TUniquePtr<qin::Machine> Unit;
    TArray<FColor> Pixels;
    TArray<int32> Stale;
    FString Storage,Run;
    TArray<int32> Plates;
    int32 Frame=0,Angle=1,PlateIndex=0,Warm=90;
    double Now=0.,Accumulator=0.;
    float Sweep=10000.f,PriorSweep=10000.f;
    bool Swap=false,bFirst=true,bRecord=false,bControl=false,bAuto=true,bQuiet=false;
    FQinPose Pose;
    int32 Left=13,Right=29;
    qin::Op Command=qin::Op::ADDI;
    qin::Dispatch Relay,PausedRelay;
    qin::Experiment Probe;
    qin::Banner Flags;
    int32 FlagAngle=0,FlagSpeed=3;
    double FlagAge=0.;
    void FlagCamera(int32 Which);
    bool Rules()const{return Page==0&&Flags.mode==qin::Banner::Rule;}
    void NextRuleRow();
    void BannerTest(int32 f);
    struct FMeasure {
        enum Sample {Gate,Panel,Row,North,Dial,Ground,Check};
        int frame=0,at=0,kind=Gate;
        int bit=-1,group=-1,gate=-1,a=-1,b=-1,y=-1;
        int lift[6]={-1,-1,-1,-1,-1,-1};
        int row=-1,value=-1;
    };
    int32 MeasuredFlip=0,MeasuredRef=-1;
    struct FHands {
        enum Progress {Inactive,Working,Call,Passing,Bronze,Painting,Finish,Stopped};
        Progress phase=Inactive;
        qin::Hands station;
        qin::Banner board;
        int tier=0,seat=0,rate=1,flips=0,reads=0,drawn=0,expected=-1,decoded=-1,dial=-1;
        double age=0.,steady=0.,during=0.,began=0.;
        TArray<FMeasure> journal;
        FString saved,notice;
        bool paused=false,step=false,locked=false,stowed=true;
        bool active()const{return phase!=Inactive;}
        bool finished()const{return phase==Finish||phase==Stopped;}
        int pending()const{return phase==Working?station.bit+int(station.y[station.result()]>=0):8;}
        int count()const{return station.count();}
        bool fault(int bit)const{return bit>=0&&bit<8&&(flips&(1<<bit))!=0;}
    } Rig;
    UPROPERTY() TArray<TObjectPtr<UQinSignalComponent>> Readers;
    void StartHands();
    void EndHands();
    void DriveHands(float Delta);
    void HandsCommand(EQinCmd Cmd,int32 Value);
    FMeasure& AddReading(int kind,int value=-1,int row=-1);
    void ExportReadings();
    FVector HandsCenter(int group)const;
    void HandsView(bool cut);
    void HandsPause(bool hold);
    void HandsTest(int32 f);
    int32 HandTestPhase=0,HandCheckpoint=-1,HandAttempt=0;
    bool HandShown=false;
    void StoreHandResult();
    UQinSignalComponent* SpawnBearer(const FVector& Position);
    bool bPausedAuto=false,bProbing=false;
    void Survey(bool Start);
    void NextRank();
    void ReserveLine(bool Retain);
    qin::Program Listing;
    qin::sky::Record Sky;
    bool bTwin=false,bEpoch=false;
    int32 Orbital=0,OrbitSpeed=4;
    bool IsSky()const{return Program==6&&!Unit->direct;}
    bool Waiting()const{return IsSky()&&(Sky.limit||Sky.desync);}
    int32 Page=1,Speed=2,Operator=0,Program=0,InspectCell=240,Gallery=0,Gate=2,Editing=-1;
    int32 Collected=0,TruthMask=0,TruthOutputs=0;
    bool bMenu=false,bExit=false,bShowUI=false,bMusic=true,bTruth=false,bSentGate=false;
    bool bMovie=false,bHold=false,bMoved=false,bFocus=false,bAutoCapture=false;
    bool bFirstAct=true,bProfile=false,bReady=false,bWalk=false,bTrial=false;
    double GateHold=0.,RelayAge=0.,TipLife=0.,MovieTime=0.,LaunchTime=-8.,FlightSpeed=60.;
    int32 Failures=0,Checks=0,PerfLength=800;
    int32 SeenOnPlate=0;
    double LastStamp=0.,SavedTime=0.,BuildTime=0.,Cost=0.;
    FString Report;
    TArray<double> Timing;
    void Exercise();
    void Profile();
    void Check(bool OK,const FString& Test);
    void SaveReport(const FString& Extension);
    TSharedPtr<class SQinStudy> Study;
    FString ActiveText,DraftText,PreviousText,CurrentPage;
    bool HasDraft=false,HasPrevious=false;
    int32 StudyAction=-1;
    void StudyOpen();
    void StudyTick();
    void StudyShutdown();
    void StudyTest(int32 f);
    FString StudyPath()const;
    FString Entry,Tip;
    void OpenView(int32 View);
    void ReadController(float Delta);
    void Apply(EQinCmd Cmd,int32 Value=0);
    void SetMouse(bool Visible);
    void Say(const FString& Text);
    void LoadBench(bool Start);
    bool LoadProgram(int32 Which,bool Start);
    void StepClock(bool Micro=false);
    void Link(float Delta);
    void AuditGate(float Delta);
    void Fly(float Delta);
    int32 SelectedTile=-1;
    int32 PickTile(double X,double Y)const;
    void Locate(int32 Tile);
    void Zoom();
    void MoveGallery(int32 Index);
    enum : int32 { FramesPerSecond=24, FirstLength=1920, SecondLength=1344 };
    int32 MovieLength=FirstLength;
    bool bSecond=false,bRequestSecond=false,bRiver=false,bRequestRiver=false;
    qin::Banner Voyage;
    qin::Edict Edict;
    bool bEdictTest=false;
    void EdictTest();
    void BeginEdict(int OpIndex,int A,int B,bool Flip=false);
    FString EdictLine(bool WithResult=false)const;
    void River(double t,double before);
    void RiverCamera(double t);
    double TransitPhase=0.;
    uint64 EpochCount=0;
    void EpochFilm(double t,double before);
    void EpochCamera(double t);
    TUniquePtr<FQinMemory> Memory;
    TUniquePtr<FArchive> Writer;
    FDelegateHandle CaptureHandle;
    TArray<int32> Stills;
    int32 StartAt=0,EndAt=MovieLength-1,FilmFrame=-1,CutIndex=-1,GateTests=0,Written=0;
    int32 RawWidth=0,RawHeight=0,Subsamples=1,Index=0,Preroll=0,Before=0;
    bool bRaw=false,bFilmInfo=true,bInReel=false;
    bool bSentA=false,bSentB=false,bShotDesk=false;
    void CaptureConfig(const TCHAR* Args);
    void FilmOutput();
    void FilmPixels(int32 Width,int32 Height,const TArray<FColor>& Colors);
    void SetFocus(float Meters,float Aperture=2.6f);
    void Compose(double t);
    void Overture(double t);
    void ShowFilm(bool On,bool Second=false,bool Third=false);
    void Direct(float Delta);
    UPROPERTY() TArray<TObjectPtr<USoundWave>> Tracks;
    UPROPERTY() TObjectPtr<UAudioComponent> Score;
    UPROPERTY() TObjectPtr<UAudioComponent> Room;
    TArray<TWeakObjectPtr<UAudioComponent>> Sfx;
    double LastBeat[int(EBeat::Count)]={};
    double MixTime=-1.,MinLag=0.,MaxLag=0.;
    int MixCallbacks=0;
    bool bListen=false,bMixer=false;
    void Sound(bool Enabled);
    void StartSound();
    void ReadSound(const UAudioComponent* Player,const USoundWave* Wave,float Percent);
    void Beat(EBeat Which,float Gain=1.f,float Pitch=1.f);
    void Air();
    void TestSound();
#if !UE_BUILD_SHIPPING
    void RecordWitness();
#endif
    void ChangeGate();
    bool HasAddress()const{return Page==4&&!Unit->direct;}
    bool Single()const{return Operator>=6;}
    int PreviewY()const{return Unit->adder.bits>0 ? Unit->adder.y : 0;}
    bool GateA=true,GateB=false,GateY=false,GateReady=false;
    void InitField();
    void UploadField();
    void BindState(UMaterialInstanceDynamic* Mat);
    void Muster();
    void Demonstrate();
    void SetPose(const FQinPose& View,bool Cut=false);
    void Select(int32 Shot);
    void Play(float Delta);
    void Verify();
    void Take(const FString& Name);
};
