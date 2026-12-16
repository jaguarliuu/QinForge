#include "QinMode.h"
#include "InputKeyEventArgs.h"
#include "GameFramework/PlayerController.h"
#include "QinOverlay.h"
void AQinMode::FlagCamera(int32 Which)
{
    FlagAngle=qview::Wrap(Which,4);
    switch(FlagAngle){
    case 0:SetPose(FQinPose({3000.,0.,9750.},FRotator(-89.99,0,0),74),true);break;
    case 1:SetPose(FQinPose({-3240.,0.,6750.},FVector(2580.,0.,0.),67),true);break;
    case 2:SetPose(FQinPose({-1187.,-433.,1070.},FVector(2981.,63.,0.),77),true);break;
    default:Select(1);break;
    }
}
void AQinMode::NextRuleRow()
{
    Flags.advance(Unit->field);
    if(!Flags.playing&&Flags.row==qin::Rows-1)Beat(EBeat::Seal,.41f);
    else if(!Flags.playing||Flags.row%4==0)Beat(EBeat::Stone,.24f,.88f+.012f*Flags.row);
}

void AQinMode::BannerTest(int32 f)
{
    using Flag=qin::Banner;
    using K=EQinCmd;
    auto Key=[&](int at,FKey key){
        if(f==at||f==at+2)Driver->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),key,
                                               f==at?IE_Pressed:IE_Released,FPlatformTime::Cycles64()));
    };
    auto reads=[this](int x,int y){return Unit->field.poll(y*60+x,qin::Wire::High);};
    if(f==0){
        if(Report.IsEmpty())Report=TEXT("result\tframe\ttest\n");
        OpenView(3);Left=13;Right=29;Operator=0;Speed=5;LoadBench(true);
    }
    Key(3,EKeys::Zero);
    if(f==9)Check(Page==0&&Flags.mode==0&&Relay.busy(),TEXT("0 opens the physical display while the word is in motion"));
    Key(13,EKeys::G);Key(19,EKeys::G);Key(22,EKeys::R);Key(26,EKeys::N);
    if(f==31){
        Check(Rules()&&!Flags.playing&&Flags.row==1&&reads(29,1)&&!reads(30,1)&&reads(31,1),TEXT("rule 90: the next row is 101"));
        Check(Relay.busy()&&!Relay.arrived,TEXT("the original optical line stays paused"));
    }
    Key(36,EKeys::Zero);
    if(f==116){
        int v=0;
        for(int bit=0;bit<8;++bit)v|=int(reads(50-bit*6,7))<<bit;
        Check(v==42&&ReadDials()==42&&!Relay.faults&&Relay.arrived==3,TEXT("resume original packets: 42 decoded from both ground and copper dials"));
        Check(reads(20,38)&&!reads(15,30)&&!reads(40,38)&&!reads(40,17)&&!reads(34,24)&&reads(37,24),
            TEXT("the 4 and the 2 are written into flag addresses"));
        Take(Run+TEXT("_digits"));
    }
    Key(120,EKeys::P);
    if(f==199)Check(Flags.mode==1&&Program==8&&Unit->issued>=20&&Relay.arrived>=3,TEXT("P loads the ROM plotting program"));
    if(f==326){
        bool same=true;
        for(int i=0;i<32;++i){
            int d=0;
            for(int k=0;k<8;++k)d=d*2+1-reads(7+(k+8*(i%2))*3,47-i/2*3);
            same=same&&d==Relay.received[i]&&d==Unit->field.table(qin::Byte(i));
        }
        Check(same&&Unit->retired==259&&Unit->ended()&&Relay.arrived==32&&!Relay.faults&&ReadDials()==254,
            TEXT("all 256 physical pixels agree with 32 ROM bytes after 259 instructions"));
        Take(Run+TEXT("_bitmap"));
    }
    Key(329,EKeys::G);
    if(f==442){
        Check(Rules()&&!Flags.playing&&Flags.row==49&&Flags.code==90,TEXT("the 50-row cellular field reaches a stable stop"));
        Take(Run+TEXT("_cells"));
    }
    Key(446,EKeys::B);Key(450,EKeys::T);
    if(f==472)Check(Flags.pair&&Flags.code==30&&Flags.row>=9&&reads(29,0)&&reads(30,0),TEXT("two participating seeds under rule 30"));
    if(f==474)Apply(K::TileRule,0);
    Key(477,EKeys::C);Key(480,EKeys::SpaceBar);
    if(f==486){
        Check(Flags.code==31&&FlagAngle==1&&!Flags.playing,TEXT("click changes bit 0 of the rule; C and pause survive a change of view"));
        int before=Flags.row;Apply(K::Overlook,1);
        Check(Flags.row==before&&FlagAngle==0&&!Flags.playing,TEXT("return without mutating the cellular field"));
    }
    Key(490,EKeys::K);
    if(f==495)Check(bMovie&&bRiver&&Memory&&Memory->Machine->field.read(240)==32&&Memory->Relay.last==254&&Unit->direct,
                    TEXT("uncut film owns a separate CPU and relay"));
    Key(497,EKeys::K);
    if(f==502)Check(!bMovie&&!Memory&&!bRiver&&Rules()&&Flags.code==31&&!Flags.playing&&reads(29,0)&&reads(30,0),
                    TEXT("K returns to both seeds of paused rule 31"));
    Key(504,EKeys::Four);
    if(f==510){
        bool blank=true;
        for(int i=0;i<qin::Units;++i)blank=blank&&Unit->field.poll(i,qin::Wire::High);
        Check(Page==4&&Program==8&&Unit->field.read(240)==32&&Relay.last==254&&blank,TEXT("end display: 3,000 carriers reclaimed, RAM and receiver preserved"));
        Take(Run+TEXT("_plotter"));
    }
    if(f>=515)HandsTest(f-515);
}

