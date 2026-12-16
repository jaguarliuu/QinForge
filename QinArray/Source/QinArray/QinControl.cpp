#include "QinMode.h"
#include "QinOverlay.h"
#include "Computer/Directory.h"
#include "Components/AudioComponent.h"
#include "QinSignalComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "Engine/World.h"

void AQinMode::Say(const FString& Text)
{
    Tip=Text;TipLife=3.6;
    UE_LOG(LogTemp,Display,TEXT("QIN_NOTICE %s"),*Text);
}
void AQinMode::SetMouse(bool Visible)
{
    if(!Driver||bRecord||bProfile||bAutoCapture||bTrial)return;
    if(Visible){
        Driver->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
    }else Driver->SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
    Driver->bShowMouseCursor=Visible;
}
void AQinMode::LoadBench(bool Start)
{
    Sky.clear();bEpoch=false;MeasuredFlip=0;MeasuredRef=-1;
    Command=qview::Choices[Operator];
    Relay.reset(Unit->field);
    Unit->bench(Command,qin::Byte(Left),qin::Byte(Right));
    bAuto=Start;Accumulator=0.;RelayAge=0.;Collected=0;
    if(Start){
        Beat(EBeat::Order,.7f);
        Relay.transmit(Unit->acc);
        LaunchTime=Now;
    }
}
bool AQinMode::LoadProgram(int32 Which,bool Start)
{
    qin::Program Candidate;
    FString Source;
    if(Which==5){
        FString Path=FPaths::ProjectContentDir()/TEXT("Programs/user.qin");
        FParse::Value(FCommandLine::Get(),TEXT("QinProgram="),Path);
        const int64 Size=IFileManager::Get().FileSize(*Path);
        if(Size<0||Size>65536||!FFileHelper::LoadFileToString(Source,*Path)){
            Say(TEXT("无法读取 user.qin，文件需小于 64 KiB"));return false;
        }
        Candidate=qin::assemble(TCHAR_TO_UTF8(*Source));
    }else if(Which==7){
        Source=ActiveText;
        Candidate=qin::assemble(TCHAR_TO_UTF8(*Source));
    }else{
        const auto Code=Which==6?qin::sky::source(Orbital,bTwin):Which==8?qin::Banner::source():qin::sourceOf(static_cast<qin::Demo>(Which));
        Source=UTF8_TO_TCHAR(Code.c_str());
        Candidate=qin::assemble(Code);
    }
    if(!Candidate){
        Say(FString::Printf(TEXT("第 %d 行  /  %s"),Candidate.errorLine,UTF8_TO_TCHAR(Candidate.error.c_str())));
        return false;
    }
    if(Start)Beat(EBeat::Order,.56f,.88f);
    Listing=Candidate;Program=Which;MeasuredFlip=0;MeasuredRef=-1;CurrentPage=Source;
    Relay.reset(Unit->field);Unit->reboot(Listing.data,Listing.table);
    bEpoch=false;
    if(Which==6){Sky.begin(*Unit,Orbital,bTwin);EpochAt=Now;}
    else Sky.clear();
    InspectCell=Which==6?qin::sky::X0:240;bAuto=Start;Accumulator=0.;RelayAge=0.;Collected=0;
    if(Which==5)Say(FString::Printf(TEXT("已装入 user.qin  ·  %d 条指令"),Listing.instructions));
    return true;
}
void AQinMode::StepClock(bool Micro)
{
    if(Unit->ended()||Relay.blocked()||Waiting())return;
    if(Unit->direct&&Unit->ticks==0&&Relay.sent==0){Relay.transmit(Unit->acc);LaunchTime=Now;}
    int Old=Unit->adder.bits;
    if(Unit->direct||Micro)Unit->step();
    else Unit->instruction();
    if(IsSky()){
        if(Sky.observe(*Unit)){
            EpochAt=Now;
            if(bEpoch){bEpoch=false;bAuto=false;Accumulator=0.;}
        }
        if(Waiting()){
            bAuto=bEpoch=false;
            Beat(EBeat::Alert,.27f,.85f);
            UE_LOG(LogTemp,Display,TEXT("QIN_ORBIT epoch=%llu drift=%d boundary=%d desync=%d"),Unit->issued,Sky.back().deviation,Sky.limit,Sky.desync);
        }
    }
    if(Unit->direct&&Old!=Unit->adder.bits){
        const float steps[]={.5f,.75f,.891f,.75f,.668f,.891f,.75f,.375f};
        Beat(EBeat::Tap,Speed>3?.14f:.26f,steps[FMath::Clamp(Old,0,7)]);
        Beat(EBeat::Stone,.22f,Unit->adder.c?1.491f:.87f);
    }else if(!Unit->direct&&(!bAuto||Speed<3)&&(!IsSky()||Page==4)){
        Beat(EBeat::Stone,bAuto?.121f:.23f,1.f+.025f*(Unit->pc%7));
    }
    if(Unit->direct&&Old<4&&Unit->adder.bits>=4&&!Single())Relay.transmit(qin::Byte(Right));
    if(Unit->issued>uint64(Collected)){
        if(Relay.transmit(Unit->out))Collected=int32(Unit->issued);
        if(Unit->direct)LaunchTime=Now;
        else Beat(EBeat::Tap,IsSky()?.142f:.28f,.66f+float(Unit->out%13)/20.f);
    }
    if(Unit->ended()){
        bAuto=false;
        Beat(Unit->phase==qin::Phase::Fault?EBeat::Alert:EBeat::Seal,.38f,.78f);
        if(Unit->phase==qin::Phase::Fault)Say(FString::Printf(TEXT("地址 %02X 的指令无效，处理器停止"),Unit->cur));
        UE_LOG(LogTemp,Display,TEXT("QIN_HALT pc=%02x acc=%d out=%d carry=%d steps=%llu sent=%d"),
            Unit->pc,Unit->acc,Unit->out,Unit->carry,Unit->ticks,Relay.sent);
    }
}
void AQinMode::ChangeGate()
{
    GateReady=false;bSentGate=false;GateHold=0.;
}
void AQinMode::AuditGate(float Delta)
{
    if(!GateReady||Page!=2||bMovie)return;
    if(!bSentGate){
        const int Pair=(GateA?2:0)+(GateB?1:0);
        const bool Expected=qview::Truth(Gate,GateA,GateB);
        if(Expected!=GateY){
            Say(TEXT("旗位复核失败，请重新发令"));bTruth=false;
            UE_LOG(LogTemp,Error,TEXT("QIN_FLAG readback mismatch"));return;
        }
        TruthMask|=1<<Pair;
        TruthOutputs=(TruthOutputs&~(1<<Pair))|(int(GateY)<<Pair);
        bSentGate=true;
        Beat(EBeat::Tap,.32f,GateY?1.123f:.75f);
        Relay.transmit(GateY?1:0);
        UE_LOG(LogTemp,Display,TEXT("QIN_FLAG %s input=%d%d cloth=%d table=%d swap=%d"),qview::Gates[Gate],GateA,GateB,GateY,TruthMask,Swap);
    }
    if(bTruth&&!bMenu&&!bExit){
        GateHold+=Delta;
        if(GateHold>=1.18){
            if(GateA&&(GateB||Gate==4)){
                bTruth=false;Beat(EBeat::Seal,.5f);
                Say(TEXT("全表已验算，旗位读数全部相符"));
            }else{
                if(GateB||Gate==4){GateA=true;GateB=false;}else GateB=true;
                ChangeGate();
            }
        }
    }
}
void AQinMode::Link(float Delta)
{
    if(Rules())return;
    if(Page==7&&!bMovie){
        if(!bProbing)return;
        RelayAge+=Delta;
        const double t=1./qview::Rates[Speed];
        for(int k=0;k<6&&RelayAge>=t&&bProbing;++k){NextRank();RelayAge-=t;}
        return;
    }
    Relay.display(Unit->field,Page==3&&!bMovie,Left,Single()?0:Right,PreviewY());
    RelayAge+=Delta;
    const double Period=bMovie?.103:IsSky()&&Page!=2?.019:Page==0?.038:.085;
    for(int k=0;RelayAge>=Period&&k<8;++k){
        int Done=Relay.arrived;
        Relay.shift(Unit->field);
        RelayAge-=Period;
        if(Relay.arrived>Done){
            UE_LOG(LogTemp,Display,TEXT("QIN_RECEIVE serial=%d value=%d faults=%d"),Relay.arrived,Relay.last,Relay.faults);
            if(Page==1||Page==3||Page==4){
                if(Unit->ended()&&!Relay.busy())Beat(EBeat::Seal,.44f,1.123f);
                else Beat(EBeat::Stone,.146f,.98f);
            }
            if(Relay.faults)UE_LOG(LogTemp,Error,TEXT("QIN_BUS mismatch"));
        }
    }
    if(Page==0)Flags.update(Unit->field,Relay);
}
void AQinMode::MoveGallery(int32 EntryNumber)
{
    Gallery=qview::Wrap(EntryNumber,UE_ARRAY_COUNT(qview::Walk));
    Select(qview::Walk[Gallery].Camera);
}
void AQinMode::OpenView(int32 View)
{
    if(Rig.active())EndHands();
    if(bMovie)ShowFilm(false);
    Editing=-1;bMenu=false;bExit=false;bQuiet=false;bTruth=false;TipLife=0.;
    bMoved=false;SetMouse(true);
    int32 Was=Page;
    if(Frame>0&&Was!=View)Beat(EBeat::Stone,.29f,.82f+.037f*View);
    if(Was==0)Flags.release(Unit->field,Relay);
    Page=FMath::Clamp(View,0,9);
    if(Was!=Page&&IsSky()&&(Page==4||Was==4||Was>=8)){
        Accumulator=0.;if(bEpoch){bAuto=false;bEpoch=false;}
    }
    if(Was==3&&Page!=3)Relay.display(Unit->field,false,0,0,0);
    if(Was==2&&Page!=2)ChangeGate();
    if(Was==7){Probe.mend(Unit->field);bProbing=false;}
    bool Past=Was==2||Was==7,Future=Page==2||Page==7;
    if(Past!=Future)ReserveLine(Future);
    switch(Page){
        case 0:
            FlagCamera(0);Flags.mode=qin::Banner::Numerals;
            Flags.update(Unit->field,Relay,true);break;
        case 1:Select(1);break;
        case 2:
            Select(2);bAuto=false;ChangeGate();
            Relay.reset(Unit->field);
            break;
        case 3:
            if(!Unit->direct)LoadBench(false);
            SetPose(FQinPose({782.,0.,894.},FRotator(-89.99,0,0),68),true);
            break;
        case 4:
            if(Unit->direct&&!LoadProgram(Program,false))LoadProgram(0,false);
            Select(4);
            break;
        case 5:MoveGallery(Gallery);break;
        case 8:case 9:
            if(!IsSky())LoadProgram(6,true);
            if(Page==8)Select(17);
            else SkyCamera(Zodiac);
            break;
        case 7:
            bAuto=false;
            if(Was!=7)Probe.input=Unit->issued?Unit->out:qin::Byte(Left);
            Survey(true);
            SetPose(FQinPose({3000.,0.,9750.},FRotator(-89.99,0,0),74),true);
            break;
        default:
            SelectedTile=-1;FlightSpeed=60.;
            SetPose(FQinPose({-10.,-41.,35.},FRotator(-12.,12.,0.),69),true);break;
    }
    UE_LOG(LogTemp,Display,TEXT("QIN_VIEW page=%d camera=%d"),Page,Angle);
}
void AQinMode::Play(float Delta)
{
    TipLife=FMath::Max(0.,TipLife-Delta);
    if(bMovie){Direct(Delta);return;}
    if(bMenu||bExit||Study.IsValid())return;
    if(Rules()){
        if(Flags.playing){
            FlagAge+=Delta;
            double period=1./qview::Rates[FlagSpeed];
            for(int j=0;j<6&&Flags.playing&&FlagAge>=period;++j){FlagAge-=period;NextRuleRow();}
        }
    }else if(bAuto&&Page!=2&&Editing<0&&!Unit->ended()){
        // The sky view executes whole instructions on the same formation.
        // Always yield control after a short slice, even with an external program.
        const bool fast=IsSky()&&Page!=4;
        const double Period=fast?1./(105.*(bEpoch?8.:qview::OrbitRates[OrbitSpeed])):1./qview::Rates[Speed];
        const double deadline=fast?FPlatformTime::Seconds()+.0055:0.;
        Accumulator=FMath::Min(Accumulator+Delta,fast?.16:1.5);
        for(int k=0;k<(fast?48:6)&&bAuto&&Accumulator>=Period&&!Unit->ended();++k){
            Accumulator-=Period;
            StepClock();
            if(fast&&!bTrial&&!bRecord&&FPlatformTime::Seconds()>deadline)break;
        }
    }
    if(Page==6&&!bRecord&&!bProfile)Fly(Delta);
    if(!bRecord||bShowUI){
        const double t=Now-LaunchTime;
        const double Rise=FMath::SmoothStep(0.,1.27,t);
        const double Fall=FMath::SmoothStep(4.55,7.1,t);
        Order=Page==9?float(.828+.087*FMath::Sin(Now*.637)):float(Rise*(1.-Fall));
    }
}

void AQinMode::Apply(EQinCmd Cmd,int32 Value)
{
    using K=EQinCmd;
    if(Rig.active()){HandsCommand(Cmd,Value);return;}
    switch(Cmd){
    case K::View:OpenView(Value);break;
    case K::Hands:if(Page==3)StartHands();break;
    case K::Write:if(Page==4)StudyOpen();break;
    case K::Banner:{
        int32 which=Value<0?(Flags.mode+1)%3:Value;
        Flags.begin(Unit->field,Relay,which);FlagAge=0.;
        FlagCamera(0);Beat(EBeat::Stone,.41f);break;
    }
    case K::Illustrate:
        Flags.begin(Unit->field,Relay,qin::Banner::Image16);
        LoadProgram(8,true);Speed=5;FlagCamera(0);LaunchTime=Now;
        Flags.update(Unit->field,Relay,true);
        Beat(EBeat::Wind,.46f);break;
    case K::Overlook:FlagCamera(Value?0:FlagAngle+1);break;
    case K::NextRule:
        Flags.code=Flags.code==90?30:Flags.code==30?110:Flags.code==110?150:90;
        Flags.reset(Unit->field,true);FlagAge=0.;break;
    case K::DoubleSeed:
        Flags.pair=!Flags.pair;Flags.reset(Unit->field,true);FlagAge=0.;break;
    case K::TileRule:
        Flags.code^=1<<Value;Flags.reset(Unit->field,true);FlagAge=0.;break;
    case K::Edict:
        if(!bMovie&&Editing<0){
            if(Page==1)BeginEdict(0,1,0);
            else if(Page==3)BeginEdict(Operator,Left,Single()?0:Right);
        }
        break;
    case K::Invert:if(bMovie&&Edict.active)Edict.intervene(MovieTime);break;
    case K::Film:ShowFilm(!bMovie,Value==1,Value==2);break;
    case K::ToggleHUD:bQuiet=!bQuiet;SetMouse(!bQuiet&&!bMovie);break;
    case K::Music:Sound(!bMusic);break;
    case K::Help:bMenu=!bMenu;bExit=false;bQuiet=false;SetMouse(true);break;
    case K::Facing:Swap=!Swap;ChangeGate();TruthMask=TruthOutputs=0;
        if(Page==2&&bTruth){GateA=GateB=false;Relay.reset(Unit->field);}
        Say(Swap?TEXT("单兵编码   黑旗为 0   白旗为 1"):TEXT("默认编码   白旗为 0   黑旗为 1"));break;
    case K::Stop:
        if(GetWorld()->WorldType==EWorldType::Game)FPlatformMisc::RequestExit(false);
        else bExit=false;break;
    case K::Exit:
        if(Editing>=0)Editing=-1;
        else if(bMovie)ShowFilm(false);
        else if(bMenu||bExit){bMenu=false;bExit=false;}
        else{bQuiet=false;bExit=true;SetMouse(true);}break;
    case K::Resume:bMenu=bExit=false;break;
    case K::Gate:
        TipLife=0.;Beat(EBeat::Stone,.24f);
        Gate=Value<0?qview::Wrap(Gate+1,7):Value;
        if(Gate==4)GateB=false;
        bTruth=false;TruthMask=TruthOutputs=0;ChangeGate();break;
    case K::GateA:GateA=!GateA;bTruth=false;ChangeGate();break;
    case K::GateB:if(Gate!=4){GateB=!GateB;bTruth=false;ChangeGate();}break;
    case K::Pair:GateA=(Value&2)!=0;GateB=(Value&1)!=0;bTruth=false;ChangeGate();break;
    case K::TruthLoop:
        TipLife=0.;bTruth=!bTruth;
        if(bTruth){Relay.reset(Unit->field);GateA=GateB=false;TruthMask=TruthOutputs=0;ChangeGate();}
        break;
    case K::Pick:if(!Single()||!Value){Editing=Value;Entry.Empty();bAuto=false;}break;
    case K::Change:{
        int& N=FMath::Abs(Value)==1?Left:Right;
        if(!Single()||FMath::Abs(Value)==1){N=qview::Wrap(N+(Value<0?-1:1),256);LoadBench(false);}
        break;
    }
    case K::Flip:
        if(Value<8)Left^=1<<Value;
        else if(!Single())Right^=1<<(Value-8);
        LoadBench(false);
        break;
    case K::Op:Operator=Value<0?(Operator+1)%9:Value;LoadBench(false);break;
    case K::Digit:
        if(Entry.Len()>=3)Entry.Empty();
        if(Entry.IsEmpty()||FCString::Atoi(*Entry)*10+Value<=255)Entry.AppendInt(Value);
        else Say(TEXT("八位无符号整数的范围为 0 到 255"));
        break;
    case K::Erase:if(!Entry.IsEmpty())Entry.LeftChopInline(1);break;
    case K::Cancel:Editing=-1;break;
    case K::Enter:
        if(!Entry.IsEmpty()){
            (Editing?Right:Left)=FCString::Atoi(*Entry);
            LoadBench(false);
        }
        Editing=-1;TipLife=0.;break;
    case K::Orbit:
        Orbital=Value<0?(Orbital+1)%3:FMath::Clamp(Value,0,2);
        LoadProgram(6,true);break;
    case K::WatchSky:SkyCamera(Zodiac+Value);break;
    case K::Twin:
        bTwin=!bTwin;LoadProgram(6,true);break;
    case K::Epoch:
        if(!IsSky()||Waiting()||Unit->ended())break;
        bAuto=bEpoch=true;Accumulator=0.;break;
    case K::Run:
        if(Rules()){Flags.reset(Unit->field,true);FlagAge=0.;Beat(EBeat::Order,.43f);break;}
        if(Page==7){Survey(true);break;}
        if(Page==2){Apply(K::TruthLoop);break;}
        if(!Unit->direct)LoadProgram(Program,true);
        else LoadBench(true);
        break;
    case K::Pause:
        if(bMovie){
            bHold=!bHold;
            if(Score&&bMusic)Score->SetPaused(bHold);
            for(UQinSignalComponent* s:Speakers)s->PauseSignal(bHold);
            break;
        }
        if(Rules()){
            if(Flags.row==49)Flags.reset(Unit->field,true);else Flags.playing=!Flags.playing;
            break;
        }
        if(Page==7){
            if(!Relay.busy())Survey(true);else bProbing=!bProbing;
            break;
        }
        if(Page==2){Apply(K::TruthLoop);break;}
        if(Unit->ended()||Waiting()){Apply(K::Run);break;}
        bEpoch=false;bAuto=!bAuto;Accumulator=0.;
        if(bAuto&&Unit->direct&&Unit->ticks==0&&Relay.sent==0){Relay.transmit(Unit->acc);LaunchTime=Now;}
        break;
    case K::Micro:case K::Step:
        if(Rules()){
            Flags.playing=false;FlagAge=0.;
            if(Flags.row==49)Flags.reset(Unit->field,false);else NextRuleRow();break;
        }
        if(Page==7){if(!Relay.busy())Survey(true);bProbing=false;NextRank();break;}
        bEpoch=false;
        if(Waiting())break;
        if(Unit->ended()){
            if(!Unit->direct)LoadProgram(Program,false);else LoadBench(false);
        }
        bAuto=false;StepClock(Cmd==K::Micro);break;
    case K::Reset:
        if(Rules()){Flags.reset(Unit->field,false);FlagAge=0.;break;}
        if(Page==5){MoveGallery(0);break;}
        if(Page==6){OpenView(6);break;}
        if(Page==7){Survey(false);break;}
        if(Page==2){GateA=GateB=false;TruthMask=TruthOutputs=0;ChangeGate();bTruth=false;}
        else if(!Unit->direct)LoadProgram(Program,false);
        else LoadBench(false);
        break;
    case K::Faster:
        if(Rules()){FlagSpeed=FMath::Clamp(FlagSpeed+Value,0,5);FlagAge=0.;break;}
        if(Page>=8||((Page==1||Page==0)&&IsSky()))OrbitSpeed=FMath::Clamp(OrbitSpeed+Value,0,5);
        else Speed=FMath::Clamp(Speed+Value,0,5);
        Accumulator=0.;break;
    case K::Program:LoadProgram(Value<0?(Program<4?Program+1:Program==4?6:0):Value,false);break;
    case K::Reload:{
        if(Rules())Apply(K::Banner,0);
        if(LoadProgram(5,false)){
            if(Page!=4){
                OpenView(4);Relay.reset(Unit->field);bAuto=false;
                Say(FString::Printf(TEXT("已装入 user.qin  ·  %d 条指令"),Listing.instructions));
            }
        }
        break;
    }
    case K::Rewrite:{
        bAuto=false;
        auto& f=Unit->field;
        if(IsSky())Sky.edited=true;
        int data=f.read(InspectCell)^(1<<Value);
        f.write(InspectCell,qin::Byte(data),InspectCell==Unit->active());
        Say(FString::Printf(TEXT("地址 %02X 已写入 %d，空格继续，Enter 重装程序"),InspectCell,data));
        break;
    }
    case K::Probe:Probe.example=Value<0?(Probe.example+1)%4:Value;Survey(true);break;
    case K::Alter:Probe.input^=1<<Value;Survey(false);break;
    case K::Watch:Probe.bit=qview::Wrap(Value,8);Survey(true);break;
    case K::Inspect:InspectCell=FMath::Clamp(Value,0,255);break;
    case K::Detail:Beat(EBeat::Stone,.18f,.82f);MoveGallery(Gallery+Value);break;
    case K::Zoom:Zoom();break;
    case K::Place:Locate(Value);break;
    case K::Close:SelectedTile=-1;break;
    case K::NextBit:{
        auto q=qin::resolve(SelectedTile);
        if(q.bit>=0){
            int bit=(q.bit+1)&7;
            Locate(q.address>=0?qin::address(q.address,bit):qin::core(bit,q.node));
        }
        break;
    }
    case K::Modify:{
        auto q=qin::resolve(SelectedTile);
        if(Page==6&&q.address>=0&&!Unit->direct){
            InspectCell=q.address;
            if(IsSky())Sky.edited=true;
            const int data=Unit->field.read(q.address)^(1<<q.bit);
            Unit->field.write(q.address,qin::Byte(data),q.address==Unit->active());
            bAuto=false;
            Beat(EBeat::Stone,.47f,.83f);
            Say(FString::Printf(TEXT("已改写 @%02X    第 %d 位      新值 %d    ·    N 执行下一条"),q.address,q.bit,data));
        }
        break;
    }
    case K::GoHome:OpenView(1);break;
    default:break;
    }
}
void AQinMode::Fly(float Delta)
{
    const auto Held=[this](FKey Key){return double(Driver->IsInputKeyDown(Key));};
    const auto Axis=[&](FKey A,FKey B){return Held(A)-Held(B);};
    float dx=0,dy=0;
    const bool Turn=Held(EKeys::RightMouseButton)>0.;
    if(Turn!=bMoved){bMoved=Turn;SetMouse(!Turn&&!bQuiet);}
    if(Turn)Driver->GetInputMouseDelta(dx,dy);
    double Scroll=int(Driver->WasInputKeyJustPressed(EKeys::MouseScrollUp))-int(Driver->WasInputKeyJustPressed(EKeys::MouseScrollDown));
    if(Scroll!=0.)FlightSpeed=FMath::Clamp(FlightSpeed*FMath::Pow(1.24,Scroll),2.,320.);
    Pose.Aim.Yaw+=dx*.14+Delta*73.*Axis(EKeys::Right,EKeys::Left);
    Pose.Aim.Pitch=FMath::Clamp(Pose.Aim.Pitch-dy*.14+Delta*61.*Axis(EKeys::Up,EKeys::Down),-89.98,78.);
    const double Scale=Held(EKeys::LeftShift)?6.:(Held(EKeys::LeftControl)?.16:1.);
    FVector Move=Pose.Aim.Vector()*Axis(EKeys::W,EKeys::S)
        +FRotator(0.,Pose.Aim.Yaw+90.,0.).Vector()*Axis(EKeys::D,EKeys::A)
        +FVector::UpVector*Axis(EKeys::E,EKeys::Q);
    Pose.Position+=Move.GetClampedToMaxSize(1.)*(FlightSpeed*100.*Scale*Delta);
    Pose.Position.X=FMath::Clamp(Pose.Position.X,-40900.,601000.);
    Pose.Position.Y=FMath::Clamp(Pose.Position.Y,-304900.,304900.);
    Pose.Position.Z=FMath::Clamp(Pose.Position.Z,149.,1000000.);
    SetPose(Pose);
}

void AQinMode::ReadController(float Delta)
{
    if(Study.IsValid()){StudyTick();return;}
    auto Hit=[this](FKey Key){return Driver->WasInputKeyJustPressed(Key);};
    using K=EQinCmd;
    if(Hit(EKeys::Escape)){Apply(K::Exit);return;}
    if(Hit(EKeys::LeftMouseButton)&&!bQuiet&&!bMovie&&!bMoved){
        if(AQinOverlay* UI=Cast<AQinOverlay>(Driver->GetHUD())){
            float X,Y;
            if(Driver->GetMousePosition(X,Y)){
                EQinCmd Which=K::None;int Value=0;
                if(UI->Hit(X,Y,Which,Value)){Apply(Which,Value);return;}
                if(!bExit&&!bMenu&&Page==6){
                    SelectedTile=PickTile(X,Y);
                    if(SelectedTile>=0)Beat(EBeat::Stone,.24f,1.24f);
                    return;
                }
            }
        }
    }
    if(bExit){if(Hit(EKeys::Enter)||Hit(EKeys::Y))Apply(K::Stop);if(Hit(EKeys::N))Apply(K::Resume);return;}
    if(bMenu){if(Hit(EKeys::Enter)||Hit(EKeys::F1))Apply(K::Resume);return;}
    const FKey Digits[]={EKeys::Zero,EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine};
    const FKey Pad[]={EKeys::NumPadZero,EKeys::NumPadOne,EKeys::NumPadTwo,EKeys::NumPadThree,EKeys::NumPadFour,EKeys::NumPadFive,EKeys::NumPadSix,EKeys::NumPadSeven,EKeys::NumPadEight,EKeys::NumPadNine};
    if(Editing>=0){
        for(int d=0;d<10;++d)if(Hit(Digits[d])||Hit(Pad[d]))Apply(K::Digit,d);
        if(Hit(EKeys::BackSpace))Apply(K::Erase);
        if(Hit(EKeys::Enter))Apply(K::Enter);
        if(Hit(EKeys::Tab)){int old=Editing;Apply(K::Enter);Apply(K::Pick,1-old);}
        return;
    }
    if(Hit(EKeys::M))Apply(K::Music);
    if(Rig.active()){
        if(Hit(EKeys::H))Apply(K::ToggleHUD);
        if(Hit(EKeys::P)||Hit(EKeys::Three)||Hit(EKeys::NumPadThree))Apply(K::Exit);
        else if(Hit(EKeys::Zero)||Hit(EKeys::NumPadZero))Apply(K::View,0);
        else if(Hit(EKeys::One)||Hit(EKeys::NumPadOne))Apply(K::View,1);
        else if(Hit(EKeys::C))Apply(K::Seat,-1);
        else if(Hit(EKeys::I))Apply(K::Invert,-1);
        else if(Hit(EKeys::S))Apply(K::SaveReading);
        else if(Hit(EKeys::SpaceBar))Apply(K::Pause);
        else if(Hit(EKeys::N))Apply(K::Step);
        else if(Hit(EKeys::Enter)||Hit(EKeys::R))Apply(K::Run);
        else if(Hit(EKeys::Equals)||Hit(EKeys::Add))Apply(K::Faster,1);
        else if(Hit(EKeys::Hyphen)||Hit(EKeys::Subtract))Apply(K::Faster,-1);
        return;
    }
    if(bMovie){
        if(Hit(EKeys::SpaceBar))Apply(K::Pause);
        if(Hit(EKeys::H))bFilmInfo=!bFilmInfo;
        if(Edict.active&&Hit(EKeys::I))Apply(K::Invert);
        if(Hit(EKeys::Enter)||Hit(EKeys::V)||Hit(EKeys::X)||Hit(EKeys::K)||Hit(EKeys::LeftMouseButton))ShowFilm(false);
        for(int d=0;d<=9;++d)if(Hit(Digits[d])||Hit(Pad[d]))OpenView(d);
        return;
    }
    if(Hit(EKeys::Y)&&(Page==1||Page==3)){Apply(K::Edict);return;}
    if(Hit(EKeys::V)){Apply(K::Film);return;}
    if(Hit(EKeys::X)){Apply(K::Film,1);return;}
    if(Hit(EKeys::K)){Apply(K::Film,2);return;}
    if(Hit(EKeys::F1)){Apply(K::Help);return;}
    if(Hit(EKeys::H))Apply(K::ToggleHUD);
    for(int d=1;d<=9;++d)if(Hit(Digits[d])||Hit(Pad[d])){OpenView(d);return;}
    if(Hit(EKeys::Zero)||Hit(EKeys::NumPadZero)){OpenView(0);return;}
    if(Hit(EKeys::F9)){Apply(K::Reload);return;}
    if(Page==3&&Hit(EKeys::P)){Apply(K::Hands);return;}
    if(Page==4&&Hit(EKeys::E)){Apply(K::Write);return;}
    if(Hit(EKeys::F))Apply(K::Facing);
    if(Hit(EKeys::Home))Apply(Page==6?K::Reset:K::GoHome);
    if(Hit(EKeys::R))Apply(K::Reset);
    if(Hit(EKeys::L)&&Page>=3&&Page<=6){Apply(K::Zoom);return;}
    if(Page==5){
        if(Hit(EKeys::Enter))Apply(K::Run);
        if(Hit(EKeys::Left))Apply(K::Detail,-1);
        if(Hit(EKeys::Right)||Hit(EKeys::SpaceBar))Apply(K::Detail,1);
        return;
    }
    if(Page==6){
        if(Hit(EKeys::B))Apply(K::Modify);
        if(Hit(EKeys::Tab))Apply(K::NextBit);
        if(Hit(EKeys::C))Apply(K::Close);
        if(Hit(EKeys::N))Apply(K::Step);
        if(Hit(EKeys::J))Apply(K::Micro);
        if(Hit(EKeys::SpaceBar))Apply(K::Pause);
        return;
    }
    if(Hit(EKeys::SpaceBar))Apply(K::Pause);
    if(Hit(EKeys::Enter))Apply(K::Run);
    if(Page==2){
        if(Hit(EKeys::A)||Hit(EKeys::Left))Apply(K::GateA);
        if(Hit(EKeys::B)||Hit(EKeys::Right))Apply(K::GateB);
        if(Hit(EKeys::G))Apply(K::Gate,-1);
        if(Hit(EKeys::T))Apply(K::TruthLoop);
        return;
    }
    if(Hit(EKeys::N))Apply(Page>=8?K::Epoch:K::Step);
    if(Hit(EKeys::J))Apply(Page>=8?K::Step:K::Micro);
    if(Hit(EKeys::Equals)||Hit(EKeys::Add))Apply(K::Faster,1);
    if(Hit(EKeys::Hyphen)||Hit(EKeys::Subtract))Apply(K::Faster,-1);
    if(Page==0){
        if(Hit(EKeys::G))Apply(K::Banner,-1);
        if(Hit(EKeys::C))Apply(K::Overlook);
        if(Hit(EKeys::P))Apply(K::Illustrate);
        if(Rules()&&Hit(EKeys::T))Apply(K::NextRule);
        if(Rules()&&Hit(EKeys::B))Apply(K::DoubleSeed);
    }else if(Page>=8){
        if(Page==9&&Hit(EKeys::C))Apply(K::WatchSky,1);
        if(Hit(EKeys::Z)){OpenView(Page==9?8:9);return;}
        if(Hit(EKeys::G)||Hit(EKeys::Right))Apply(K::Orbit,-1);
        if(Hit(EKeys::Left))Apply(K::Orbit,(Orbital+2)%3);
        if(Hit(EKeys::B))Apply(K::Twin);
    }else if(Page==7){
        if(Hit(EKeys::G))Apply(K::Probe,-1);
        if(Hit(EKeys::Left))Apply(K::Watch,Probe.bit+1);
        if(Hit(EKeys::Right))Apply(K::Watch,Probe.bit-1);
        if(Hit(EKeys::Up)||Hit(EKeys::Down))Apply(K::Alter,Probe.bit);
    }else if(Page==4){
        if(Hit(EKeys::G))Apply(K::Program,-1);
        if(Hit(EKeys::Left))Apply(K::Inspect,InspectCell-1);
        if(Hit(EKeys::Right))Apply(K::Inspect,InspectCell+1);
        if(Hit(EKeys::Up))Apply(K::Inspect,InspectCell-16);
        if(Hit(EKeys::Down))Apply(K::Inspect,InspectCell+16);
    }else{
        if(Hit(EKeys::A)||Hit(EKeys::B)){
            if(Page==1)OpenView(3);
            Apply(K::Pick,Hit(EKeys::A)?0:1);
        }
        if(Hit(EKeys::G))Apply(K::Op,-1);
        if(Hit(EKeys::Left))Apply(K::Change,-1);
        if(Hit(EKeys::Right))Apply(K::Change,1);
        if(Hit(EKeys::Up))Apply(K::Change,2);
        if(Hit(EKeys::Down))Apply(K::Change,-2);
    }
}

void AQinMode::ReserveLine(bool Retain)
{
    if(Retain){
        PausedRelay=Relay;bPausedAuto=bAuto;
        bAuto=false;
    }else{
        Relay.reset(Unit->field);RelayAge=0.;
        Relay=PausedRelay;bAuto=bPausedAuto;
        for(int k=0;k<qin::Rows;++k)
            if(Relay.stages[k].serial)Relay.lay(Unit->field,k,Relay.stages[k].source);
    }
}
void AQinMode::Survey(bool Start)
{
    Probe.begin(Relay,Unit->field,Start);RelayAge=0.;
    bProbing=Start;bAuto=false;
    if(Start){LaunchTime=Now;Beat(EBeat::Wind,.47f,.925f);}
}
void AQinMode::NextRank()
{
    Probe.shift(Relay,Unit->field);
    if(!bProbing||Probe.hop%10==0)Beat(EBeat::Stone,.19f,1.f+.08f*(Probe.hop/10));
    if(!Relay.busy()){
        bProbing=false;
        Beat(Relay.faults?EBeat::Alert:EBeat::Seal,.54f);
        UE_LOG(LogTemp,Display,TEXT("QIN_PROBE mode=%d source=%d changed=%d vote=%d/%d sample=%d last=%d mismatches=%d"),
            Probe.example,Probe.input,Probe.flipped,Probe.plurality,Probe.total,Probe.local,Relay.last,Relay.faults);
    }
}
