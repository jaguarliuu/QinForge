#include "QinMode.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"

void AQinMode::StartSound()
{
    const TCHAR* Args=FCommandLine::Get();
    bListen=FParse::Param(Args,TEXT("QinListen"));
    bMusic=!FParse::Param(Args,TEXT("QinMute"));
    if(bAutoCapture||bRecord||FParse::Param(Args,TEXT("nosound")))return;
    const TCHAR* keys[]={TEXT("Court"),TEXT("Tianshu"),TEXT("Order"),TEXT("Cloth"),TEXT("Stone"),
        TEXT("Tap"),TEXT("Seal"),TEXT("Wind"),TEXT("Alert"),TEXT("Epoch"),TEXT("River")};
    static_assert(UE_ARRAY_COUNT(keys)==int(EBeat::Count));
    for(const auto* key:keys){
        FString name=FString::Printf(TEXT("/Game/Qin/Audio/SW_%s.SW_%s"),key,key);
        auto* wave=LoadObject<USoundWave>(nullptr,*name);
        if(!wave){UE_LOG(LogTemp,Error,TEXT("QIN_MISSING %s"),*name);return;}
        Tracks.Add(wave);
    }
    Room=UGameplayStatics::CreateSound2D(this,Tracks[int(EBeat::Court)],.61f,1.f,0.f,nullptr,false,false);
    Score=UGameplayStatics::CreateSound2D(this,Tracks[int(EBeat::Film)],.94f,1.f,0.f,nullptr,false,false);
    if(!Room||!Score)return;
    Score->OnAudioPlaybackPercentNative.AddUObject(this,&AQinMode::ReadSound);
    bMixer=true;
    Air();
    if(!bInReel)Beat(EBeat::Order,.49f);
    UE_LOG(LogTemp,Display,TEXT("QIN_SOUND_READY score=%.3f s loop=%d cues=%d"),
        Tracks[int(EBeat::Film)]->Duration,Tracks[0]->bLooping,Tracks.Num());
}
void AQinMode::Sound(bool Enabled)
{
    if(bMusic==Enabled)return;
    bMusic=Enabled;Air();
    if(bMusic&&!bMovie)Beat(EBeat::Stone,.21f,1.14f);
}
void AQinMode::ReadSound(const UAudioComponent* Player,const USoundWave* Wave,float Percent)
{
    if(!bMovie||bHold||!bMusic||Player!=Score||!Wave||Percent>=.9999f||Percent<=0.f)return;
    const double clock=double(Percent)*Wave->Duration;
    if(clock<MovieTime-3.||clock>MovieTime+3.)return;
    MixTime=clock;++MixCallbacks;
    if(bListen&&MovieTime>1.&&MovieTime<MovieLength/double(FramesPerSecond)-1.){
        double d=MixTime-MovieTime;
        MaxLag=FMath::Max(MaxLag,d);
        MinLag=FMath::Min(MinLag,d);
    }
}
void AQinMode::Air()
{
    MixTime=-1.;
    if(!bMixer)return;
    for(double& last: LastBeat)last=-1.e6;
    for(auto& ref:Sfx)if(auto* cue=ref.Get())cue->FadeOut(.097f,0.f);
    Sfx.Reset();
    if(!bMusic||bMovie){
        if(Room->IsPlaying())Room->FadeOut(.19f,0.f);
    }else{
        Room->FadeIn(.53f,1.f,FMath::Fmod(float(Now),36.f));
    }
    if(bMusic&&bMovie){
        Score->SetPaused(false);
        Score->SetSound(Tracks[int(bSecond?EBeat::Second:bRiver?EBeat::Third:EBeat::Film)]);
        Score->Play(float(MovieTime));
        if(bHold)Score->SetPaused(true);
    }else{
        Score->SetPaused(false);
        Score->Stop();
    }
}
void AQinMode::Beat(EBeat Which,float Gain,float Pitch)
{
    if(!bMixer||!bMusic||bMovie||Gain<=0.f)return;
    static constexpr double intervals[]={0.,0.,.54,.118,.084,.139,.48,.86,.33,0.,0.};
    static_assert(UE_ARRAY_COUNT(intervals)==int(EBeat::Count));
    int i=int(Which);
    if(Now-LastBeat[i]<intervals[i])return;
    LastBeat[i]=Now;
    Sfx.RemoveAllSwap([](auto& ref){return !ref.IsValid()||!ref->IsPlaying();});
    if(Sfx.Num()>=16)return;
    if(auto* cue=UGameplayStatics::SpawnSound2D(this,Tracks[i],Gain,Pitch))Sfx.Add(cue);
}
void AQinMode::TestSound()
{
    // Used off screen with -DeterministicAudio. Only our own game's master submix is sampled.
    const int length=bRequestSecond?56:80;
    if(Frame==8){
        Report=TEXT("result\tframe\ttest\n");
        Check(bMixer&&Tracks.Num()==11&&Room->IsPlaying(),TEXT("room and eleven resident sounds"));
        if(!bMixer){SaveReport(TEXT(".tsv"));FPlatformMisc::RequestExit(false);return;}
        UAudioMixerBlueprintLibrary::StartRecordingOutput(this,88.f);
    }
    if(Frame==30){
        if(bRequestRiver&&FParse::Param(FCommandLine::Get(),TEXT("QinEdict")))BeginEdict(0,1,0);
        else ShowFilm(true,bRequestSecond,bRequestRiver);
    }
    if(Frame==30+30*15)Apply(EQinCmd::Pause);
    if(Frame==30+30*15+10)Check(bMovie&&bHold&&Score->GetPlayState()==EAudioComponentPlayState::Paused,TEXT("sound follows pause"));
    if(Frame==30+30*15+15)Apply(EQinCmd::Pause);
    if(Frame==30+30*(length+2)){
        Check(!bMovie&&Room->IsPlaying()&&!Score->IsPlaying(),TEXT("full show and return"));
        Check(MixCallbacks>800&&MinLag>-.125&&MaxLag<.125,FString::Printf(TEXT("mixer clock: samples %d, range %.4f to %.4f s"),MixCallbacks,MinLag,MaxLag));
        Check(!bMovie&&!Memory&&Gate==2&&GateTests==(bRequestSecond?31:bRequestRiver?127:7)&&Unit->direct&&Unit->issued==1,TEXT("film poses pass and computation restored"));
        if(!bMovie)Apply(EQinCmd::Run);
    }
    if(Frame==30+30*(length+5)){
        UAudioMixerBlueprintLibrary::StopRecordingOutputToAnyPath(this,EAudioRecordingExportType::WavFile,Run,Storage/TEXT("Measurements"));
        Report+=FString::Printf(TEXT("checks=%d failures=%d\n"),Checks,Failures);SaveReport(TEXT(".tsv"));
        UE_LOG(LogTemp,Display,TEXT("QIN_MIX_DONE %d/%d callbacks=%d drift=%.4f %.4f"),Checks-Failures,Checks,MixCallbacks,MinLag,MaxLag);
    }
    if(Frame>30+30*(length+8))FPlatformMisc::RequestExit(false);
}

