#include "QinMode.h"
#include "QinSignalComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

// The crew is the measuring device, not a decorative repeat of the CPU.
// Five trios for P, G, S, H, C. A plain gate uses one, shifts use two.
FVector AQinMode::HandsCenter(int group)const
{
    if(Rig.count()==1)return {-10.4,0.,0.};
    if(Rig.count()==2)return {-9.4,group?3.28:-3.28,0.};
    static const FVector points[]={{-4.75,-6.4,0.},{-11.99,-5.92,0.},{-4.75,1.17,0.},
                                   {-11.99,0.,0.},{-11.99,5.92,0.}};
    return points[FMath::Clamp(group,0,4)];
}
void AQinMode::StartHands()
{
    if(Rig.active())EndHands();
    LoadBench(false);
    const int rate=Rig.rate;
    Rig=FHands{};Rig.rate=rate;Rig.began=Now;Rig.journal.Reserve(96);
    Rig.phase=FHands::Working;
    Rig.station.begin(Unit->adder);
    bAuto=false;TipLife=0.;Editing=-1;Order=0;Sweep=10000;LaunchTime=Now-8.;
    for(UQinSignalComponent* flag:Speakers)flag->GetOwner()->SetActorHiddenInGame(true);
    for(int i=0;i<Rig.count();++i){
        for(int slot=0;slot<3;++slot){
            FVector pos=HandsCenter(i);
            pos.Y+=(slot-1)*(Rig.count()==5?1.79:2.11);
            if(slot==2)pos.X-=.43;
            if(auto* reader=SpawnBearer(pos*100.))Readers.Add(reader);
        }
    }
    if(Readers.Num()!=Rig.count()*3){
        EndHands();Say(TEXT("缺少执旗者，已停止实算"));return;
    }
    HandsView(true);
    Beat(EBeat::Order,.51f);
    UE_LOG(LogTemp,Display,TEXT("QIN_HANDS crew=%d x=%d y=%d op=%s"),Readers.Num(),Left,Right,qview::Short[Operator]);
}
void AQinMode::EndHands()
{
    if(!Rig.active())return;
    if(Rig.phase==FHands::Finish||Rig.phase==FHands::Painting)
        Rig.board.release(Unit->field,Relay);
    for(UQinSignalComponent* r:Readers)if(IsValid(r)&&IsValid(r->GetOwner()))r->GetOwner()->Destroy();
    Readers.Reset();
    for(UQinSignalComponent* f:Speakers)f->GetOwner()->SetActorHiddenInGame(false);
    const bool finished=Rig.phase==FHands::Finish;
    Rig.phase=FHands::Inactive;Rig.paused=false;
    if(!finished)LoadBench(false);
    Order=0.f;Sweep=10000.f;
    SetFocus(0.f);
    bQuiet=false;SetMouse(true);
}
void AQinMode::HandsView(bool cut)
{
    if(Rig.phase==FHands::Working){
        if(Rig.seat>0){
            FVector aim=HandsCenter(Rig.seat-1);
            // Stay in the gap between ranks when observing the back row.
            const bool back=Rig.count()==5&&(Rig.seat==1||Rig.seat==3);
            SetPose(FQinPose(aim+FVector(back?-6.17:-8.37,-.41,1.81),aim+FVector(0,.04,1.34),back?67.4f:55.3f),cut);
            SetFocus(back?5.99f:8.21f,3.2f);
        }else if(Rig.count()==5){
            SetPose(FQinPose({-27.30,.0,14.75},FVector(-8.62,0.,1.12),57.5f),cut);SetFocus(0.f);
        }else if(Rig.count()==2){
            SetPose(FQinPose({-21.64,-.1,4.09},FVector(-9.8,0.,1.22),62.0f),cut);SetFocus(12.4f,3.4f);
        }else{
            SetPose(FQinPose({-19.07,-.43,1.59},FVector(-10.61,.0,1.38),54.0f),cut);SetFocus(8.54f,3.f);
        }
        return;
    }
    SetFocus(0.f);
    switch(Rig.phase){
        case FHands::Call:Select(1);break;
        case FHands::Passing:{
            const double x=FMath::Clamp((Rig.age/.125-.5)*120.,0.,5970.);
            SetPose(FQinPose({x-866.,-1391.,1076.},FVector(x+136.,134.,0.),76.),cut);
            break;
        }
        case FHands::Bronze:Select(31);break;
        case FHands::Painting:case FHands::Finish:
            if(Rig.seat==1)Select(31);
            else if(Rig.seat==2)Select(1);
            else if(Rig.seat==3)SetPose(FQinPose({-3240.,0.,6750.},FVector(2580.,0.,0.),67),cut);
            else SetPose(FQinPose({3000.,0.,9750.},FRotator(-89.99,0,0),74),cut);
            break;
        default:break;
    }
}
void AQinMode::HandsPause(bool hold)
{
    Rig.paused=hold;
    for(UQinSignalComponent* actor:Readers)actor->PauseSignal(hold);
}
void AQinMode::HandsCommand(EQinCmd Cmd,int32 Value)
{
    using K=EQinCmd;
    switch(Cmd){
        case K::ToggleHUD:bQuiet=!bQuiet;SetMouse(!bQuiet);break;
        case K::Music:Sound(!bMusic);break;
        case K::SaveReading:
            if(Rig.phase==FHands::Finish)ExportReadings();break;
        case K::Exit:case K::Hands:OpenView(3);break;
        case K::View:OpenView(Value);break;
        case K::Reset:case K::Run:StartHands();break;
        case K::Pause:
            if(Rig.finished())break;
            Rig.step=false;HandsPause(!Rig.paused);break;
        case K::Step:
            if(Rig.finished())break;
            Rig.step=true;HandsPause(false);break;
        case K::Faster:Rig.rate=FMath::Clamp(Rig.rate+Value,0,3);break;
        case K::Seat:
            if(Rig.phase!=FHands::Working&&Rig.phase!=FHands::Finish)break;
            Rig.seat=qview::Wrap(Value<0?Rig.seat+1:Value,Rig.phase==FHands::Finish?4:Rig.count()+1);
            HandsView(true);Beat(EBeat::Stone,.21f,1.29f);break;
        case K::Invert:{
            const int bit=Value<0?Rig.pending():Value;
            if(bit>=Rig.pending()&&bit<8){
                Rig.flips^=1<<bit;
                Beat(Rig.fault(bit)?EBeat::Alert:EBeat::Tap,.36f);
            }
            break;
        }
        default:break;
    }
}
void AQinMode::StoreHandResult()
{
    auto& c=Rig.station;
    if(!Unit->measured(c)){
        Rig.phase=FHands::Stopped;Beat(EBeat::Alert);
        UE_LOG(LogTemp,Error,TEXT("QIN_HANDS blocked stale sample"));return;
    }
    Beat(EBeat::Tap,.29f,.5f+.0625f*c.bit);
    if(Unit->phase!=qin::Phase::Commit){
        c.begin(Unit->adder);Rig.tier=0;Rig.stowed=true;
        for(UQinSignalComponent* reader:Readers)reader->SetSignal(EQinSignal::Ready);
        return;
    }
    // The ordinary commit pulse writes the physical result through seven
    // majority-voted output stages. Only now evaluate an electronic reference.
    Unit->step();
    qin::Ideal reference;
    qin::ALU test;
    test.start(Unit->ir,c.a,c.b);
    for(int k=0;k<8;++k)test.step(reference);
    Rig.expected=test.y;MeasuredFlip=Rig.flips;MeasuredRef=test.y;
    AddReading(FMeasure::Panel,Unit->out);
    Rig.phase=FHands::Call;Rig.age=0.;Rig.seat=0;
    Sweep=-310.f;Order=0.f;
    HandsView(true);
    Beat(EBeat::Order,.73f);
    UE_LOG(LogTemp,Display,TEXT("QIN_HANDS bits=8 sensing=%d reference=%d result=%d carry=%d altered=%d"),
           Rig.reads,Rig.expected,Unit->out,Unit->carry,Rig.flips);
}


void AQinMode::DriveHands(float Delta)
{
    if(Rig.paused||Rig.finished())return;
    const double dt=FMath::Clamp(double(Delta),0.,.16);
    auto milestone=[&](){
        if(!Rig.step)return;
        Rig.step=false;HandsPause(true);
    };
    const double tempo[]={.65,1.,1.65,2.5};
    const double scale=tempo[Rig.rate];
    Rig.age+=dt*(Rig.phase==FHands::Working?1.:scale);
    auto& c=Rig.station;
    if(Rig.phase==FHands::Working){
        const float lift=float(.198/scale);
        Rig.during+=dt;
        if(Rig.during>9.){
            Rig.phase=FHands::Stopped;
            Beat(EBeat::Alert,.54f);
            UE_LOG(LogTemp,Error,TEXT("QIN_HANDS timed out at bit %d tier %d"),c.bit,Rig.tier);
            return;
        }
        if(Rig.stowed){
            bool settled=true;
            for(UQinSignalComponent* r:Readers){r->RaiseSeconds=lift;settled&=r->IsSettled();}
            if(!settled)return;
            Rig.stowed=false;
        }
        const auto raise=[&](int idx,int signal){
            UQinSignalComponent* r=Readers[idx];
            EQinSignal next=signal<0?EQinSignal::Ready:(bool(signal)!=Swap?EQinSignal::Zero:EQinSignal::One);
            r->RaiseSeconds=lift;
            if(r->GetRequestedSignal()!=next){
                r->SetSignal(next);
                Beat(EBeat::Cloth,idx%3==2?.43f:.26f,.82f+.031f*idx);
            }
        };
        int heights[6];
        const auto sample=[&](int idx){
            bool white=false;
            double l=0.,r=0.;
            if(!Readers[idx]->ReadRaised(white,l,r))return -1;
            heights[2*(idx%3)]=FMath::RoundToInt(l*10.);
            heights[2*(idx%3)+1]=FMath::RoundToInt(r*10.);
            return int(white==Swap);
        };
        for(int i=0;i<c.count();++i){
            if(c.level(i)!=Rig.tier||c.y[i]>=0)continue;
            const auto q=c.request(i);
            if(q.gate<0)continue;
            const int base=3*i;
            for(int& h:heights)h=-1;
            raise(base,q.a);raise(base+1,q.b);
            const int a=sample(base),b=q.b<0?-1:sample(base+1);
            if(a<0||b!=q.b||(q.b<0&&!Readers[base+1]->IsSettled()))continue;
            // An intervention reverses the issued order BEFORE the arm moves.
            // The bit accepted by the next gate can only come from its cloth.
            const int order=qin::Hands::truth(q.gate,a,b)^int(i==c.result()&&Rig.fault(c.bit));
            raise(base+2,order);
            const int measured=sample(base+2);
            if(measured>=0&&c.accept(i,measured)){
                ++Rig.reads;
                auto& reading=AddReading(FMeasure::Gate);
                reading.bit=c.bit;reading.group=i;reading.gate=q.gate;
                reading.a=a;reading.b=b;reading.y=measured;
                for(int j=0;j<6;++j)reading.lift[j]=heights[j];
                UE_LOG(LogTemp,Display,TEXT("QIN_SENSOR bit=%d node=%d op=%s A=%d B=%d flag=%d"),c.bit,i,qview::Gates[q.gate],a,b,measured);
            }
        }
        if(!c.complete(Rig.tier))return;
        if(!Rig.locked){
            Rig.locked=true;
            Beat(EBeat::Stone,.315f,1.06f+.21f*Rig.tier);
            milestone();return;
        }
        Rig.steady+=dt;
        if(!Rig.step&&Rig.steady<.54/scale)return;
        Rig.steady=0.;Rig.during=0.;Rig.locked=false;
        if(Rig.tier+1<c.levels())++Rig.tier;
        else StoreHandResult();
        return;
    }
    if(Rig.phase==FHands::Call){
        Order=float(FMath::SmoothStep(0.,1.61,Rig.age));
        const double u=FMath::Max(0.,Rig.age-1.22);
        Sweep=float(-310.+u*(1032.+u*1620.));
        if(Rig.age>=3.18){
            Relay.transmit(Unit->out);
            Sweep=10000.f;Rig.phase=FHands::Passing;Rig.age=0.;
            HandsView(true);Beat(EBeat::Wind,.41f);
            milestone();
        }
        return;
    }
    if(Rig.phase==FHands::Passing){
        const int target=Rig.step?Relay.cycles+1:1+int(Rig.age/.125);
        while(Relay.busy()&&Relay.cycles<target){
            Relay.shift(Unit->field);
            if(Relay.lastHop>=0)
                AddReading(FMeasure::Row,qin::Dispatch::receive(Unit->field,Relay.lastHop),Relay.lastHop+1);
            else if(Relay.arrived)AddReading(FMeasure::North,Relay.last);
            if(Relay.cycles%5==0)Beat(EBeat::Stone,.21f,.77f+.008f*Relay.cycles);
        }
        if(Rig.step)Rig.age=FMath::Max(0.,(Relay.cycles-1)*.125);
        if(Relay.arrived){
            Rig.phase=FHands::Bronze;Rig.age=0.;
            HandsView(true);Beat(EBeat::Seal,.54f,.91f);
        }else HandsView(false);
        milestone();return;
    }
    if(Rig.phase==FHands::Bronze){
        if(Rig.age>=2.28){
            Rig.dial=ReadDials();
            AddReading(FMeasure::Dial,Rig.dial);
            Rig.board.board(Relay.last);
            Rig.phase=FHands::Painting;Rig.age=0.;
            HandsView(true);Beat(EBeat::Wind,.54f,1.23f);
            milestone();
        }
        return;
    }
    if(Rig.phase==FHands::Painting){
        const int target=Rig.step?Rig.drawn+1:1+int(Rig.age/.058);
        while(Rig.drawn<qin::Rows&&Rig.drawn<target){
            int y=qin::Rows-1-Rig.drawn++;
            for(int j=y*qin::Cols;j<(y+1)*qin::Cols;++j)Unit->field.relay(j,Rig.board.color[j]);
        }
        if(Rig.step)Rig.age=(Rig.drawn-1)*.058;
        if(Rig.drawn==50){
            Rig.decoded=0;
            for(int b=0;b<8;++b)Rig.decoded|=int(Unit->field.poll(7*60+50-b*6,qin::Wire::High))<<b;
            AddReading(FMeasure::Ground,Rig.decoded);
            AddReading(FMeasure::Check,Rig.expected);
            Rig.phase=FHands::Finish;
            Rig.step=false;
            Beat(Rig.expected==Rig.decoded?EBeat::Seal:EBeat::Alert,.47f);
            UE_LOG(LogTemp,Display,TEXT("QIN_HANDS line=%d copper=%d flags=%d ref=%d faults=%d"),Relay.last,Rig.dial,Rig.decoded,Rig.expected,Relay.faults);
        }else milestone();
    }
}


AQinMode::FMeasure& AQinMode::AddReading(int kind,int value,int row)
{
    auto& a=Rig.journal.AddDefaulted_GetRef();
    a.frame=Frame;a.at=FMath::RoundToInt(1000.*(Now-Rig.began));a.kind=kind;
    a.value=value;a.row=row;
    return a;
}
void AQinMode::ExportReadings()
{
    const FString directory=FPaths::ConvertRelativePathToFull(Storage/TEXT("Readings"));
    auto& fs=IFileManager::Get();
    if(!Rig.saved.IsEmpty()){
        if(!bTrial)FPlatformProcess::ExploreFolder(*fs.ConvertToAbsolutePathForExternalAppForWrite(*directory));
        return;
    }
    fs.MakeDirectory(*directory,true);
    const TCHAR* types[]={TEXT("gate"),TEXT("out"),TEXT("row"),TEXT("north"),TEXT("dial"),TEXT("display"),TEXT("reference")};
    FString csv=TEXT("operation,A,B,white,flipped,frame,ms,event,bit,station,gate,x,z,y,xL_mm,xR_mm,zL_mm,zR_mm,yL_mm,yR_mm,row,value\n");
    for(const auto& e:Rig.journal){
        csv+=FString::Printf(TEXT("%s,%d,%d,%d,%d,%d,%d,%s,%d,%d,%s,%d,%d,%d"),
            *qview::Name(Unit->ir),Left,Right,int(Swap),Rig.flips,e.frame,e.at,types[e.kind],
            e.bit,e.group,e.gate<0?TEXT(""):qview::Gates[e.gate],e.a,e.b,e.y);
        for(int h:e.lift)csv+=FString::Printf(TEXT(",%d"),h);
        csv+=FString::Printf(TEXT(",%d,%d\n"),e.row,e.value);
    }
    const FString stamp=bTrial?FString::Printf(TEXT("test_%02d_"),HandAttempt):FString(TEXT("flags_"));
    FString key=stamp+FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S_%s"))+TEXT(".csv");
    if(FFileHelper::SaveStringToFile(csv,*(directory/key),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
                                      &fs,FILEWRITE_NoReplaceExisting)){
        Rig.saved=directory/key;Rig.notice=key;
        Beat(EBeat::Tap,.35f,1.12f);
        UE_LOG(LogTemp,Display,TEXT("QIN_RECORD events=%d file=%s"),Rig.journal.Num(),*Rig.saved);
    }else Rig.notice=TEXT("无法另存，请检查目录权限或重试");
}

