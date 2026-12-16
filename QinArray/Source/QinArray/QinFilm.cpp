#include "QinMode.h"
#include "QinSignalComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/GameViewportClient.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

void AQinMode::CaptureConfig(const TCHAR* Args)
{
    bAutoCapture=FParse::Param(Args,TEXT("QinMovie"));
    bInReel=FParse::Param(Args,TEXT("QinPlay"));
    bRequestSecond=FParse::Param(Args,TEXT("QinStars"));
    bRequestRiver=!bRequestSecond&&FParse::Param(Args,TEXT("QinRiver"));
    MovieLength=bRequestSecond?SecondLength:FirstLength;
    EndAt=MovieLength-1;
    bFilmInfo=!FParse::Param(Args,TEXT("QinNoText"));
    if(!bAutoCapture)return;
    bRaw=FParse::Param(Args,TEXT("QinRaw"));
    FParse::Value(Args,TEXT("QinStart="),StartAt);
    FParse::Value(Args,TEXT("QinEnd="),EndAt);
    FParse::Value(Args,TEXT("QinSS="),Subsamples);
    Subsamples=FMath::Clamp(Subsamples,1,4);
    StartAt=FMath::Clamp(StartAt,0,MovieLength-1);
    EndAt=FMath::Clamp(EndAt,StartAt,MovieLength-1);
    Warm=FMath::Max(24,Warm);
    FString line;
    if(FParse::Value(Args,TEXT("QinStills="),line)){
        TArray<FString> labels;
        line.ParseIntoArray(labels,TEXT("+"));
        for(auto& key:labels)Stills.AddUnique(FCString::Atoi(*key));
        if(!Stills.IsEmpty())bRaw=false;
    }
    if(bRaw){
        FString target=FPaths::ConvertRelativePathToFull(Storage/TEXT("Frames")/(Run+TEXT(".bgra")));
        auto& fs=IFileManager::Get();
        fs.MakeDirectory(*FPaths::GetPath(target),true);
        if(!fs.FileExists(*target))Writer.Reset(fs.CreateFileWriter(*target));
        if(!Writer){
            UE_LOG(LogTemp,Error,TEXT("QIN_CAPTURE output exists or not writable %s"),*target);
            FPlatformMisc::RequestExit(false);return;
        }
        CaptureHandle=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&AQinMode::FilmPixels);
    }
    UE_LOG(LogTemp,Display,TEXT("QIN_CAPTURE start=%d end=%d sub=%d raw=%d"),StartAt,EndAt,Subsamples,bRaw);
}
void AQinMode::FilmPixels(int32 Width,int32 Height,const TArray<FColor>& Colors)
{
    if(!Writer)return;
    if(!Written){RawWidth=Width;RawHeight=Height;}
    if(Width!=RawWidth||Height!=RawHeight||Width*Height!=Colors.Num()||Index!=StartAt*Subsamples+Written){
        UE_LOG(LogTemp,Error,TEXT("QIN_CAPTURE non-sequential image %d %d %d"),Index,Written,Colors.Num());
        FPlatformMisc::RequestExit(false);return;
    }
    Writer->Serialize((void*)Colors.GetData(),int64(Colors.Num())*sizeof(FColor));
    if(Writer->IsError()){
        UE_LOG(LogTemp,Error,TEXT("QIN_CAPTURE cannot write frame %d"),Index);
        FPlatformMisc::RequestExit(false);return;
    }
    ++Written;
    if(Written%96==0||Written==1)UE_LOG(LogTemp,Display,TEXT("QIN_RENDER %d @%dx%d"),Written,Width,Height);
}
void AQinMode::FilmOutput()
{
    if(Frame<Warm||Preroll>0)return;
    const int stop=(EndAt+1)*Subsamples;
    if(Index>=stop){
        if(Index==stop+2){
            if(Writer){
                UGameViewportClient::OnScreenshotCaptured().Remove(CaptureHandle);
                if(!Writer->Close()||Written!=(EndAt-StartAt+1)*Subsamples)
                    UE_LOG(LogTemp,Error,TEXT("QIN_CAPTURE incomplete"));
                Writer.Reset();
            }
            UE_LOG(LogTemp,Display,TEXT("QIN_COMPLETE checks=%d result=%d received=%d serial=%d faults=%d saved=%d dial=%d"),
                GateTests,Unit->out,Relay.last,Relay.arrived,Relay.faults,Written,ReadDials());
            const bool allPassed=bSecond?
                (GateTests==31&&Unit->issued==28&&Unit->out==135&&Relay.last==135&&Relay.arrived==28&&Sky.limit&&!Sky.desync&&!Relay.faults&&ReadDials()==135):
                Edict.active?(GateTests==127&&Edict.matches(*Unit)&&Unit->out==Unit->adder.y&&Relay.last==Unit->out&&
                    Relay.arrived==1&&!Relay.faults&&ReadDials()==Relay.last):
                bRiver?(GateTests==127&&Unit->out==42&&Relay.last==42&&Relay.arrived==1&&!Relay.faults&&ReadDials()==42):
                (GateTests==7&&Unit->out==42&&Relay.last==42&&Relay.arrived==3&&!Relay.faults&&ReadDials()==42);
            if(EndAt==MovieLength-1&&!allPassed)
                UE_LOG(LogTemp,Error,TEXT("QIN_CAPTURE arithmetic audit failed"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if(Index<StartAt*Subsamples)return;
    if(bRaw)FScreenshotRequest::RequestScreenshot(false);
    else if(Index%Subsamples==0&&(Stills.IsEmpty()||Stills.Contains(FilmFrame))){
        Take(FString::Printf(TEXT("%s_%04d"),*Run,FilmFrame));++Written;
    }
}
void AQinMode::ShowFilm(bool On,bool Second,bool Third)
{
    if(bMovie==On)return;
    bMovie=On;bHold=false;bMoved=false;
    SetMouse(!On&&!bQuiet);
    for(UQinSignalComponent* s:Speakers)s->PauseSignal(false);
    if(On){
        bSecond=Second;bRiver=Third;MovieLength=bSecond?SecondLength:FirstLength;
        Memory=MakeUnique<FQinMemory>();
        Memory->Sky=MoveTemp(Sky);Sky.clear();
        Memory->EpochAt=EpochAt;TransitPhase=1.;EpochCount=0;
        Memory->Machine=MoveTemp(Unit);
        Memory->Relay=MoveTemp(Relay);
        Memory->Pose=Pose;
        Memory->Time=Now;
        Memory->Age=RelayAge;
        Memory->Accumulator=Accumulator;
        Memory->Launch=LaunchTime;
        Memory->Gate=Gate;
        Memory->Sent=bSentGate;Memory->Collected=Collected;
        Memory->A=GateA;Memory->B=GateB;
        Memory->Auto=bAuto;Memory->Quiet=bQuiet;Memory->Swap=Swap;
        Memory->Order=Order;
        Unit=MakeUnique<qin::Machine>();
        if(bSecond){
            const auto stars=qin::assemble(qin::sky::source(0,false));
            Unit->reboot(stars.data,stars.table);
            Sky.begin(*Unit,0,true);
        }else if(bRiver){
            Voyage=qin::Banner{};
            if(Edict.active)Unit->bench(qview::Choices[Edict.op],qin::Byte(Edict.left&254),Edict.right);
            else Unit->bench(qin::Op::ADDI,12,29);
        }else Unit->bench(qin::Op::ADDI,13,29);
        Relay=qin::Dispatch{};RelayAge=0.;Accumulator=0.;
        Gate=2;GateA=!bSecond&&!bRiver;GateB=false;ChangeGate();
        if(Edict.active)GateA=Edict.firstPin();
        Swap=false;bAuto=false;bSentA=false;bSentB=false;bShotDesk=false;
        Index=0;CutIndex=-1;FilmFrame=-1;GateTests=0;
        Order=0;TipLife=0.;Sweep=-310.f;MovieTime=0.;Now=16.;
        if(bSecond){Sweep=10000.f;EpochCamera(0.);}else if(bRiver)RiverCamera(0.);else Compose(0.);
    }else if(Memory){
        if(Edict.active){
            if(MovieTime>=74.81){
                if(GateTests==127&&Edict.matches(*Unit)&&Relay.last==Unit->out&&ReadDials()==Unit->out)
                    Say(FString::Printf(TEXT("回令    %s    ·    进位 %d    ·    五十排已核对    /    已恢复原阵"),*EdictLine(true),int(Unit->carry)));
                else Say(TEXT("回令未通过交叉核对    /    已恢复原阵"));
            }
            bFilmInfo=Edict.priorCaption;
            Edict={};
        }
        bSecond=false;bRiver=false;Sky=MoveTemp(Memory->Sky);EpochAt=Memory->EpochAt;
        Unit=MoveTemp(Memory->Machine);Relay=MoveTemp(Memory->Relay);
        Now=Memory->Time;RelayAge=Memory->Age;
        Accumulator=Memory->Accumulator;LaunchTime=Memory->Launch;
        Gate=Memory->Gate;GateA=Memory->A;GateB=Memory->B;
        bSentGate=Memory->Sent;Collected=Memory->Collected;
        bAuto=Memory->Auto;bQuiet=Memory->Quiet;Swap=Memory->Swap;
        Order=Memory->Order;
        GateReady=false;MovieTime=0.;Sweep=10000.f;
        for(int i=0;i<qin::Units;++i)Unit->field.mark(i);
        SetPose(Memory->Pose,true);
        SetFocus(0.);
        Memory.Reset();
    }
    LastOrder=Order;LastWind=float(Now);
    Stale.Reset();bFirst=true;
    Air();
    UE_LOG(LogTemp,Display,TEXT("QIN_FILM playing=%d"),On);
}
void AQinMode::SetFocus(float Meters,float Aperture)
{
    auto& pp=Lens->GetCameraComponent()->PostProcessSettings;
    pp.bOverride_DepthOfFieldFocalDistance=true;
    pp.DepthOfFieldFocalDistance=Meters*100.f;
    pp.bOverride_DepthOfFieldFstop=true;pp.DepthOfFieldFstop=Aperture;
    pp.bOverride_DepthOfFieldMinFstop=true;pp.DepthOfFieldMinFstop=1.f;
    pp.bOverride_DepthOfFieldSensorWidth=true;pp.DepthOfFieldSensorWidth=36.f;
    pp.bOverride_DepthOfFieldBladeCount=true;pp.DepthOfFieldBladeCount=9;
}
void AQinMode::Direct(float Delta)
{
    if(bHold)return;
    const double previous=MovieTime;
    if(bAutoCapture){
        if(Preroll>0){--Preroll;++Before;}
        Index=Frame-Warm-Before;
        FilmFrame=FMath::Clamp(Index/Subsamples,0,MovieLength-1);
        MovieTime=FMath::Clamp(double(Index)/(FramesPerSecond*Subsamples),0.,double(MovieLength)/double(FramesPerSecond)-.001);
    }else{
        // The mixer remains the time reference after a long interactive stall.
        MovieTime+=FMath::Min(double(Delta),.12);
        if(MixTime>0.&&bMusic&&MovieTime>.25&&FMath::Abs(MovieTime-MixTime)>.125)
            MovieTime+=FMath::Clamp((MixTime-MovieTime)*.48,-.6*double(Delta),.085);
        FilmFrame=int(MovieTime*double(FramesPerSecond));
        if(FilmFrame>=MovieLength){ShowFilm(false);return;}
    }
    const double t=MovieTime;
    Now=16.+t;
    if(bSecond){EpochFilm(t,previous);return;}
    if(bRiver){River(t,previous);return;}
    const auto Ease=[t](double a,double b){return FMath::SmoothStep(a,b,t);};
    Order=float(.32*Ease(19.3,21.63)*(1.-Ease(24.8,27.4))+Ease(41.75,44.38)*(1.-.17*Ease(72.5,77.1)));
    Sweep=float(FMath::Clamp((t-23.53)*25.+324.*FMath::Square(FMath::Max(0.,t-25.07)),-280.,9250.));
    auto Mark=[&](double when,int mask,bool high){
        if(previous<when&&t>=when){
            const bool ok=GateReady&&GateY==high;
            if(ok)GateTests|=mask;
            UE_LOG(LogTemp,Display,TEXT("QIN_FILM_FLAG time=%.3f %s %d %d read=%d steady=%d"),t,qview::Gates[Gate],GateA,GateB,GateY,GateReady);
        }
    };
    Mark(32.,1,true);
    Mark(36.9,2,false);
    Mark(40.5,4,true);
    Gate= t<37.6?2:0;GateA=true;GateB=t>=34.;
    if(t>=45.&&!bSentA){bSentA=true;Relay.transmit(Unit->field.read(240));}
    if(t>=47.9&&!bSentB){bSentB=true;Relay.transmit(Unit->field.read(241));}
    const int wanted=t<52.?0:FMath::Clamp(1+int((t-52.)/.94),0,9);
    while(!Unit->ended()&&Unit->ticks<uint64(wanted)){
        Unit->step();
        UE_LOG(LogTemp,Display,TEXT("QIN_FILM_BIT t=%.3f bits=%d y=%d carry=%d"),t,Unit->adder.bits,Unit->adder.y,Unit->adder.c);
        if(Unit->ended())Relay.transmit(Unit->out);
    }
    bShotDesk=t>=49.95&&t<60.9;
    Relay.display(Unit->field,bShotDesk,13,29,PreviewY());
    RelayAge+=t-previous;
    while(RelayAge>=.27){
        Relay.shift(Unit->field);RelayAge-=.27;
    }
    Compose(t);
}


void AQinMode::Compose(double t)
{
#if !UE_BUILD_SHIPPING
    static const bool bTrailer=FParse::Param(FCommandLine::Get(),TEXT("QinOverture"));
    if(bAutoCapture&&bTrailer){Overture(t);return;}
#endif
    // A 24 Hz master, sampled continuously by the player. All targets below are in metres.
    const double cuts[]={0.,6.5,12.,18.,23.,28.,33.,41.,46.5,50.5,60.5,66.5,71.,74.875,80.};
    int track=0;
    while(track<13&&t>=cuts[track+1])++track;
    bool cut=CutIndex!=track;
    CutIndex=track;
    double u=FMath::Clamp((t-cuts[track])/(cuts[track+1]-cuts[track]),0.,1.);
    double k=FMath::Lerp(u,u*u*(3.-2.*u),.58);
    auto v=[k](FVector a,FVector b){return FMath::Lerp(a,b,k);};
    auto f=[k](double a,double b){return float(FMath::Lerp(a,b,k));};
    auto look=[&](FVector p, FVector subject,float angle,float focus=0.f,float stop=2.6f){
        SetPose(FQinPose(p,subject,angle),cut);
        SetFocus(focus<0.f?(subject-p).Size():focus,stop);
    };
    auto head=[&](FVector p,double pitch,double yaw,float angle,float focus=0.f,float stop=2.6f){
        SetPose(FQinPose(p,FRotator(pitch,yaw,0),angle),cut);
        SetFocus(focus,stop);
    };
    switch(track){
    case 0:
        // The actual sun first seen through a moving instrument.
        look(v({-146.495,-9.719,109.91},{-148.177,-9.522,110.57}),
            v({-143.705,-7.794,110.423},{-143.72,-7.61,110.286}),
            f(42,54),f(2.95,4.71),1.64f);break;
    case 1:
        look(v({171.,251.,23.},{159.,127.,63.}),v({-115.,-13.,48.},{-142.,-5.,71.}),f(68,60));break;
    case 2:
        look(v({-177.,-1.18,109.43},{-154.11,.81,110.31}),
            v({-128.5,.47,109.47},{-128.62,-.52,109.21}),f(46,49));break;
    case 3:
        look(v({-130.89,-2.51,109.55},{-130.946,-1.837,109.638}),
            v({-129.03,-1.306,109.744},{-129.01,-.91,109.58}),
            f(42.,51.),f(2.22,2.17),2.08f);break;
    case 4:
        look(v({-5.72,-18.36,1.17},{-5.18,-6.26,1.99}),
            v({12.,-6.57,1.52},{13.21,11.09,1.89}),f(52,55),f(12.,15.),2.85f);break;
    case 5:
        look(v({-17.58,1.31,1.27},{-17.43,2.91,1.53}),
            v({-12.34,2.71,1.69},{-12.46,2.98,1.866}),f(46,39),-1.f,1.86f);break;
    case 6:
        look(v({-20.964,-.89,1.417},{-20.24,-.41,1.535}),
            v({-11.2,.16,1.485},{-11.2,.105,1.406}),f(54,55));break;
    case 7:
        head(v({-134.99,.834,109.522},{-133.71,.051,109.736}),
            f(-7.28,-9.66),f(.45,4.45),f(63.,69.));break;
    case 8:
        // The optical rows advance one 120 m pitch each 270 ms.
        head({(t-45.)*(120./.27)-291.,f(-568.,-224.),f(66.,168.)},f(-15.,-33.),f(29.,14.),f(65.,72.));break;
    case 9:
        head({782.,0.,894.},-89.99,0.,68);break;
    case 10:
        {
            double focus=(t-59.52)*(120./.27)+12.;
            double z=f(302.,955.),yaw=f(38.,14.),pitch=f(32.,55.);
            double distance=z/FMath::Tan(FMath::DegreesToRadians(pitch));
            head({focus-distance*FMath::Cos(FMath::DegreesToRadians(yaw)),f(-1120.,-342.),z},-pitch,yaw,f(65.,70.));
            break;
        }
    case 11:
        look(v({-486.,-2744.,2743.},{-1292.,-2316.,2212.}),
            v({2871.,-221.,0.},{2548.,63.,90.}),f(78.,75.));break;
    case 12:
        look(v({-54.74,7.43,61.34},{-68.1,-1.87,63.32}),
            v({-93.48,-.092,54.9},{-93.1,-.063,54.24}),f(53.5,59.1));break;
    case 13:
        look(v({-133.891,.11,109.661},{-139.221,-.607,110.44}),
            v({-128.94,.343,108.839},{-128.76,1.282,109.06}),f(68.,56.));break;
    }
    if(cut&&bAutoCapture&&track>0)Preroll=12;
    if(cut)UE_LOG(LogTemp,Display,TEXT("QIN_CUT %02d frame=%d t=%.4f"),track,FilmFrame,t);
}
