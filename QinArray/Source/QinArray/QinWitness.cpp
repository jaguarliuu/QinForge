#include "QinMode.h"
#if !UE_BUILD_SHIPPING
#include "AudioMixerBlueprintLibrary.h"
#include "Engine/GameViewportClient.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

// A matched pair of off-screen recordings of the actual Hands page. The
// director sends panel commands. It never writes a reading, register or pose.
// Run each take in a fresh process. The two runs differ by one Invert command.
void AQinMode::RecordWitness()
{
    auto fail=[](const TCHAR* message){
        UE_LOG(LogTemp,Error,TEXT("QIN_WITNESS_FAIL %s"),message);
        FPlatformMisc::RequestExit(false);
    };
    if(Frame==1){
        if(bProfile||bTrial||bRecord||bAutoCapture||bListen||bInReel||!bMixer||Warm<90||
           !FParse::Param(FCommandLine::Get(),TEXT("DeterministicAudio"))||
           !FParse::Param(FCommandLine::Get(),TEXT("RenderOffscreen"))){
            fail(TEXT("use standalone audio, offscreen, warm>=90"));return;
        }
        FApp::SetFixedDeltaTime(1./30.);
        FApp::SetUseFixedTimeStep(true);
        const FString target=FPaths::ConvertRelativePathToFull(Storage/TEXT("Frames")/(Run+TEXT(".bgra")));
        auto& fs=IFileManager::Get();
        fs.MakeDirectory(*FPaths::GetPath(target),true);
        fs.MakeDirectory(*(Storage/TEXT("Measurements")),true);
        if(!fs.FileExists(*target))Writer.Reset(fs.CreateFileWriter(*target,FILEWRITE_NoReplaceExisting));
        if(!Writer){fail(TEXT("use a fresh record directory"));return;}
        CaptureHandle=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&AQinMode::FilmPixels);
    }
    using K=EQinCmd;
    const bool invert=FParse::Param(FCommandLine::Get(),TEXT("QinReverse"));
    const int32 n=Frame-Warm;
    if(n==-78){OpenView(3);LoadBench(false);}
    if(n==-30)UAudioMixerBlueprintLibrary::StartRecordingOutput(this,90.f);
    if(n<0)return;
    if(n==60){
        Apply(K::Hands);
        Apply(K::Faster,-1);
        UE_LOG(LogTemp,Display,TEXT("QIN_WITNESS start %d 13+29"),n);
    }
    if(n==72&&invert){
        Apply(K::Invert,0);
        UE_LOG(LogTemp,Display,TEXT("QIN_WITNESS invert %d"),n);
    }
    if(n>=60&&!Rig.active()){fail(TEXT("missing crew"));return;}
    if(Rig.phase==FHands::Stopped||n>2220){fail(TEXT("missing measurement"));return;}
    if(Rig.phase==FHands::Working){
        if(Rig.station.bit==0&&Rig.tier==1){
            if(Rig.seat!=3){
                Apply(K::Seat,3);
                UE_LOG(LogTemp,Display,TEXT("QIN_WITNESS sum %d"),n);
            }
            if(Rig.locked&&Rig.journal.Num()==4){
                int elapsed=Frame-Rig.journal.Last().frame;
                if(!elapsed||elapsed==36)Apply(K::Pause);
            }
        }else if(Rig.seat)Apply(K::Seat,0);
        if(Rig.station.bit>=1&&Rig.rate<2)Apply(K::Faster,1);
    }
    if(Rig.phase==FHands::Finish){
        const int32 t=Frame-Rig.journal.Last().frame;
        if(!t){
            const int32 wanted=42+int(invert);
            if(Rig.expected!=42||Rig.flips!=int(invert)||Rig.decoded!=wanted||Rig.dial!=wanted||
               Relay.last!=wanted||Unit->out!=wanted||Relay.faults||Rig.reads!=40||Rig.journal.Num()!=95){
                fail(TEXT("end-to-end mismatch"));return;
            }
            UE_LOG(LogTemp,Display,TEXT("QIN_WITNESS finish %d"),n);
        }
        if(t>=120){
            if(t==120){
                UGameViewportClient::OnScreenshotCaptured().Remove(CaptureHandle);
                if(!Writer||!Writer->Close()||Written!=n){fail(TEXT("frame count"));return;}
                Writer.Reset();
                ExportReadings();
                if(Rig.saved.IsEmpty()){fail(TEXT("missing record"));return;}
                UE_LOG(LogTemp,Display,TEXT("QIN_WITNESS recorded frames=%d warm=%d value=%d mask=%d events=%d"),
                    Written,Warm,Rig.decoded,Rig.flips,Rig.journal.Num());
            }
            if(t==150)UAudioMixerBlueprintLibrary::StopRecordingOutputToAnyPath(this,
                EAudioRecordingExportType::WavFile,Run,Storage/TEXT("Measurements"));
            if(t>=210)FPlatformMisc::RequestExit(false);
            return;
        }
    }
    Index=n;
    FScreenshotRequest::RequestScreenshot(false);
}
#endif
