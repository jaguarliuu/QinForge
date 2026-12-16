#include "QinMode.h"
#include "QinOverlay.h"
#include "QinSignalComponent.h"
#include "InputKeyEventArgs.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "Misc/FileHelper.h"
#include "HAL/PlatformMemory.h"
#include "DynamicRHI.h"
#include "HAL/IConsoleManager.h"
#include "Engine/StaticMesh.h"
#include "StaticMeshResources.h"
#include "Components/InstancedStaticMeshComponent.h"

void AQinMode::Check(bool OK,const FString& Test)
{
    ++Checks;
    if(!OK){
        ++Failures;
        UE_LOG(LogTemp,Error,TEXT("QIN_CHECK FAIL %s | t=%d p=%d edit=%d gate=%d val=%d:%d A=%d B=%d op=%d program=%d pc=%d acc=%d out=%d ticks=%llu"),
            *Test,Frame-Warm,Page,Editing,Gate,TruthMask,TruthOutputs,Left,Right,Operator,Program,Unit->pc,Unit->acc,Unit->out,Unit->ticks);
    }
    Report+=FString::Printf(TEXT("%s\t%d\t%s\n"),OK?TEXT("OK"):TEXT("FAIL"),Frame,*Test);
}
void AQinMode::SaveReport(const FString& Extension)
{
    FString Dir=FPaths::ConvertRelativePathToFull(Storage/TEXT("Measurements"));
    IFileManager::Get().MakeDirectory(*Dir,true);
    if(!FFileHelper::SaveStringToFile(Report,*(Dir/(Run+Extension)),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
        UE_LOG(LogTemp,Error,TEXT("QIN_MISSING result path %s"),*Dir);
}
void AQinMode::Exercise()
{
    // Test events go to the local player controller. Leave OS keyboard and pointer alone.
    int32 f=Frame-Warm;
    if(f<0)return;
    auto Key=[&](int At,FKey Which,int Duration=2){
        if(f==At||f==At+Duration)
            Driver->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),
                Which,f==At?IE_Pressed:IE_Released,FPlatformTime::Cycles64()));
    };
    using K=EQinCmd;
    auto Click=[&](float X,float Y,K Want,int V){
        int w,h;Driver->GetViewportSize(w,h);
        float s=FMath::Min(w/1600.f,h/900.f);
        AQinOverlay* UI=Cast<AQinOverlay>(Driver->GetHUD());
        K Cmd=K::None;int value=-1;
        // The RAM drawer is anchored at the right, the survey at top-right,
        // and the home film strip at bottom-left. Only the bit grid is centred.
        const bool right=Want==K::Inspect||Want==K::Rewrite||Want==K::Modify;
        const float originX=(right?1.f:Want==K::Film?0.f:.5f)*(w-1600.f*s);
        const float originY=(Want==K::Modify?0.f:Want==K::Film?1.f:.5f)*(h-900.f*s);
        bool ok=UI&&UI->Hit(X*s+originX,Y*s+originY,Cmd,value);
        Check(ok&&Cmd==Want&&value==V,FString::Printf(TEXT("HUD hit at [%.0f %.0f] resolved %d, value %d"),X,Y,int(Cmd),value));
        if(ok)Apply(Cmd,value);
    };
    auto Snap=[&](const TCHAR* name){Take(Run+TEXT("_")+name);};
    if(FParse::Param(FCommandLine::Get(),TEXT("QinHandsTrial"))){HandsTest(f);return;}
    if(FParse::Param(FCommandLine::Get(),TEXT("QinBannerTrial"))){BannerTest(f);return;}
    if(FParse::Param(FCommandLine::Get(),TEXT("QinStudyTrial"))){StudyTest(f);return;}
    if(FParse::Param(FCommandLine::Get(),TEXT("QinSkyTrial")))f+=125+290*14+335+290*6+630+512*16+244;
    else if(FParse::Param(FCommandLine::Get(),TEXT("QinFieldTrial")))f+=125+290*14+335+290*6+630+512*16;
    if(f==0){
        Report=TEXT("result\tframe\ttest\n");
        Check(Speakers.Num()==3&&Regiments.Num()==6&&LiveMaterials.Num()==9,TEXT("scene, 3 cloth readers, 6 groups and data atlas ready"));
        UStaticMesh* Foreground=Regiments.IsValidIndex(4)?Regiments[4]->GetStaticMesh():nullptr;
        const auto* Data=Foreground?Foreground->GetRenderData():nullptr;
        Check(Data&&Data->LODResources.Num()&&Data->LODResources[0].VertexBuffers.StaticMeshVertexBuffer.GetNumTexCoords()==8,
            TEXT("foreground: atlas, control and four pose vectors in 8 UVs"));
        Check(Page==1&&Unit->issued==1&&Unit->out==42&&Unit->ended()&&Relay.arrived==3&&Relay.last==42&&!Relay.faults,TEXT("13+29 and 50-hop return of 13,29,42"));
        Check(ReadDials()==42,TEXT("physical tally orientation after third packet (00101010)"));
        Snap(TEXT("start"));
    }
    Key(5,EKeys::F1);Key(17,EKeys::F1);Key(23,EKeys::H);Key(30,EKeys::H);
    if(f==13){Check(bMenu,TEXT("F1 help"));Snap(TEXT("help"));}
    if(f==27)Check(!bMenu&&bQuiet,TEXT("H clear"));
    Key(36,EKeys::Two);
    if(f==44)Check(Page==2&&!bQuiet&&GateReady&&GateY,TEXT("1 xor 0 -> 1 on three bone readers"));
    Key(48,EKeys::A);Key(86,EKeys::B);
    if(f==82)Check(GateReady&&!GateA&&!GateB&&!GateY,TEXT("A swaps the left flag"));
    if(f==117)Check(GateReady&&!GateA&&GateB&&GateY,TEXT("B swaps the second flag"));
    // An independent truth table. Masks indexed by 2*A+B. NOT has two legal inputs.
    const int ms[]={8,14,6,7,1,1,9};
    for(int i=0;i<14;++i){
        int at=125+290*i,g=(i+2)%7;
        if(i)Key(at,EKeys::G);
        if(i==7)Key(at+5,EKeys::F);
        Key(at+10,EKeys::T);
        if(f==at+276){
            bool white=false;
            bool valid=Speakers.IsValidIndex(2)&&Speakers[2]->ReadBit(white);
            bool table=TruthMask==(g==4?5:15)&&TruthOutputs==ms[g];
            Check(valid&&GateReady&&!bTruth&&Gate==g&&table&&Swap==(i>=7)&&GateY==(white==Swap),
                FString::Printf(TEXT("%s %s truth mask=%d outputs=%d"),i<7?TEXT("black=1"):TEXT("white=1"),qview::Gates[g],TruthMask,TruthOutputs));
            if(!i)Snap(TEXT("xor"));
            if(i==9)Snap(TEXT("not"));
        }
    }
    f-=125+290*14;
    if(f<0)return;
    Key(0,EKeys::F);Key(5,EKeys::Three);Key(11,EKeys::A);
    if(f==17){Check(Page==3&&Editing==0&&!Swap,TEXT("3 and A -> enter byte"));Snap(TEXT("keypad"));}
    Key(20,EKeys::Two);Key(24,EKeys::Five);Key(28,EKeys::Five);Key(32,EKeys::Tab);
    Key(37,EKeys::One);Key(41,EKeys::Enter);Key(46,EKeys::N);
    if(f==51)Check(Unit->ticks==1&&Left==255&&Right==1&&Unit->adder.c==1&&Unit->adder.y==0&&!bAuto,TEXT("N bit 0 carry 1, A=255 B=1"));
    Key(54,EKeys::SpaceBar);
    if(f==73)Snap(TEXT("ripple"));
    if(f==115){
        Check(Unit->ended()&&Unit->out==0&&Unit->carry&&Unit->zero,TEXT("255 + 1 -> 0 carry 1"));
        Check(Relay.getPanel(Unit->field,0)==255&&Relay.getPanel(Unit->field,1)==1&&Relay.getPanel(Unit->field,2)==0,TEXT("24 physical panel cells agree"));
        Snap(TEXT("carry"));
    }
    Key(120,EKeys::R);
    if(f==125){Check(!Unit->ended()&&Unit->ticks==0&&!bAuto,TEXT("R resets operands"));Click(1264,294,K::Flip,0);}
    if(f==128)Check(Left==254,TEXT("bit flip A0 -> 254"));
    Key(132,EKeys::A);Key(136,EKeys::One);Key(140,EKeys::Enter);
    Key(146,EKeys::Enter);
    if(f==202){Check(Left==1&&Right==1&&Unit->ended()&&Unit->out==2,TEXT("1 + 1 -> 2"));Snap(TEXT("one"));}
    Key(205,EKeys::G);Key(210,EKeys::Enter);
    if(f==268)Check(Unit->ir==qin::Op::SUBI&&Unit->out==0&&Unit->carry&&Unit->zero,TEXT("G 1 - 1 -> 0, no borrow"));
    Key(274,EKeys::Four);Key(280,EKeys::J);
    if(f==285)Check(Page==4&&!Unit->direct&&Unit->phase==qin::Phase::Decode&&Unit->pc==1,TEXT("J: fetch LDI and advance PC"));
    Key(290,EKeys::N);
    if(f==295)Check(Unit->acc==10&&Unit->retired==1&&!bAuto,TEXT("N: finish LDI 10"));
    Key(298,EKeys::R);
    if(f==302)Click(1239,260,K::Inspect,1);
    if(f==306)Click(1480,637,K::Rewrite,4);
    Key(310,EKeys::N);
    if(f==316)Check(InspectCell==1&&Unit->field.read(1)==26&&Unit->acc==26,TEXT("manual RAM rewrite 10 -> 26 executed by processor"));
    Key(320,EKeys::Equals);Key(324,EKeys::Equals);Key(328,EKeys::Equals);
    for(int index=0;index<6;++index){
        int base=335+290*index;
        if(index==5)Key(base,EKeys::F9);
        else if(index)Key(base,EKeys::G);
        Key(base+5,EKeys::Enter);
        if(f==base+36&&index==1)Snap(TEXT("program"));
        if(index==3)Key(base+91,EKeys::SpaceBar);
        if(f==base+111){
            int expected[]={55,233,143,0,12,63};
            bool result=index==3?(!Unit->ended()&&!bAuto&&Unit->issued>5):
                (Unit->ended()&&Unit->out==expected[index]&&Unit->phase==qin::Phase::Stopped);
            Check(Program==index&&Page==4&&result,FString::Printf(TEXT("demo %d retired=%llu out=%d"),index,Unit->retired,Unit->out));
            if(index==5)Snap(TEXT("user"));
        }
        if(f==base+282){
            Check(!Relay.faults&&Relay.sent==int(Unit->issued)&&Relay.arrived>0,
                FString::Printf(TEXT("demo %d payloads=%d, received=%d"),index,Relay.sent,Relay.arrived));
        }
    }
    f-=335+290*6;
    if(f<0)return;
    Key(0,EKeys::Seven);
    for(int k=0;k<4;++k){
        const int at=k*43;
        if(k)Key(at,EKeys::G);
        if(f==at+37){
            int mode=(k+1)%4;
            Check(Page==7&&Probe.example==mode&&Probe.input==63&&Relay.arrived==1&&Relay.last==(mode==3?62:63)&&Relay.faults==(mode==3),
                FString::Printf(TEXT("probe %d sample=%d, received=%d"),mode,Probe.local,Relay.last));
            Check(ReadDials()==Relay.last,FString::Printf(TEXT("probe %d nose of each tally agrees with receiver"),mode));
            if(mode==3)Snap(TEXT("loss"));
        }
    }
    Key(176,EKeys::Left);Key(180,EKeys::Up);Key(184,EKeys::N);
    if(f==190)Check(Probe.hop==1&&Probe.bit==1&&Probe.input==61&&!bProbing,TEXT("manual relay step and bit edit"));
    Key(194,EKeys::Five);Key(201,EKeys::Right);
    if(f==210)Check(Page==5&&Angle==11&&Unit->out==63,TEXT("gallery view and register restore"));
    Key(211,EKeys::Right);Key(214,EKeys::Six);Key(220,EKeys::W,18);Key(230,EKeys::E,14);
    if(f==250)Check(Page==6&&Pose.Position.X>1000&&Pose.Position.Z>4400,TEXT("flight controller and elevation"));
    Key(255,EKeys::Home);Key(264,EKeys::One);
    if(f==269)Check(Page==1&&!bMovie,TEXT("return to terrace"));
    Key(274,EKeys::M);Key(283,EKeys::M);
    if(f==280)Check(!bMusic,TEXT("mute"));
    Key(291,EKeys::V);Key(300,EKeys::SpaceBar);
    if(f==305)SavedTime=MovieTime;
    if(f==312)Check(bMovie&&bHold&&MovieTime==SavedTime&&bMusic,TEXT("V + space film pause"));
    Key(315,EKeys::SpaceBar);Key(321,EKeys::V);Key(327,EKeys::Escape);
    if(f==333)Check(!bMovie&&bExit,TEXT("movie skip and quit prompt"));
    Key(338,EKeys::Escape);
    Key(343,EKeys::Five);Key(348,EKeys::Right);Key(353,EKeys::Enter);
    if(f==351){Check(Page==5&&Angle==31&&ReadDials()==63,TEXT("program result in brass dials"));Snap(TEXT("mirror"));}
    if(f==359)Check(Page==5&&Angle==31&&!Unit->direct&&Unit->retired>0&&Unit->out!=63,TEXT("Enter in gallery reruns the current program"));
    if(f>=380&&f<=624&&Relay.arrived>SeenOnPlate){
        int turning=ReadDials();
        if(turning==Relay.last){
            Check(Relay.arrived==SeenOnPlate+1&&turning==7*Relay.arrived,
                FString::Printf(TEXT("tally packet %d decoded from mesh = %d"),Relay.arrived,turning));
            SeenOnPlate=Relay.arrived;
        }
    }
    if(f==625){
        Check(SeenOnPlate==9&&Relay.arrived==Relay.sent&&ReadDials()==63&&Relay.last==63&&Unit->out==63,TEXT("self-written program and dial after gallery rerun"));
    }
    // Sweep the whole byte range in two colour conventions, including all 8-bit transitions.
    if(f>=630&&f<630+512*16){
        const int n=(f-630)/16,portion=(f-630)%16;
        const uint8 input=uint8(n*193);
        if(portion==0){
            Swap=n>=256;
            Relay.transmit(input);
            for(int k=0;k<51;++k)Relay.shift(Unit->field);
        }
        if(portion==15){
            bool decode=ReadDials()==input&&Relay.last==input&&!Relay.busy()&&!Relay.faults;
            Check(decode,FString::Printf(TEXT("dial byte %d swap %d voted %d read %d"),input,Swap,Relay.last,ReadDials()));
        }
    }
    f-=630+512*16;
    if(f<0)return;
    if(f==0){Swap=false;Gallery=3;OpenView(4);LoadProgram(0,false);}
    if(f==4)Click(1239,260,K::Inspect,1);
    Key(7,EKeys::L);
    for(int i=0;i<5;++i)Key(12+i*5,EKeys::Tab);
    if(f==44){
        int w,h;Driver->GetViewportSize(w,h);
        Check(Page==6&&SelectedTile==10&&InspectCell==1&&PickTile(w*.5,h*.5)==10,TEXT("pin 01.5 by camera ray and RAM jump"));
        Snap(TEXT("slot"));
    }
    if(f==48)Click(1342,596,K::Modify,0);
    Key(52,EKeys::N);
    if(f==66){
        Check(Unit->acc==42&&Unit->field.read(1)==42&&Unit->retired==1,TEXT("flag rewrite at (60,-1950) changed operand 10 -> 42"));
        Snap(TEXT("execute"));
    }
    Key(74,EKeys::C);Key(78,EKeys::L);
    if(f==84)Check(SelectedTile==10,TEXT("map lookup after deselect"));
    Key(90,EKeys::Three);Key(95,EKeys::N);Key(101,EKeys::L);
    if(f==116){
        Check(Page==6&&SelectedTile==qin::core(0,qin::Sum),TEXT("ALU bit points to physical adder cell"));
        Snap(TEXT("slice"));
    }
    Key(118,EKeys::Five);Key(126,EKeys::L);
    if(f==132)Check(Page==6&&Pose.Position.X< -5700.&&FlightSpeed==5.,TEXT("fly from gallery"));
    if(f==140){SelectedTile=-1;SetPose(FQinPose({152.,0.,1.72},FRotator(.8,-39.,0.),57),true);}
    if(f==165)Snap(TEXT("inside"));
    if(f==170){SetPose(FQinPose({11.4,-1.7,1.64},FRotator(.58,-56.,0.),62),true);}
    if(f==195)Snap(TEXT("file"));
    if(f==205){SetPose(FQinPose({-6.,-3.,1.76},FRotator(5.,.75,0.),63),true);}
    if(f==232)Snap(TEXT("front"));
    f-=244;
    if(f<0)return;
    if(f==0){
        if(Report.IsEmpty())Report=TEXT("result\tframe\ttest\n");
        Check(!bExit&&!bMenu&&Editing<0,TEXT("dismiss quit"));
        Check(Skydome&&Ridge&&Mist&&Skylight&&Sunset&&Companions.Num()==2,TEXT("three lights and both emissive projection materials are resident"));
        Orbital=0;bTwin=false;OrbitSpeed=4;
    }
    Key(0,EKeys::Eight);
    Key(90,EKeys::SpaceBar);
    if(f==95){
        Check(IsSky()&&Page==8&&!bAuto&&Unit->issued==15&&Unit->out==84&&Sky.samples==16&&Sky.back().actual[1]==136,
             TEXT("sky: 15 epochs, X=84 Y=136 in field RAM"));
        Snap(TEXT("orbits"));
    }
    Key(98,EKeys::N);
    if(f==106)Check(!bEpoch&&!bAuto&&Unit->issued==16&&Unit->retired==1679&&Unit->field.read(225)==127,
        TEXT("N completes the 16th epoch on OUT, including branch to start"));
    Key(109,EKeys::Four);
    if(f==115){
        Check(Page==4&&InspectCell==224&&IsSky()&&Unit->retired==1679&&Unit->out==84,TEXT("program view keeps the same orbit CPU"));
        Snap(TEXT("starcode"));
    }
    Key(119,EKeys::L);
    if(f==126)Check(Page==6&&SelectedTile==qin::address(224,0),TEXT("orbit X maps to the actual 0xE0 platoons"));
    Key(129,EKeys::Eight);Key(133,EKeys::B);
    if(f==137)Check(IsSky()&&bTwin&&Sky.samples&&Sky.back().actual[0]==175&&Sky.back().control[0]==174,
        TEXT("B flips only the low bit of X in the primary machine"));
    if(f==178)Check(Sky.samples==8&&Sky.back().deviation==4&&Unit->out==132,TEXT("epoch 7 deviates by four cells"));
    if(f==265)Snap(TEXT("twins"));
    if(f==307){
        Check(Waiting()&&Sky.limit&&!Sky.desync&&Unit->issued==28&&Unit->out==135&&!bAuto,
            TEXT("halt before signed-nibble ambiguity, epoch 28 135,62 vs 134,190"));
        Snap(TEXT("boundary"));
    }
    if(f==348)Check(!Relay.busy()&&Relay.arrived==28&&!Relay.faults&&ReadDials()==135,
        TEXT("all orbit outputs arrived, final brass dial is 135"));
    Key(350,EKeys::B);Key(355,EKeys::Z);
    if(f==391){
        Check(!bTwin&&bTransit&&IsSky()&&Page==9&&Spheres[0].IsNormalized()&&Spheres[1].IsNormalized()&&Spheres[2].IsNormalized(),
            TEXT("Z connects integer orbits to the sky"));
        Snap(TEXT("sunrise"));
    }
    Key(392,EKeys::SpaceBar);
    if(f==404&&Sky.samples){
        bool valid=IsSky()&&!bAuto&&bTransit;
        const auto& state=Sky.back().actual;
        for(int i=0;i<3;++i){
            const auto measured=Spheres[i].Rotation();
            valid=valid&&FMath::Abs(measured.Yaw-(4.7+.292*(state[i*2]-128)))<.001&&
                FMath::Abs(measured.Pitch-(13.6+.199*(state[i*2+1]-128)))<.001;
        }
        Check(valid,TEXT("all three frozen directions match the six RAM positions"));
    }
    for(int k=0;k<5;++k){
        int at=407+k*23;
        Key(at,EKeys::C);
        if(f==at+18){
            Check(bTransit&&Page==9&&Zodiac==(k+1)%5,TEXT("C cycles through sky observation points"));
            Take(Run+FString::Printf(TEXT("_site%d"),Zodiac));
        }
    }
    Key(525,EKeys::G);Key(534,EKeys::Nine);Key(542,EKeys::V);
    if(f==548)Check(!bTransit&&bMovie&&Page==9,TEXT("film restores the physical sunset"));
    Key(551,EKeys::V);
    if(f==560)Check(bTransit&&!bMovie&&IsSky()&&Orbital==1&&Unit->issued>=3,
        TEXT("moving sky and CPU resume after the film"));
    Key(564,EKeys::Z);Key(571,EKeys::R);Key(580,EKeys::J);
    if(f==590)Check(!bTransit&&Page==8&&!bAuto&&Unit->retired==1&&Unit->acc==93,TEXT("G, Z, R, J: second preset, first LDA bx=93"));
    Key(592,EKeys::Right);
    if(f==628)Check(IsSky()&&Orbital==2&&Sky.samples>=6&&Sky.back().actual[4]==128&&Sky.back().actual[5]==128,
        TEXT("preset three has a stationary central body"));
    Key(631,EKeys::F9);Key(640,EKeys::Three);Key(645,EKeys::A);Key(649,EKeys::One);Key(654,EKeys::Three);Key(658,EKeys::Tab);
    Key(663,EKeys::Two);Key(667,EKeys::Nine);Key(671,EKeys::Enter);
    if(f==635)Check(!IsSky()&&Page==4&&Program==5&&Sky.samples==0,TEXT("F9 detaches both orbit machines"));
    if(f==675){
        Operator=0;Speed=2;OpenView(1);Apply(K::Run);
    }
    if(f==868){
        Check(!bTransit&&Unit->direct&&Unit->out==42&&Relay.last==42&&Relay.arrived==3&&ReadDials()==42,
            TEXT("return to normal 13 + 29 and all three packets after projected suns"));
        Snap(TEXT("restore"));
    }
    if(f==878)Click(641,846,K::Film,1);
    if(f==882)Check(bSecond&&bMovie&&!bHold&&Sky.samples==1&&Memory&&Memory->Machine->out==42,
        TEXT("home button opens chapter two in its own machine"));
    Key(884,EKeys::SpaceBar);
    if(f==889)SavedTime=MovieTime;
    if(f==897)Check(bSecond&&bHold&&SavedTime==MovieTime&&Gate==2,TEXT("second chapter holds image and CPU"));
    Key(898,EKeys::X);
    if(f==909)Check(!bMovie&&!bHold&&!bSecond&&!Memory&&Unit->direct&&Unit->out==42&&Relay.last==42&&Page==1,
        TEXT("X returns to the unchanged terrace and answer"));
    Key(910,EKeys::Nine);Key(915,EKeys::B);Key(946,EKeys::SpaceBar);
    if(f==952){
        Check(IsSky()&&!bAuto&&bTwin&&Sky.samples>=5&&bTransit&&Page==9,TEXT("paired sky ready before X"));
        SavedTime=double(Unit->retired);
    }
    Key(953,EKeys::X);
    if(f==965)Check(bMovie&&bSecond&&Memory&&Memory->Sky.samples>=5&&Memory->Sky.samples!=Sky.samples&&
        Unit->field.read(224)==174,TEXT("X isolates both copies and restores the film seed"));
    Key(966,EKeys::Enter);
    if(f==975)Check(!bMovie&&!bSecond&&bTwin&&!bAuto&&Page==9&&bTransit&&IsSky()&&Sky.samples>=5&&double(Unit->retired)==SavedTime,
        TEXT("leave chapter two without losing the paused twin epoch"));
    if(f>=980)StudyTest(f-980);
}
void AQinMode::Profile()
{
    const double current=FPlatformTime::Seconds();
    const double ms=1000.*(current-LastStamp);
    LastStamp=current;
    int32 index=Frame-Warm;
    if(index==-125&&FParse::Param(FCommandLine::Get(),TEXT("QinProof")))Take(Run+TEXT("_viewport"));
    if(index<0)return;
    const int32 settle=95,span=PerfLength+settle;
    const int32 n=index/span,local=index%span;
    const TCHAR* groups[]={TEXT("terrace"),TEXT("flags"),TEXT("bits"),TEXT("cpu"),
        TEXT("court"),TEXT("flight"),TEXT("relay"),TEXT("crowd"),TEXT("turns"),TEXT("aisle"),TEXT("orbits"),TEXT("suns"),TEXT("twins"),TEXT("digits"),TEXT("pixels"),TEXT("adjacent"),TEXT("hands"),TEXT("handsClose")};
    if(index==0){
        int w=0,h=0;Driver->GetViewportSize(w,h);
        Report=FString::Printf(TEXT("Viewport=%d x %d\nSamples=%d\nWarm=%d\nSettle=%d\nDevice=%s\nOffscreen=%d\n"),
            w,h,PerfLength,Warm,settle,*GRHIAdapterName,FParse::Param(FCommandLine::Get(),TEXT("RenderOffscreen")));
        for(const TCHAR* name:{TEXT("r.ScreenPercentage"),TEXT("r.DynamicRes.OperationMode"),TEXT("r.FinishCurrentFrame"),TEXT("r.OneFrameThreadLag"),
                             TEXT("r.GTSyncType"),TEXT("r.VSync"),TEXT("t.MaxFPS"),TEXT("sg.ResolutionQuality"),TEXT("r.AntiAliasingMethod")}){
            if(auto* variable=IConsoleManager::Get().FindConsoleVariable(name))
                Report+=FString::Printf(TEXT("%s=%s\n"),name,*variable->GetString());
        }
        SaveReport(TEXT(".txt"));
        Report=TEXT("scenario,frame,sample,frame_ms,gpu_ms,ws_mb,geometry_instances,gm_ms,rebuild_ms\n");
        Report.Reserve(700*(PerfLength+settle));
        UE_LOG(LogTemp,Display,TEXT("QIN_PROFILE %d x %d frames=%d warm=%d settle=%d"),w,h,PerfLength,Warm,settle);
    }
    if(n>=UE_ARRAY_COUNT(groups)){
        SaveReport(TEXT(".csv"));
        UE_LOG(LogTemp,Display,TEXT("QIN_PROFILE done"));
        FPlatformMisc::RequestExit(false);return;
    }
    if(local==0){
        OpenView(FMath::Min(n+1,7));
        Speed=3;
        if(n==0||n==1||n==2)Apply(EQinCmd::Run);
        if(n==3)LoadProgram(3,true);
        if(n==4)MoveGallery(1);
        if(n==6){Speed=5;Survey(true);}
        if(n==7){OpenView(5);MoveGallery(14);}
        if(n==8)OpenView(1);
        if(n==9){OpenView(6);SelectedTile=29;}
        if(n>=10&&n<=12){Orbital=n==12?2:0;bTwin=n==12;OrbitSpeed=4;OpenView(n==11?9:8);LoadProgram(6,true);}
        if(n>=13&&n<=15){
            Speed=5;OpenView(3);Operator=0;Left=13;Right=29;LoadBench(true);OpenView(0);
            if(n==14)Apply(EQinCmd::Illustrate);
            if(n==15){FlagSpeed=5;Apply(EQinCmd::Banner,2);}
        }
        if(n==16||n==17){
            OpenView(3);Operator=0;Left=13;Right=29;Rig.rate=3;
            Apply(EQinCmd::Hands);
            if(n==17)Apply(EQinCmd::Seat,3);
        }
        Timing.Reset(PerfLength);
    }
    if(n==17&&Rig.phase==FHands::Working&&local%90==85)Apply(EQinCmd::Seat,-1);
    if(n==13&&local==span/2){Right=154;LoadBench(true);}
    if(n==15&&Flags.row==49)Apply(EQinCmd::NextRule);
    if(n==0&&local==span/2)LoadBench(true);
    if(n==2&&local%140==70){
        Left=qview::Wrap(Left+77,256);Right=qview::Wrap(Right+126,256);
        LoadBench(true);
    }
    if(n==5){
        // Independent of HMD, cursor, frame limiter and monitor. Worst case
        // includes rebuilding the terrain-facing instance sets while in flight.
        double s=double(local)/span;
        SetPose(FQinPose({30.+2560.*s,-715.+740.*s,49.+108.*s},FRotator(-12.-10.*s,25.-43.*s,0),69));
    }
    if(n==6&&!bProbing)Survey(true);
    if(n==8&&local%40==0){
        const int steps[]={1,2,3,4,5,6,7};
        OpenView(steps[(local/40)%7]);
    }
    if(n==9){
        double s=double(local)/span;
        SetPose(FQinPose({-6.+175.*s,.12,1.74},FRotator(1.,-27.+5.*s,0),64));
    }
    uint32 GpuCycles=RHIGetGPUFrameCycles();
    double gpu=FPlatformTime::ToMilliseconds(GpuCycles);
    if(local%60==0)SavedTime=double(FPlatformMemory::GetStats().UsedPhysical)/1048576.;
    int count=0;for(UInstancedStaticMeshComponent* comp:Regiments)if(comp)count+=comp->GetInstanceCount();
    Report+=FString::Printf(TEXT("%s,%d,%d,%.4f,%.4f,%.1f,%d,%.4f,%.4f\n"),groups[n],local,local>=settle,ms,gpu,SavedTime,count,Cost,BuildTime);
    if(local>=settle)Timing.Add(ms);
    if(local==span-1){
        Timing.Sort();
        const int last=Timing.Num()-1;
        UE_LOG(LogTemp,Display,TEXT("QIN_PERF %s median=%.3f p95=%.3f p99=%.3f max=%.3f"),groups[n],
            Timing[last/2],Timing[int(.95*last)],Timing[int(.99*last)],Timing[last]);
    }
}

void AQinMode::HandsTest(int32 f)
{
    using K=EQinCmd;
    struct Trial {int op,x,y,word,carry,mask;};
    static constexpr Trial tests[]={
        {0,13,29,42,0,0},{0,13,29,43,0,1},{1,13,29,240,0,0},
        {0,255,1,0,1,0},{2,181,76,4,0,0},{3,9,35,43,0,0},
        {4,169,101,204,0,0},{5,181,76,251,0,0},{6,173,0,82,0,0},
        {7,161,0,66,1,0},{8,161,0,80,1,0},{0,64,7,199,0,128}
    };
    const bool shortTest=FParse::Param(FCommandLine::Get(),TEXT("QinHandsQuick"));
    auto key=[&](int tick,FKey which){
        if(f==tick||f==tick+2)Driver->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),
                which,f==tick?IE_Pressed:IE_Released,FPlatformTime::Cycles64()));
    };
    auto snap=[&](const TCHAR* suffix){Take(Run+TEXT("_")+suffix);};
    auto setup=[&](){
        const auto t=tests[HandAttempt];
        Operator=t.op;Left=t.x;Right=t.y;Swap=HandAttempt==3||HandAttempt==6||HandAttempt==8;
        OpenView(3);LoadBench(false);Rig.rate=HandAttempt<1?1:3;
        if(HandAttempt>0){
            Apply(K::Hands);
            for(int i=0;i<8;++i)if(t.mask&(1<<i))Apply(K::Invert,i);
        }
    };
    if(f==0){
        if(Report.IsEmpty())Report=TEXT("result\tframe\ttest\n");
        HandTestPhase=HandAttempt=0;setup();HandCheckpoint=-1;
    }
    key(4,EKeys::P);key(10,EKeys::SpaceBar);key(21,EKeys::N);
    if(f==8)Check(Rig.active()&&Readers.Num()==15&&Speakers[0]->GetOwner()->IsHidden()&&Unit->ticks==0,
                  TEXT("P summons five physical trios and waits for cloth"));
    if(f==13)SavedTime=Now;
    if(f==19)Check(Rig.paused&&Now==SavedTime&&!Unit->ticks,TEXT("pause freezes hands, clock and packet state"));
    if(f>=23&&HandTestPhase==0&&Rig.locked&&Rig.paused){
        const auto& job=Rig.station;
        Check(Rig.reads==2&&!Unit->ticks&&job.y[0]==0&&job.y[1]==1&&job.y[2]<0&&job.y[3]<0&&job.y[4]<0,
              TEXT("N reads only the first XOR and AND pair. Sum gate still blocked."));
        HandTestPhase=1;HandCheckpoint=f;
    }
    if(HandTestPhase==1){
        const int d=f-HandCheckpoint;
        if(d==8)snap(TEXT("hands"));
        if(d==12)Apply(K::Seat,1);
        if(d==25){Check(Rig.paused&&Rig.seat==1&&Rig.reads==2,TEXT("individual gate view holds the measurement"));snap(TEXT("close"));}
        if(d==29){
            Apply(K::Seat,0);Apply(K::Invert,7);Apply(K::Invert,-1);
            Check(Rig.flips==129,TEXT("independent intervention switches at current and future sum flags"));
            Apply(K::Invert,0);Apply(K::Invert,7);Apply(K::Step);HandTestPhase=2;
        }
    }
    if(HandTestPhase==2&&Rig.paused&&Rig.reads==4){
        Check(Rig.tier==1&&!Unit->ticks&&Rig.station.y[2]==0&&Rig.station.y[3]==0,
              TEXT("S, H without an OR reading cannot commit a bit"));
        Apply(K::Step);HandTestPhase=3;
    }
    if(HandTestPhase==3&&Rig.paused&&Rig.reads==5){
        Check(Rig.station.y[4]==1&&!Unit->ticks&&Rig.station.matches(Unit->adder),
              TEXT("fifth measured flag enables the clock edge"));
        HandCheckpoint=f;HandTestPhase=4;
    }
    if(HandTestPhase==4){
        if(f-HandCheckpoint==8)snap(TEXT("all"));
        if(f-HandCheckpoint>=13&&f-HandCheckpoint<88){
            const int it=f-HandCheckpoint-13;
            if(it%15==0)Apply(K::Seat,1+it/15);
            if(it%15==12)Take(FString::Printf(TEXT("%s_station%d"),*Run,1+it/15));
        }
        if(f-HandCheckpoint==88){
            Apply(K::Seat,0);Apply(K::Pause);Apply(K::Faster,1);Apply(K::Faster,1);HandTestPhase=5;
        }
    }
    if(HandTestPhase==5&&HandAttempt==0&&Rig.phase==FHands::Passing&&Relay.cycles>=18){
        Apply(K::Pause);HandCheckpoint=f;HandTestPhase=6;SavedTime=Relay.cycles;
    }
    if(HandTestPhase==6){
        if(f-HandCheckpoint==5)Apply(K::Step);
        if(f-HandCheckpoint==14){
            Check(Rig.paused&&Relay.cycles==int(SavedTime)+1,TEXT("N advances one optical row"));
            snap(TEXT("handsline"));Apply(K::Pause);HandTestPhase=7;
        }
    }
    if(!HandShown&&HandAttempt>=1&&Rig.phase==FHands::Working&&Rig.station.bit==1&&Rig.locked){
        if(HandAttempt==1)snap(TEXT("intervention"));
        if(HandAttempt==6)snap(TEXT("handxor"));
        if(HandAttempt==7)snap(TEXT("handnand"));
        if(HandAttempt==10)snap(TEXT("handshift"));
        HandShown=true;
    }
    if((HandTestPhase==5||HandTestPhase==7)&&Rig.finished()){
        const auto t=tests[HandAttempt];
        bool found=Readers.Num()==Rig.count()*3&&Rig.reads==Rig.count()*8&&Rig.phase==FHands::Finish&&
            Unit->ticks==9&&Unit->out==t.word&&Unit->carry==t.carry&&Unit->zero==(t.word==0)&&
            Rig.expected==(t.word^t.mask)&&Rig.flips==t.mask&&Rig.dial==t.word&&Rig.decoded==t.word&&
            Relay.last==t.word&&Relay.cycles==51&&Relay.arrived==1&&!Relay.faults;
        Check(found,FString::Printf(TEXT("%d %s %d via %d bone reads. Flip mask %02X. Computed %d, north %d, dials %d, flags %d, expected %d"),
            t.x,qview::Short[t.op],t.y,Rig.reads,t.mask,Unit->out,Relay.last,Rig.dial,Rig.decoded,t.word));
        Apply(K::SaveReading);
        Check(Rig.journal.Num()==Rig.reads+55&&!Rig.saved.IsEmpty()&&IFileManager::Get().FileSize(*Rig.saved)>4000,TEXT("export measured heights, 50 field votes, panel and readback"));
        HandCheckpoint=f;HandTestPhase=8;
    }
    if(HandTestPhase==8){
        if(f-HandCheckpoint==18){
            if(HandAttempt==0)snap(TEXT("handsum"));
            if(HandAttempt==1)snap(TEXT("handerror"));
            if(HandAttempt==3)snap(TEXT("handzero"));
        }
        if(f-HandCheckpoint==21){
            Apply(K::Exit);
            Check(Page==3&&!Rig.active()&&Readers.IsEmpty()&&!Speakers[0]->GetOwner()->IsHidden()&&MeasuredFlip==tests[HandAttempt].mask&&Unit->out==tests[HandAttempt].word,
                  TEXT("exit preserves measured output and restores three original bearers"));
            ++HandAttempt;HandShown=false;
            if(HandAttempt<int(UE_ARRAY_COUNT(tests))&&(!shortTest||HandAttempt<2)){
                setup();HandTestPhase=5;
            }else HandTestPhase=9;
        }
    }
    if(HandTestPhase==9||f>14600||(HandTestPhase<5&&f>=480)){
        Check(HandTestPhase==9,FString::Printf(TEXT("hands test did not hang, completed %d sequences"),HandAttempt));
        Report+=FString::Printf(TEXT("checks=%d failures=%d\n"),Checks,Failures);
        SaveReport(TEXT(".tsv"));
        UE_LOG(LogTemp,Display,TEXT("QIN_TRIAL CHECKS=%d FAILURES=%d"),Checks,Failures);
        FPlatformMisc::RequestExit(false);
    }
}


// Exercises the same input, animation readers, movie clock and HUD as a player.
// Each of eleven takes runs for the full 80 seconds at 24 Hz; take 12 exits early.
void AQinMode::EdictTest()
{
    const int elapsed=Frame-Warm;
    if(elapsed<0)return;
    using K=EQinCmd;
    struct FTake {int index,a,b,answer;bool flip;};
    constexpr FTake list[]={
        {0,1,0,1,false},{0,1,0,0,true},{0,255,1,0,false},{1,226,173,53,false},
        {2,181,76,4,false},{3,9,35,43,false},{4,169,101,204,false},{5,181,76,251,false},
        {6,173,0,82,false},{7,161,0,66,false},{8,161,0,80,false},{0,13,29,42,false}};
    const int pass=elapsed/2000,f=elapsed%2000;
    if(pass>=UE_ARRAY_COUNT(list))return;
    const FTake test=list[pass];
    auto Key=[&](int at,FKey which){
        if(f==at||f==at+2)
            Driver->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),
                    which,f==at?IE_Pressed:IE_Released,FPlatformTime::Cycles64()));
    };
    auto Snap=[&](const TCHAR* part){Take(FString::Printf(TEXT("%s_%02d_%s"),*Run,pass,part));};
    auto Audit=[&](bool ok,const TCHAR* what){Check(ok,FString::Printf(TEXT("take %02d | %s"),pass,what));};
    if(f==0){
        if(!pass)Report=TEXT("result\tframe\ttest\n");
        OpenView(pass<2?1:3);
        if(pass>=2){Operator=test.index;Left=test.a;Right=test.b;LoadBench(false);}
        bFilmInfo=pass%2==0;
    }
    if(f==8&&(pass==0||pass==3))Snap(TEXT("before"));
    if(f==20){
        int width,height;Driver->GetViewportSize(width,height);
        const float scale=FMath::Min(width/1600.f,height/900.f);
        const float x=pass<2?868.f:1442.f;
        float px=pass<2?x*scale:x*scale+.5f*(width-1600.f*scale);
        float py=pass<2?float(height)-54.f*scale:110.f*scale;
        AQinOverlay* ui=Cast<AQinOverlay>(Driver->GetHUD());
        K cmd=K::None;int value=-1;
        Audit(ui&&ui->Hit(px,py,cmd,value)&&cmd==K::Edict,TEXT("command button hit"));
        if(pass==0||pass==3)Apply(cmd,value);
    }
    if(pass!=0&&pass!=3)Key(20,EKeys::Y);
    if(f==34)Audit(bMovie&&Edict.active&&bRiver&&Memory&&Edict.op==test.index&&Edict.left==test.a&&
        Edict.right==test.b&&bFilmInfo&&!Edict.sampled,TEXT("initial snapshot, inputs and captions"));
    Key(60,EKeys::SpaceBar);
    if(test.flip)Key(65,EKeys::I);
    if(f==71){
        Audit(bHold&&Edict.flip==test.flip&&!Unit->ticks&&MovieTime<1.8,TEXT("pause and optional intervention before clock"));
        if(pass==0)Snap(TEXT("paused"));
    }
    Key(76,EKeys::SpaceBar);
    if(pass==11){
        Key(108,EKeys::Escape);
        if(f==122){
            Audit(!Edict.active&&!bMovie&&!Memory&&!bHold&&Page==3&&Unit->direct&&
                Unit->field.read(240)==13&&Unit->field.read(241)==29&&!Unit->ticks&&!bFilmInfo,
                TEXT("cancel at gate restores prior machine exactly"));
            Report+=FString::Printf(TEXT("checks=%d failures=%d\n"),Checks,Failures);
            SaveReport(TEXT(".tsv"));
            UE_LOG(LogTemp,Display,TEXT("QIN_EDICT checks=%d failures=%d"),Checks,Failures);
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if(f==149&&pass<2)Snap(TEXT("order"));
    if(f==214)Audit(!bHold&&GateReady&&GateY==Edict.firstPin()&&!Unit->ticks,TEXT("opposite preflight XOR measured"));
    Key(234,EKeys::I);
    if(f==305){
        Audit(Edict.sampled&&Edict.flip==test.flip&&Edict.accepted()&&GateReady&&
            Unit->field.read(240)==(test.a^int(test.flip))&&Unit->field.read(241)==test.b&&
            Unit->ir==qview::Choices[test.index]&&!Unit->ticks&&GateTests==3,
            TEXT("actual XOR cloth read into A0 and late modification blocked"));
        if(pass<=3)Snap(TEXT("latch"));
    }
    Key(385,EKeys::H);
    if(f==399)Audit(!bFilmInfo,TEXT("hide live annotations"));
    Key(447,EKeys::H);
    if(f==832&&pass<=3)Snap(TEXT("bits"));
    if(f==1001)Audit(Edict.matches(*Unit)&&Unit->adder.y==test.answer&&!Unit->issued&&
        Unit->ticks==8&&qin::Edict::sumLine(Unit->field)==test.answer,TEXT("eight Sum vote lines, carry and suspended writeback"));
    if(f==1119&&!pass)Snap(TEXT("seed"));
    if(f==1478){
        Audit(GateTests==15&&Voyage.row==49&&Relay.arrived==0&&!Unit->issued,TEXT("50 rows and 3000 signal-dependent cells before transmission"));
        if(pass<4)Snap(TEXT("fractal"));
    }
    if(f==1575&&!pass)Snap(TEXT("relay"));
    if(f==1700)Audit(Relay.arrived==1&&!Relay.faults&&Relay.last==test.answer&&Unit->issued==1&&
        Unit->out==test.answer&&GateTests==31,TEXT("single word returned after 50 relays"));
    if(f==1856){
        Audit(Edict.active&&GateTests==127&&ReadDials()==test.answer&&Unit->zero==(test.answer==0),
            *FString::Printf(TEXT("op %d A %d B %d flip %d result %d, dials and full field match"),test.index,test.a,test.b,test.flip,test.answer));
        Snap(TEXT("answer"));
    }
    if(f==1984)Audit(!bMovie&&!Memory&&!bHold&&!Edict.active&&bFilmInfo==(pass%2==0)&&
        (pass<2?(Page==1&&Unit->out==42&&Relay.last==42&&Unit->issued==1):
                 (Page==3&&Operator==test.index&&Left==test.a&&Right==test.b&&!Unit->ticks&&!Unit->issued)),
        TEXT("caption preference and original computer restored"));
}

