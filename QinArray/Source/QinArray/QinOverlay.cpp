#include "QinOverlay.h"
#include "QinMode.h"
#include "QinSignalComponent.h"
#include "CanvasItem.h"
#include "Rendering/Texture2DResource.h"
#include "Engine/Engine.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Styling/CoreStyle.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Rendering/SlateRenderer.h"
#include "Framework/Application/SlateApplication.h"

namespace qi {
    const FLinearColor Rice(.992f,.89f,.691f,1), White(.98f,.965f,.91f,1),
        Gold(.957f,.588f,.229f,1), Pale(.698f,.635f,.521f,1),
        Quiet(.516f,.478f,.409f,1), India(.014f,.014f,.016f,.94f),
        Soft(.016f,.017f,.018f,.81f), Shell(.044f,.045f,.046f,.87f),
        Clay(.533f,.095f,.036f,1), Flame(.91f,.255f,.095f,1),
        Aqua(.376f,.799f,.673f,1), Rule(.725f,.578f,.393f,.42f);
    inline FString Dec(int v){return FString::FromInt(v);}
    inline FString Hex(int v){return FString::Printf(TEXT("%02X"),v&255);}
    inline FLinearColor Alpha(FLinearColor c,float a){c.A=a;return c;}
}
using namespace qi;
bool AQinOverlay::Hit(float X,float Y,K& Cmd,int32& Value)const
{
    for(int32 i=Buttons.Num()-1;i>=0;--i)if(Buttons[i].Contains(X,Y)){
        Cmd=Buttons[i].Cmd;Value=Buttons[i].Value;return true;
    }
    return false;
}
void AQinOverlay::Fill(float X,float Y,float A,float B,Ink Color)
{
    DrawRect(Color,X*S,Y*S,A*S,B*S);
}
void AQinOverlay::Stroke(float X,float Y,float A,float B,Ink Color,float T)
{
    DrawLine(X*S,Y*S,A*S,B*S,Color,FMath::Max(T*S,1.f));
}
void AQinOverlay::Edge(float X,float Y,float A,float B,Ink Color,float T)
{
    Stroke(X,Y,X+A,Y,Color,T);Stroke(X,Y+B,X+A,Y+B,Color,T);
    Stroke(X,Y,X,Y+B,Color,T);Stroke(X+A,Y,X+A,Y+B,Color,T);
}
void AQinOverlay::Shade(float X,float Y,float A,float B,float Dark,bool Reverse)
{
    // Smooth vertical falloff, one rasterization. Neighbouring spans share vertices.
    TArray<FCanvasUVTri> Tris;
    Tris.Reserve(20);
    auto ColorAt=[&](float f){
        float k=Reverse?f:1.f-f;
        return Ink(.0028f,.0031f,.0044f,Dark*k*k*(3.f-2.f*k));
    };
    for(int j=0;j<10;++j){
        float y0=S*(Y+B*(j*.1f)),y1=S*(Y+B*((j+1)*.1f));
        FCanvasUVTri a{},b{};
        a.V0_Pos=b.V0_Pos={S*X,y0};
        a.V1_Pos={S*(X+A),y0};
        a.V2_Pos=b.V1_Pos={S*(X+A),y1};
        b.V2_Pos={S*X,y1};
        a.V0_Color=b.V0_Color=a.V1_Color=ColorAt(j*.1f);
        a.V2_Color=b.V1_Color=b.V2_Color=ColorAt((j+1)*.1f);
        Tris.Add(a);Tris.Add(b);
    }
    FCanvasTriangleItem Piece(Tris,GWhiteTexture);
    Piece.BlendMode=SE_BLEND_Translucent;
    Canvas->DrawItem(Piece);
}
void AQinOverlay::Print(float X,float Y,const FString& String,float Size,Ink Color,int Align,int Face)
{
    if(String.IsEmpty()||Color.A<.005f)return;
    const int FontSize=FMath::Max(7,FMath::RoundToInt(Size*S*.84f));
    FSlateFontInfo Style=(Face==2&&Brush)?FSlateFontInfo(Brush,FontSize,FName("Regular")):
        FCoreStyle::GetDefaultFontStyle(Face==1?"Bold":"Regular",FontSize);
    const FVector2f Ext=FVector2f(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(String,Style));
    const float Tx=FMath::RoundToFloat(X*S-Ext.X*(Align==0?0.f:Align==1?.5f:1.f));
    const float Ty=FMath::RoundToFloat(Y*S-Ext.Y*.5f);
    FCanvasTextItem Item(FVector2D(Tx,Ty),FText::FromString(String),GEngine->GetLargeFont(),Color);
    Item.SlateFontInfo=Style;
    Item.EnableShadow(Ink(0,0,0,Color.A*.68),FVector2D(1.,1.));
    Canvas->DrawItem(Item);
}
bool AQinOverlay::Area(float X,float Y,float A,float B,K Cmd,int Value)
{
    FQinHotspot HitBox{FVector2D(X*S,Y*S),FVector2D((X+A)*S,(Y+B)*S),Cmd,Value};
    if(Cmd!=K::None)Buttons.Add(HitBox);
    return HitBox.Contains(MouseX,MouseY);
}
void AQinOverlay::Button(float X,float Y,float A,float B,const FString& String,K Cmd,int Value,bool Active,float Size,int Face)
{
    bool Hot=Area(X,Y,A,B,Cmd,Value);
    Fill(X,Y,A,B,Active?Ink(.36f,.062f,.024f,.96f):Hot?Ink(.189f,.118f,.060f,.94f):Soft);
    Edge(X,Y,A,B,Hot?Gold:Active?Flame:Alpha(Rule,.33f));
    Print(X+.5f*A,Y+B*.49f,String,Size,Hot?White:Active?Rice:Pale,1,Face);
}
void AQinOverlay::Seal(float X,float Y,float A)
{
    Fill(X,Y,A,A,Clay);
    Edge(X+3,Y+3,A-6,A-6,Rice,1.1f);
    for(float a:{-1.f,1.f}){
        float M=X+A*.5f;
        Stroke(M+a*A*.32f,Y+A*.23f,M+a*A*.062f,Y+A*.23f,Rice,1.7f);
        Stroke(M+a*A*.062f,Y+A*.23f,M+a*A*.062f,Y+A*.73f,Rice,1.6f);
        Stroke(M+a*A*.32f,Y+A*.22f,M+a*A*.32f,Y+A*.76f,Rice,1.6f);
        Stroke(M+a*A*.32f,Y+A*.74f,M+a*A*.19f,Y+A*.74f,Rice,1.6f);
        Stroke(M+a*A*.19f,Y+A*.74f,M+a*A*.19f,Y+A*.415f,Rice,1.6f);
    }
}
void AQinOverlay::Signal(float X,float Y,float A,int Value)
{
    bool Light=Value>=0&&((Value==0)!=D->Swap);
    Ink c=Value<0?Shell:Light?White:Ink(.002f,.002f,.002f,1);
    Fill(X,Y,A,A,c);
    Edge(X,Y,A,A,Value<0?Quiet:Pale);
    if(Value<0)Stroke(X+3,Y+A*.5,X+A-3,Y+A*.5,Quiet);
}


void AQinOverlay::DrawHUD()
{
    Super::DrawHUD();
    Buttons.Reset();
    if(!Canvas||!GetWorld()||!FSlateApplication::IsInitialized())return;
    D=Cast<AQinMode>(GetWorld()->GetAuthGameMode());
    if(!D||!D->Unit||!D->Driver||Canvas->ClipX<1||Canvas->ClipY<1)return;
    if(!Brush){
        Brush=MakeShared<FStandaloneCompositeFont>(FName("Regular"),
            FPaths::ProjectContentDir()/TEXT("Qin/Fonts/LXGWWenKai-Regular.ttf"),
            EFontHinting::Auto,EFontLoadingPolicy::LazyLoad);
    }
    S=FMath::Min(Canvas->ClipX/1600.f,Canvas->ClipY/900.f);
    W=Canvas->ClipX/S;H=Canvas->ClipY/S;
    MouseX=MouseY=-1;
    if(!D->bRecord&&!D->bAutoCapture&&!D->bProfile)D->Driver->GetMousePosition(MouseX,MouseY);
    if(D->bMovie){
        if(D->bRiver){
            const double t=D->MovieTime;
            if(D->Edict.active&&D->bFilmInfo)EdictText();
            const float density=float(1.-FMath::SmoothStep(0.,1.45,t)+FMath::SmoothStep(77.50,79.94,t));
            if(density>0)Fill(0,0,W,H,Ink(0,0,0,density));
        }else if(D->bSecond)EpochText();else Capture();
        return;
    }
    if(D->bQuiet||D->Study.IsValid())return;
    if(D->Rig.active()){HandsPage();return;}
    Top();
    switch(D->Page){
        case 0:BannerPage();break;
        case 1:HomePage();break;
        case 2:GatePage();break;
        case 3:BitPage();ConsoleBar();break;
        case 4:CodePage();ConsoleBar();break;
        case 7:RelayPage();ConsoleBar();break;
        case 8:SkyPage();break;
        case 9:HeavenPage();break;
        default:Tour();break;
    }
    Prompt();
}
void AQinOverlay::Top()
{
    const TCHAR* Tabs[]={TEXT("王台"),TEXT("三人门"),TEXT("八位阵"),TEXT("程序"),TEXT("观景"),TEXT("巡阵"),TEXT("传令"),TEXT("推星"),TEXT("天象"),TEXT("旗屏")};
    Shade(0,0,W,118,.93f);
    Seal(30,20,39);
    Print(83,38,TEXT("天 枢"),30,Rice,0,2);
    Print(178,40,TEXT("人列计算机"),15,Pale,0,2);
    Area(24,12,263,54,K::GoHome);
    float x=W*.5f-515;
    for(int n=1;n<=10;++n){
        const int p=n%10;
        float width=p==2||p==3?91.f:71.f;
        bool Hot=Area(x,13,width-2,51,K::View,p);
        bool Active=D->Page==p;
        if(Hot)Fill(x,13,width-2,51,Alpha(Clay,.40f));
        Print(x+7,41,Dec(p),13,Active?Gold:Quiet,0,1);
        Print(x+21,39,Tabs[n-1],18,Active?Rice:Hot?White:Pale,0,2);
        if(Active)Stroke(x+6,61,x+width-11,61,Gold,1.6f);
        x+=width;
    }
    struct Tool{const TCHAR* Key;const TCHAR* Label;K Cmd;int Span;};
    const Tool tools[]={{TEXT("V"),TEXT("观影"),K::Film,85},{TEXT("F"),TEXT("反色"),K::Facing,83},
        {TEXT("H"),TEXT("净屏"),K::ToggleHUD,83},{TEXT("M"),D->bMusic?TEXT("静音"):TEXT("开声"),K::Music,83},
        {TEXT("F1"),TEXT("帮助"),K::Help,88},{TEXT("Esc"),TEXT("退出"),K::Exit,87}};
    x=W-536.f;
    for(auto& t:tools){
        bool Hot=Area(x-6,16,t.Span-2,46,t.Cmd);
        Print(x,40,t.Key,14,Hot||t.Cmd==K::Film?Gold:Pale,0,1);
        Print(x+t.Span-17,39,t.Label,16,Hot?Gold:Rice,2,2);
        x+=t.Span;
    }
}
void AQinOverlay::HomePage()
{
    const auto& cpu=*D->Unit;
    const auto& line=D->Relay;
    const float x=W-621,y=H-234;
    Shade(0,H-200,W,200,.71f,true);
    Print(38,H-55,TEXT("六千米见方 · 三千万旗位"),19,Rice,0,2);
    Print(39,H-25,TEXT("60 × 50    /    每阵一万人"),13,Pale);
    Button(327,H-76,127,44,TEXT("K   万旗"),K::Film,2,false,18,2);
    Button(468,H-76,120,44,TEXT("V   天枢"),K::Film,0,false,18,2);
    Button(602,H-76,169,44,TEXT("X   一位之差"),K::Film,1,false,18,2);
    Button(785,H-76,166,44,TEXT("Y   发令  1 + 0"),K::Edict,0,true,18,2);
    Fill(x,y,585,197,Alpha(India,.89f));
    Stroke(x,y,x+585,y,Rule);
    Fill(x,y,54,3,Gold);
    const bool complete=cpu.direct?cpu.ended():cpu.issued>0;
    FString status=D->bAuto?TEXT("运算中"):!cpu.ended()?TEXT("待令"):line.busy()?TEXT("传令中"):TEXT("运算完成");
    Print(x+23,y+26,cpu.direct?TEXT("八 位 演 算"):FString(qview::Programs[D->Program]),16,Gold,0,2);
    if(D->MeasuredFlip)status=FString::Printf(TEXT("输出旗已干预     无干预参考  %d"),D->MeasuredRef);
    Print(x+157,y+26,status,14,D->MeasuredFlip?Gold:Pale,0,2);
    FString eq;
    if(!cpu.direct)eq=TEXT("OUT");
    else if(D->Single())eq=FString::Printf(TEXT("%s  %d"),qview::Short[D->Operator],D->Left);
    else eq=FString::Printf(TEXT("%d  %s  %d"),D->Left,qview::Short[D->Operator],D->Right);
    Print(x+21,y+71,eq,eq.Len()>11?25:31,White,0,1);
    Print(x+258,y+71,cpu.direct?TEXT("→"):TEXT("="),27,Pale,1);
    Print(x+317,y+69,complete?Dec(cpu.out):TEXT("…"),37,Gold,1,1);
    for(int j=0;j<8;++j)Signal(x+382+j*23,y+61,17,complete?qin::digit(cpu.out,7-j):-1);
    Stroke(x+22,y+103,x+563,y+103,Rule);
    for(int j=0;j<50;++j){
        float h=line.stages[j].serial?8.f:3.f;
        Fill(x+22+j*6.4f,y+124-h*.5f,4,h,h>4?Gold:line.arrived>0&&!line.busy()?Alpha(Aqua,.67f):Quiet);
    }
    FString heard=line.arrived?FString::Printf(TEXT("末端回读   %d"),int(line.last)):TEXT("末端等候");
    Print(x+562,y+124,heard,16,line.arrived?Aqua:Pale,2);
    Button(x+22,y+148,171,34,TEXT("Enter    重新发令"),K::Run,0,true,15);
    Button(x+204,y+148,171,34,TEXT("2    查看三人门"),K::View,2,false,15);
    Button(x+386,y+148,175,34,TEXT("3    改写输入"),K::View,3,false,15);
}
void AQinOverlay::GatePage()
{
    const bool unary=D->Gate==4;
    const float mid=W*.5f;
    float x=mid-537;
    Print(x-28,114,TEXT("G   切换逻辑门"),16,Rice,2);
    for(int i=0;i<7;++i){
        auto label=FString::Printf(TEXT("%s   %s"),qview::GateNames[i],qview::Gates[i]);
        Button(x+154*i,94,145,39,label,K::Gate,i,D->Gate==i,17,2);
    }
    Shade(0,H-183,W,183,.91f,true);
    for(int i=0;i<3;++i){
        bool raw=false;
        int flag=D->Speakers.IsValidIndex(i)&&D->Speakers[i]->ReadBit(raw)?int(raw==D->Swap):-1;
        const float cx=W*(i==0?.232f:i==1?.482f:.812f);
        const bool skip=unary&&i==1;
        const float y=H-149;
        bool Hot=Area(cx-96,y,192,49,i==0?K::GateA:i==1&&!unary?K::GateB:K::None);
        Fill(cx-96,y,192,49,Hot&&i<2&&!skip?Clay:India);
        Edge(cx-96,y,192,49,i==2&&D->GateReady?Aqua:Rule);
        Print(cx-76,y+24,i==0?TEXT("A   输入"):i==1?TEXT("B   输入"):TEXT("Y   输出"),17,i==2?Gold:Pale);
        if(!skip)Signal(cx+19,y+13,22,flag);
        Print(cx+64,y+24,skip?TEXT("待命"):flag<0?TEXT("…"):Dec(flag),skip?15:24,flag<0?Pale:White,1,1);
    }
    float y=H-57;
    Print(38,y,TEXT("A / B   翻旗"),17,White);
    Signal(182,y-9,18,0);Print(210,y,TEXT("0"),16,Pale);
    Signal(249,y-9,18,1);Print(276,y,TEXT("1"),16,Pale);
    const int n=unary?2:4;
    x=mid-n*84;
    for(int i=0;i<n;++i){
        const int pair=unary?2*i:i;
        bool active=pair==int(D->GateA)*2+(unary?0:int(D->GateB));
        bool tested=(D->TruthMask&(1<<pair))!=0;
        bool v=qview::Truth(D->Gate,pair&2,pair&1);
        FString input=unary?Dec(i):FString::Printf(TEXT("%d %d"),i>>1,i&1);
        Button(x,y-19,155,38,input+TEXT("    →    ")+Dec(v),K::Pair,pair,active,17);
        if(tested)Fill(x+1,y+16,153,3,Aqua);
        x+=168;
    }
    Print(x+13,y,TEXT("青线为实测相符"),14,Pale,0,2);
    Button(W-227,y-19,189,38,D->bTruth?TEXT("T    暂停验算"):TEXT("T    验算全表"),K::TruthLoop,0,D->bTruth,16);
}


void AQinOverlay::ConsoleBar()
{
    const float mid=W*.5f,y=H-83;
    const bool code=D->Page==4;
    const bool lab=D->Page==7;
    const bool paused=lab?!D->bProbing:!D->bAuto;
    Shade(0,y-58,W,141,.97f,true);
    float x=mid-(code?631:559);
    Button(x,y,157,47,TEXT("Enter   发令"),K::Run,0,paused,18);
    Button(x+169,y,158,47,paused?TEXT("空格   运行"):TEXT("空格   暂停"),K::Pause,0,!paused,17);
    Button(x+339,y,154,47,code?TEXT("N   单条指令"):lab?TEXT("N   传一排"):TEXT("N   走一步"),K::Step,0,false,17);
    if(code){Button(x+505,y,139,47,TEXT("J   微步"),K::Micro,0,false,17);x+=151;}
    Button(x+505,y,130,47,TEXT("R   复位"),K::Reset,0,false,17);
    Button(x+670,y,48,47,TEXT("−"),K::Faster,-1,false,24);
    Button(x+870,y,48,47,TEXT("+"),K::Faster,1,false,23);
    auto rate=FString::Printf(TEXT("%g %s / 秒"),qview::Rates[D->Speed],code?TEXT("指令"):lab?TEXT("排"):TEXT("步"));
    Print(x+794,y+23,rate,17,Rice,1);
    if(code&&D->IsSky())Button(x+950,y,161,47,TEXT("8   观测轨迹"),K::View,8,false,17);
    else Button(x+950,y,161,47,code?TEXT("3   八位阵"):TEXT("4   运行程序"),K::View,code?3:4,false,17);
}
void AQinOverlay::BitPage()
{
    const auto& cpu=*D->Unit;
    const auto& alu=cpu.adder;
    float m=W*.5f;
    const bool done=cpu.ended(), single=D->Single(), adder=qin::ripple(cpu.ir);
    const int bits=alu.bits;
    const int addr=FMath::Clamp(bits-1,0,7);
    const auto& last=alu.trace[addr];
    Shade(0,58,W,161,.67f);
    Fill(0,142,W,H-301,Ink(.002f,.003f,.005f,.24f));
    Print(m-628,110,TEXT("G   运算"),16,Rice,2);
    for(int i=0;i<9;++i)
        Button(m-604+106*i,90,98,42,qview::Short[i],K::Op,i,D->Operator==i,19,1);
    Button(m+369,90,172,42,TEXT("P    人列实算"),K::Hands,0,true,18,2);
    Button(m+556,90,172,42,TEXT("Y    万旗发令"),K::Edict,0,false,18,2);
    const float span=132.7f;
    for(int col=0;col<8;++col){
        int bit=7-col;
        float x=m+(col-3.5f)*span;
        Print(x,H*.5f-275,FString::Printf(TEXT("%d"),1<<bit),17,bit==addr&&bits>0?Gold:Pale,1,1);
        if(bits>0&&addr==bit&&!done){
            Fill(x-60,H*.5f-246,120,482,Alpha(Clay,.22f));
            Fill(x-60,H*.5f-246,120,3,Flame);
        }
    }
    for(int reg=0;reg<3;++reg){
        int value=D->Relay.getPanel(cpu.field,reg);
        const float y=H*.5f+(reg-1)*1.20f*span+3;
        bool disabled=single&&reg==1;
        bool input=reg!=2&&!disabled;
        float px=m-620;
        Fill(px-71,y-63,142,126,Soft);
        Print(px,y-35,reg==0?TEXT("A   输入"):reg==1?TEXT("B   输入"):TEXT("Y   输出"),17,reg==2?Gold:Pale,1);
        if(input){
            Button(px-52,y-12,104,53,Dec(value),K::Pick,reg,false,28,1);
        }else Print(px,y+12,disabled?TEXT("停用"):bits>0?Dec(value):TEXT("…"),disabled?17:29,disabled?Quiet:Gold,1,1);
        for(int col=0;col<8;++col){
            int bit=7-col;
            float x=m+(col-3.5f)*span;
            bool valid=!disabled&&(reg!=2||bit<bits);
            int f=valid?qin::digit(value,bit):-1;
            bool hot=input&&Area(x-62,y-70,124,140,K::Flip,reg*8+bit);
            Ink border=hot?White:reg==2&&valid?Aqua:Alpha(Rule,.6f);
            if(!valid)Fill(x-62,y-70,124,140,Alpha(India,.53f));
            if(hot)Fill(x-62,y-70,124,140,Alpha(Clay,.34f));
            Edge(x-62,y-70,124,140,border,hot?2:1);
            Fill(x-31,y-22,62,44,hot?Clay:India);
            if(valid)Signal(x-23,y-8,16,f);
            Print(x+(valid?11:0),y,valid?Dec(f):TEXT("·"),22,reg==2?Gold:White,1,1);
            if(adder&&reg==2&&valid){
                float bottom=y+56;
                Fill(x-36,bottom-12,72,24,Soft);
                Print(x,bottom,FString::Printf(TEXT("C  %d"),int(alu.trace[bit].cout)),14,alu.trace[bit].cout?Gold:Pale,1,1);
            }
        }
        if(input){
            Button(m+565,y-23,56,46,TEXT("−"),K::Change,-reg-1,false,22);
            Button(m+629,y-23,56,46,TEXT("+"),K::Change,reg+1,false,22);
        }
        if(reg==2){
            Fill(m+559,y-54,136,108,Soft);
            Print(m+627,y-28,D->Operator==1?TEXT("借位"):D->Operator==0?TEXT("进位"):D->Operator>=7?TEXT("移出位"):TEXT("零标志"),16,Pale,1);
            int v=D->Operator==1?!cpu.carry:D->Operator==0||D->Operator>=7?cpu.carry:cpu.zero;
            Print(m+627,y+15,done?Dec(v):TEXT("…"),28,done&&v?Gold:Rice,1,1);
        }
    }
    float y=H*.5f+294;
    Fill(m-694,y-40,1388,76,India);
    Print(m-669,y-12,TEXT("A / B   输入十进制"),16,Pale);
    Print(m-669,y+13,TEXT("范围  0 – 255"),14,Quiet);
    FString detail=adder?(D->Operator==1?TEXT("补码减法    A + 非 B + 1    ·    C 为进位"):TEXT("全加器    A + B + 进位    ·    从最低位开始")):TEXT("从最低位开始，逐位运算");
    if(bits>0){
        if(adder)detail=FString::Printf(TEXT("第 %d 位     %d + %d + %d    →    %d       进位  %d"),addr,int(last.a),int(last.eff),int(last.cin),int(last.out),int(last.cout));
        else detail=FString::Printf(TEXT("第 %d 位      %s     →     %d"),addr,qview::Short[D->Operator],int(last.out));
    }
    if(D->MeasuredFlip)detail=FString::Printf(TEXT("曾反举    %s      无干预参考    %d"),*qview::Bits(D->MeasuredFlip),D->MeasuredRef);
    Print(m-398,y,detail,19,D->MeasuredFlip?Gold:Rice);
    const TCHAR* status=done?TEXT("已写回"):bits==8?TEXT("待写回"):TEXT("运算");
    Print(m+259,y,FString::Printf(TEXT("%s    %d / 8"),status,bits),17,done?Aqua:Pale,2);
    FString eq=single?FString::Printf(TEXT("%s  %d"),qview::Short[D->Operator],D->Left):
        FString::Printf(TEXT("%d  %s  %d"),D->Left,qview::Short[D->Operator],D->Right);
    Print(m+670,y,eq+TEXT("   →   ")+(done?Dec(cpu.out):TEXT("…")),23,Gold,2,1);
}

void AQinOverlay::CodePage()
{
    const auto& cpu=*D->Unit;
    float m=W*.5f, y=H*.5f-290;
    float x=m-571;
    for(int i=0;i<7;++i){
        FString title=i==5?TEXT("F9    自编竹简"):qview::Programs[i];
        Button(x+i*164,90,154,43,i==6?TEXT("8    三星推演"):title,i==5?K::Reload:i==6?K::View:K::Program,i==6?8:i,D->Program==i,18,2);
    }
    Print(x-28,112,TEXT("G   切换程序"),16,Rice,2);
    Button(m+577,90,190,43,TEXT("E    书写指令"),K::Write,0,D->Program==7,18,2);
    x=32;
    const float rx=W-440;
    Fill(x,y,353,546,India);
    Stroke(x,y,x+353,y,Gold,1.2f);
    Print(x+21,y+36,qview::Programs[D->Program],25,Rice,0,2);
    Print(x+332,y+36,qview::Stages[int(cpu.phase)],17,cpu.ended()?Gold:Aqua,2);
    Print(x+21,y+74,qview::Objectives[D->Program],16,Pale);
    Stroke(x+20,y+106,x+333,y+106,Rule);
    Print(x+21,y+134,TEXT("地址"),14,Quiet);
    Print(x+98,y+134,TEXT("操作码"),14,Quiet);
    Print(x+238,y+134,TEXT("操作数"),14,Quiet);
    const int highlight=cpu.phase==qin::Phase::Fetch?cpu.pc:cpu.cur;
    const int first=FMath::Clamp(highlight/2-3,0,119)*2+(highlight&1);
    for(int i=0;i<9;++i){
        int p=first+2*i;
        int op=cpu.field.read(p), arg=cpu.field.read((p+1)&255);
        auto cmd=qin::Op(op);
        bool valid=op<int(qin::Op::Count);
        bool focus=p==highlight;
        float v=y+170+i*32;
        bool hot=Area(x+15,v-15,323,30,K::Inspect,p);
        if(focus||hot)Fill(x+15,v-15,323,30,focus?Clay:Shell);
        Print(x+22,v,Hex(p),16,focus?White:Quiet);
        Print(x+98,v,valid?qview::Name(cmd):TEXT("???"),17,focus?White:Pale,0,1);
        bool ref=qin::memory(cmd)||cmd==qin::Op::STA||(cmd>=qin::Op::JMP&&cmd<=qin::Op::JNC);
        if(valid&&qin::requiresArg(cmd))Print(x+238,v,ref?TEXT("@")+Hex(arg):Dec(arg),17,focus?White:Gold);
    }
    Stroke(x+20,y+458,x+333,y+458,Rule);
    Print(x+21,y+486,FString::Printf(TEXT("PC    %02X       ACC    %3d      C  %d      Z  %d"),cpu.pc,cpu.acc,cpu.carry,cpu.zero),16,Rice);
    Print(x+21,y+519,FString::Printf(TEXT("指令   %llu      /      微步   %llu"),cpu.retired,cpu.ticks),15,Pale);
    Fill(rx,y,408,546,India);
    Stroke(rx,y,rx+408,y,Gold,1.2f);
    Print(rx+22,y+35,TEXT("存储阵"),25,Rice,0,2);
    Print(rx+384,y+36,TEXT("RAM   /   256 B"),16,Pale,2);
    int chosen=D->InspectCell;
    const float stride=21.f,ox=rx+58,oy=y+100;
    for(int i=0;i<16;++i){
        auto label=Hex(i).Right(1);
        Print(ox+i*stride,y+74,label,12,Quiet,1,1);
        Print(rx+27,oy+i*stride,label,12,Quiet,1,1);
    }
    for(int n=0;n<256;++n){
        float u=ox+n%16*stride, v=oy+n/16*stride;
        int value=cpu.field.read(n);
        bool sel=n==chosen, active=n==cpu.active();
        bool over=Area(u-10,v-10,20,20,K::Inspect,n);
        Fill(u-10,v-10,20,20,sel?Clay:over?Alpha(Gold,.6f):active?Alpha(Aqua,.32f):value?Shell:Alpha(Shell,.34f));
        if(active||sel||over)Edge(u-10,v-10,20,20,over?Gold:sel?Flame:Aqua);
        Print(u,v,Hex(value),11,sel?White:active?Aqua:value?Rice:Quiet,1);
    }
    int val=cpu.field.read(chosen);
    Stroke(rx+20,y+448,rx+386,y+448,Rule);
    Print(rx+22,y+477,TEXT("@")+Hex(chosen),20,Gold,0,1);
    Print(rx+135,y+477,TEXT("0x")+Hex(val),19,White,1);
    Print(rx+260,y+477,Dec(val),19,White,2);
    for(int j=0;j<8;++j){
        bool hot=Area(rx+264+j*16,y+462,16,32,K::Rewrite,7-j);
        Signal(rx+266+j*16,y+471,12,qin::digit(val,7-j));
        if(hot)Edge(rx+264+j*16,y+468,16,18,Gold);
    }
    Print(rx+22,y+519,TEXT("点旗位改写，空格继续"),14,Pale,0,2);
    Button(rx+229,y+500,157,36,TEXT("L   看此存储阵"),K::Zoom,0,false,16);
    x=m-233;
    Fill(x,y+8,415,46,Soft);
    Print(x+18,y+31,TEXT("内圈   952   计算阵"),16,Rice);
    Print(x+397,y+31,TEXT("外围   2048   存储阵"),16,Pale,2);
    const auto& line=D->Relay;
    Fill(x,y+486,415,60,India);
    Print(x+18,y+516,TEXT("传令"),16,Gold,0,2);
    for(int i=0;i<50;++i){
        float h=line.stages[i].serial?15.f:5.f;
        Fill(x+81+i*4.2f,y+516-h*.5f,3.f,h,h>6?Gold:Quiet);
    }
    Print(x+397,y+516,FString::Printf(TEXT("%d / %d"),line.arrived,line.sent),16,Pale,2);
    y+=563;
    Fill(32,y,W-64,74,India);
    Print(55,y+37,TEXT("OUT"),17,Quiet,0,1);
    Print(173,y+37,cpu.issued?Dec(cpu.out):TEXT("…"),27,Gold,2,1);
    Stroke(206,y+14,206,y+61,Rule);
    auto n=FMath::Min(uint64(16),uint64(cpu.issued));
    for(uint64 j=0;j<n;++j)
        Print(253+63*j,y+37,Dec(cpu.history[(cpu.issued-n+j)%16]),17,j==n-1?Gold:Pale,1);
    Stroke(W-300,y+14,W-300,y+61,Rule);
    Print(W-270,y+37,TEXT("末端回读"),16,Pale);
    Print(W-61,y+37,line.arrived?Dec(line.last):TEXT("…"),24,Aqua,2,1);
}
void AQinOverlay::Tour()
{
    Shade(0,H-149,W,149,.86f,true);
    if(D->Page==5){
        Print(42,H-57,FString::Printf(TEXT("%02d   /   %02d"),D->Gallery+1,int(UE_ARRAY_COUNT(qview::Walk))),17,Gold);
        Print(178,H-57,qview::Walk[D->Gallery].Label,32,Rice,0,2);
        if(D->Angle==31){
            const int value=D->ReadDials();
            FString state=D->Relay.arrived==0?TEXT("等待北端收信"):value<0?TEXT("翻板转动中"):
                qview::Bits(value)+TEXT("      /      ")+Dec(value);
            Print(W*.5f,H-56,TEXT("北端回读      ")+state+TEXT("        ·        Enter 重跑"),18,Gold,1,2);
        }else Print(W*.5f,H-56,TEXT("左右方向键切换景别     ·     H  隐藏界面"),17,Pale,1,2);
        Button(W-314,H-79,128,45,TEXT("上一景"),K::Detail,-1,false,18,2);
        Button(W-174,H-79,132,45,TEXT("下一景"),K::Detail,1,false,18,2);
        Button(307,H-77,157,43,TEXT("L   从此巡阵"),K::Zoom,0,false,16);
    }else{
        SurveyTile();
        Print(38,H-55,TEXT("巡 阵"),27,Gold,0,2);
        Print(161,H-54,TEXT("WASD  移动    右键转向    Q / E  升降    滚轮调速    Shift  加速    Ctrl  慢行    Tab 换位    Home  归位"),16,Rice);
        Print(W-42,H-55,FString::Printf(TEXT("高度  %.0f m     速度  %.0f m/s"),D->Pose.Position.Z/100.,D->FlightSpeed),16,Pale,2);
    }
}



void AQinOverlay::Prompt()
{
    float mx=W*.5f,my=H*.5f;
    if(D->Editing>=0||D->bMenu||D->bExit){
        Buttons.Reset();
        Fill(0,0,W,H,Ink(.003f,.004f,.005f,.70f));
        if(D->bExit){
            Fill(mx-268,my-123,536,246,India);
            Stroke(mx-268,my-123,mx+268,my-123,Gold);
            Print(mx,my-63,TEXT("离开王台？"),31,Rice,1,2);
            Print(mx,my-7,TEXT("当前寄存器和阵列状态将清空。"),17,Pale,1,2);
            Button(mx-218,my+43,203,45,TEXT("Esc    返回"),K::Resume,0,true,18);
            Button(mx+15,my+43,203,45,TEXT("Enter    退出"),K::Stop,0,false,18);
        }else if(D->bMenu){
            float x=mx-420,y=my-336;
            Fill(x,y,840,672,India);
            Edge(x,y,840,672,Rule);
            Seal(x+36,y+34,45);
            Print(x+106,y+56,TEXT("天枢   ·   阵图"),30,Rice,0,2);
            Print(x+798,y+56,TEXT("F1   /   Esc    返回"),16,Pale,2);
            Stroke(x+36,y+106,x+804,y+106,Rule);
            struct Section{const TCHAR* Name; const TCHAR* Body;};
            const Section parts[]={
                {TEXT("王台"),TEXT("Enter 发令。Y 演算 1 + 0，开场按 I 改一旗，H 净屏。")},
                {TEXT("三人门"),TEXT("A、B 换旗。G 选门。T 跑完整真值表，待旗面升稳后读数。")},
                {TEXT("八位阵"),TEXT("A、B 改数，G 换算式，N 逐位，P 人列实算，Y 万旗发令。")},
                {TEXT("程序"),TEXT("E 写指令。G 选程序，N 单步，J 微步。F9 装入 user.qin，L 看阵。")},
                {TEXT("观景"),TEXT("方向键切换二十处机位，L 从当前机位巡阵，H 隐藏界面。")},
                {TEXT("巡阵"),TEXT("WASD 移动。点方阵后 L 俯瞰、Tab 换位、B 改写存储、C 关闭。")},
                {TEXT("传令"),TEXT("G 选择干扰强度。左右键选位，上下键翻位。N 传至下一排。")},
                {TEXT("推星"),TEXT("G 换初值。B 翻转一位，灰线显示对照轨迹。N 推一步，4 查看指令。")},
                {TEXT("天象"),TEXT("Z 切换星图与天象。C 换机位，空格定格，H 净屏。")},
                {TEXT("旗屏"),TEXT("G 切换回读、点阵、邻阵推演。P 运行绘图程序，C 换机位。")}
            };
            for(int i=0;i<UE_ARRAY_COUNT(parts);++i){
                float v=y+129+i*38.f;
                Button(x+36,v-18,143,36,Dec((i+1)%10)+TEXT("    ")+parts[i].Name,K::View,(i+1)%10,(i+1)%10==D->Page,18,2);
                Print(x+207,v,parts[i].Body,17,White,0,2);
            }
            Stroke(x+36,y+510,x+804,y+510,Rule);
            Print(x+40,y+542,TEXT("Enter  重算       空格  运行 / 暂停       R  复位       − / +  调速       F  反转旗色"),16,Pale);
            Print(x+40,y+599,TEXT("V  天枢    X  一位之差    K  万旗      空格暂停，Esc 返回。"),16,Pale,0,2);
            Button(x+595,y+577,207,46,TEXT("回到现场"),K::Resume,0,true,19,2);
        }else{
            float x=mx-271,y=my-233;
            Fill(x,y,542,466,India);Edge(x,y,542,466,Rule);
            Print(x+40,y+48,D->Editing?TEXT("改写  B"):TEXT("改写  A"),27,Rice,0,2);
            Print(x+500,y+48,TEXT("输入 0 – 255     /     Tab 切换"),16,Pale,2);
            Fill(x+40,y+88,460,82,Shell);
            Print(x+271,y+127,D->Entry.IsEmpty()?Dec(D->Editing?D->Right:D->Left):D->Entry,42,D->Entry.IsEmpty()?Quiet:Gold,1,1);
            for(int i=0;i<10;++i){
                int val=(i+1)%10;
                Button(x+40+(i%5)*94,y+192+(i/5)*62,84,51,Dec(val),K::Digit,val,false,20);
            }
            Button(x+40,y+333,133,48,TEXT("退格"),K::Erase,0,false,17);
            Button(x+182,y+333,133,48,TEXT("Esc   取消"),K::Cancel,0,false,17);
            Button(x+324,y+333,176,48,TEXT("Enter   写入"),K::Enter,0,true,17);
            Print(mx,y+421,TEXT("写入后按 Enter 发令，或按 N 单步计算"),16,Pale,1,2);
        }
    }
    if(D->TipLife>0&&!D->bMenu&&!D->bExit){
        float v=D->Editing>=0?my+288:H-119;
        if(D->Page==1||D->Page==2)v=H-221;
        if(D->Page==3||D->Page==4)v=H-224;
        Fill(mx-307,v-20,614,42,India);
        Print(mx,v,D->Tip,17,Gold,1);
    }
}

void AQinOverlay::RelayPage()
{
    const auto& exp=D->Probe;
    const auto& bus=D->Relay;
    const float x=38,y=H*.5f-303,rx=W-432;
    const bool received=bus.arrived>0;
    const bool fail=bus.faults>0;
    const TCHAR* modes[]={TEXT("各阵照常传递"),TEXT("一人错旗"),TEXT("一阵错旗"),TEXT("同一位全体错旗")};
    Fill(x,y,394,606,India);
    Fill(rx,y,394,606,India);
    Stroke(x,y,x+394,y,Gold,1.3f);Stroke(rx,y,rx+394,y,Gold,1.3f);
    Print(x+27,y+44,TEXT("发令台"),27,Rice,0,2);
    Print(x+365,y+44,TEXT("点击下方旗位改数"),15,Pale,2,2);
    Print(x+28,y+110,Dec(exp.input),42,White,0,1);
    Print(x+365,y+110,TEXT("0x")+Hex(exp.input),23,Pale,2);
    for(int j=0;j<8;++j){
        int b=7-j;float u=x+29+j*43;
        int val=qin::digit(exp.input,b);
        bool hot=Area(u,y+161,37,78,K::Alter,b);
        if(hot||exp.bit==b)Fill(u,y+161,37,78,hot?Clay:Shell);
        if(exp.bit==b)Edge(u,y+161,37,78,Gold);
        Signal(u+7,y+171,23,val);
        Print(u+18,y+215,Dec(val),18,exp.bit==b?Gold:Pale,1,1);
    }
    Stroke(x+26,y+262,x+368,y+262,Rule);
    Print(x+27,y+297,TEXT("第 25 排干扰"),19,Rice);
    Print(x+364,y+297,TEXT("G    切换"),15,Quiet,2);
    for(int j=0;j<4;++j)
        Button(x+28,y+331+j*53,337,43,modes[j],K::Probe,j,exp.example==j,18,2);
    Print(x+27,y+571,TEXT("默认传递上一次的计算结果"),15,Quiet,0,2);
    Print(rx+27,y+44,TEXT("第 25 排"),24,Rice,0,2);
    Print(rx+365,y+44,TEXT("左右键选干扰位"),15,Pale,2,2);
    for(int j=0;j<8;++j)Button(rx+27+j*43,y+84,37,36,Dec(7-j),K::Watch,7-j,exp.bit==7-j,16);
    const TCHAR* labels[]={TEXT("错旗数"),TEXT("仍读对的方阵"),TEXT("表决后数值")};
    FString show[]={Dec(exp.flipped),Dec(exp.plurality)+TEXT(" / ")+Dec(exp.total),Dec(exp.local)};
    for(int j=0;j<3;++j){
        Print(rx+28,y+171+j*44,labels[j],17,Pale,0,2);
        Print(rx+365,y+171+j*44,exp.sampled?show[j]:TEXT("…"),21,exp.sampled&&exp.local!=exp.input?Flame:Rice,2,1);
    }
    Stroke(rx+26,y+304,rx+368,y+304,Rule);
    Print(rx+28,y+352,TEXT("末端回读"),24,Rice,0,2);
    Print(rx+365,y+351,received?(fail?TEXT("数值改变"):TEXT("与源数相符")):TEXT("等候"),17,received?(fail?Flame:Aqua):Pale,2,2);
    Print(rx+28,y+420,received?Dec(bus.last):TEXT("…"),42,received?(fail?Flame:Aqua):Quiet,0,1);
    for(int j=0;j<8;++j){
        float u=rx+29+j*43;
        int f=received?qin::digit(bus.last,7-j):-1;
        Signal(u+7,y+479,23,f);
        if(received)Print(u+18,y+526,Dec(f),18,f!=qin::digit(exp.input,7-j)?Flame:Pale,1,1);
    }
    Print(rx+27,y+571,TEXT("先在每阵表决，再按阵数表决"),15,Quiet,0,2);
    const float cx=W*.5f,cy=H*.5f;
    const float size=1600.f*3000.f/(9750.f*FMath::Tan(FMath::DegreesToRadians(37.f)));
    const float top=cy-size*.5f,bot=cy+size*.5f,start=cx-size*.5f;
    Edge(start,top,size,size,Rule);
    for(int j=0;j<50;++j){
        float v=bot-size*(j+.5f)/50;
        bool done=j<exp.hop;
        Fill(start-12,v-2,6,4,done?Gold:Quiet);
        Fill(start+size+6,v-2,6,4,done?Gold:Quiet);
        if(j==24){
            for(int k=0;k<60;++k)if(qin::Dispatch::lane(k)==exp.bit)
                Edge(start+k*size/60,v-size/100,size/60,size/50,exp.sampled?Flame:Gold,1.3f);
        }
    }
    if(exp.hop>0){
        float v=bot-size*exp.hop/50;
        Edge(start,v,size,size/50,received?(fail?Flame:Aqua):Gold,1.6f);
    }
    Print(cx,top-24,TEXT("北   ·   收信"),19,Rice,1,2);
    Fill(cx-216,bot-40,432,40,India);
    Print(cx,bot-20,FString::Printf(TEXT("南   ·   发信          第  %02d / 50  排       %d m"),exp.hop,120*exp.hop),16,Rice,1);
}

void AQinOverlay::Capture()
{
    const double t=D->MovieTime;
    const float xmid=W*.5f,ymid=H*.5f;
    auto ramp=[t](double a,double b){return float(FMath::SmoothStep(a,b,t));};
    auto show=[&](double a,double b,double rise=.41){return ramp(a,a+rise)*(1.f-ramp(b-rise,b));};
    auto alpha=[](Ink color,float amount){color.A*=amount;return color;};
    const auto& processor=*D->Unit;
    const auto& line=D->Relay;
    const float fade=1.f-show(0.,79.95,1.36);
    auto flag=[&](float x,float y,float w,int value,float opacity){
        Ink fill=value==0?White:value==1?Ink(.001f,.001f,.001f,1.f):Soft;
        Fill(x,y,w,w,alpha(fill,opacity));
        Edge(x,y,w,w,alpha(Pale,opacity));
    };
    if(D->bFilmInfo){
        float a=show(6.79,11.78,.72);
        if(a>.001f){
            float x=W*.80f,y=H*.24f;
            Print(x,y,TEXT("天  枢"),72,alpha(Rice,a),1,2);
            Stroke(x-109,y+60,x+104,y+60,alpha(Gold,a),1.3f);
            Fill(x-4,y+56,8,8,alpha(Clay,a));
            Print(x,y+97,TEXT("人   列   计   算   机"),21,alpha(White,a),1,2);
        }
        a=show(23.35,27.93);
        if(a>.001f){
            float y=H-88;
            Shade(0,H-239,W,239,.79f*a,true);
            flag(xmid-179,y-11,22,0,a);
            flag(xmid+48,y-11,22,1,a);
            Print(xmid-140,y,TEXT("白旗   零"),23,alpha(Rice,a),0,2);
            Print(xmid+86,y,TEXT("黑旗   壹"),23,alpha(Rice,a),0,2);
            Stroke(xmid-12,y,xmid+10,y,alpha(Gold,a));
        }
        a=show(33.04,40.96,.32);
        if(a>.001f){
            Shade(0,H-211,W,211,.94f*a,true);
            for(int j=0;j<3;++j){
                bool white=false;
                int value=D->Speakers.IsValidIndex(j)&&D->Speakers[j]->ReadBit(white)?int(!white):-1;
                float u=W*(j==0?.232f:j==1?.48f:.813f),y=H-109;
                flag(u-29,y-9,18,value,a);
                Print(u+13,y,value<0?TEXT("…"):Dec(value),25,alpha(j==2?Gold:Rice,a),1,1);
            }
            auto title=D->Gate==2?TEXT("异 或    /    求和位"):TEXT("与    /    进位");
            Print(xmid,H-45,title,21,alpha(White,a),1,2);
            Stroke(xmid-213,H-45,xmid-132,H-45,alpha(Rule,a));
            Stroke(xmid+132,H-45,xmid+213,H-45,alpha(Rule,a));
        }
        a=show(42.53,46.40,.62);
        if(a>.001f){
            float x=W*.767f,y=H*.802f;
            Shade(0,H-329,W,329,.75f*a,true);
            Print(x,y-48,TEXT("发   令"),22,alpha(Gold,a),1,2);
            Print(x,y+14,FString::Printf(TEXT("%d    +    %d"),processor.field.read(240),processor.field.read(241)),38,alpha(Rice,a),1);
            Stroke(x-183,y+14,x-118,y+14,alpha(Gold,a));
            Stroke(x+118,y+14,x+183,y+14,alpha(Gold,a));
        }
        a=show(50.51,60.49,.41);
        if(a>.001f){
            const int bits=processor.adder.bits;
            Shade(0,0,W,310,.94f*a);Shade(0,H-289,W,289,.94f*a,true);
            Fill(0,0,W,H,alpha(Ink(.017f,.011f,.008f,.32f),a));
            float pitch=132.7f;
            float side=xmid-611;
            Print(xmid,ymid-344,TEXT("八  位  加  法"),29,alpha(Rice,a),1,2);
            Stroke(xmid-304,ymid-344,xmid-148,ymid-344,alpha(Rule,a));
            Stroke(xmid+148,ymid-344,xmid+304,ymid-344,alpha(Rule,a));
            for(int r=0;r<3;++r){
                const int word=line.getPanel(processor.field,r);
                const float y=ymid+(r-1)*1.2f*pitch+3;
                Fill(side-41,y-32,82,64,alpha(Soft,a));
                Print(side,y,r!=2||bits>0?Dec(word):TEXT("…"),30,alpha(r==2?Gold:Rice,a),1,1);
                Print(xmid+593,y,r==1?TEXT("+"):r==2?TEXT("="):TEXT(""),33,alpha(Gold,a),1);
                for(int j=0;j<8;++j){
                    const int bit=7-j;
                    const float x=xmid+(j-3.5f)*pitch;
                    const float alpha1=r<2||bit<bits?a:0.f;
                    const bool lit=bits>0&&bit==bits-1&&!processor.ended();
                    if(lit)Fill(x-60,y-72,120,144,alpha(Clay,.28f*a));
                    if(!alpha1)Fill(x-60,y-72,120,144,alpha(India,.66f*a));
                    const auto lineInk=alpha(lit?Gold:Rule,a);
                    for(int sx:{-1,1})for(int sy:{-1,1}){
                        Stroke(x+sx*61,y+sy*72,x+sx*43,y+sy*72,lineInk,1.4f);
                        Stroke(x+sx*61,y+sy*72,x+sx*61,y+sy*55,lineInk,1.4f);
                    }
                    if(alpha1>0){
                        Fill(x-27,y-26,54,52,alpha(India,.9f*a));
                        Print(x,y,Dec(qin::digit(word,bit)),28,alpha(r==2?Gold:White,a),1,1);
                    }
                }
            }
            float y=ymid+341;
            if(!processor.ended()&&bits){
                const auto& b=processor.adder.trace[bits-1];
                Print(xmid,y,FString::Printf(TEXT("第 %d 位      %d + %d + %d     =     %d        进位  %d"),
                    bits-1,b.a,b.b,b.cin,b.out,b.cout),22,alpha(Rice,a),1);
            }else Print(xmid,y,processor.ended()?qview::Bits(processor.out)+TEXT("     /     ")+Dec(processor.out):TEXT("从最低位开始"),23,alpha(Gold,a),1,2);
        }
        a=show(61.0,66.3,.47);
        if(a>.001f){
            int row=-1;
            for(int i=0;i<qin::Rows;++i)if(line.stages[i].serial==3)row=i;
            if(row>=0){
                int heard=qin::Dispatch::receive(processor.field,row);
                float x=74,y=H-81;
                Shade(0,H-261,W,261,.79f*a,true);
                for(int j=0;j<8;++j)flag(x+27*j,y-11,19,qin::digit(heard,7-j),a);
                Stroke(x+237,y-12,x+237,y+10,alpha(Gold,a));
                Print(x+267,y,FString::Printf(TEXT("传令   ·   第 %d 排"),row+1),21,alpha(Rice,a),0,2);
            }
        }
        a=show(66.75,70.93,.55);
        if(a>.001f){
            Shade(0,H-255,W,255,.79f*a,true);
            Print(xmid,H-84,TEXT("六公里见方       ·       三千万人"),26,alpha(Rice,a),1,2);
        }
        a=show(71.14,74.77,.29);
        if(a>.001f){
            const int value=D->ReadDials();
            Shade(0,H-255,W,255,.87f*a,true);
            FString stamp=value<0?TEXT("翻板回转"):qview::Bits(value)+TEXT("      /      ")+Dec(value);
            Print(xmid,H-76,TEXT("北端回读       ")+stamp,23,alpha(Rice,a),1,2);
        }
        a=show(75.03,79.03,.60);
        if(a>.001f&&line.arrived==3){
            float x=W*.716f,y=H*.766f;
            Shade(0,H-332,W,332,.84f*a,true);
            Print(x,y-25,FString::Printf(TEXT("%d   +   %d   =   %d"),processor.field.read(240),processor.field.read(241),int(line.last)),40,alpha(Rice,a),1);
            Stroke(x-164,y+27,x+164,y+27,alpha(Gold,a));
            Print(x-39,y+64,TEXT("北端回读"),18,alpha(Pale,a),2,2);
            for(int i=0;i<8;++i)flag(x-11+i*19,y+57,14,qin::digit(line.last,7-i),a);
        }
    }
    if(fade>.001f)Fill(0,0,W,H,Ink(0.f,0.f,0.f,fade));
    if(D->bHold){
        Shade(0,H-194,W,194,.91f,true);
        Print(xmid,H-66,TEXT("已暂停      /      空格  继续      Esc  返回"),19,Rice,1);
    }
}
void AQinOverlay::BannerPage()
{
    const auto& page=D->Flags;
    const auto& bus=D->Relay;
    using Grid=qin::Banner;
    const bool rule=D->Rules(),image=page.mode==Grid::Image16;
    const float x=32,y=H*.5f-291,rx=W-435;
    const int received=bus.arrived;
    const int used=received?(received-1)%32+1:0;
    const int rate=rule?D->FlagSpeed:D->IsSky()?D->OrbitSpeed:D->Speed;
    bool running=rule?page.playing:D->bAuto;
    auto words=[&](float left,float top,const TCHAR* text){Print(left+23,y+top,text,16,Pale,0,2);};
    auto title=rule?FString::Printf(TEXT("邻阵推演    /    规则 %d"),page.code):
        image?FString(TEXT("旗画    /    16 × 16")):FString::Printf(TEXT("北端回读    /    %s"),received?*Dec(bus.last):TEXT("等候"));
    if(D->FlagAngle){
        Shade(0,H-142,W,142,.89f,true);
        Print(39,H-85,title,25,Rice,0,2);
        Print(40,H-38,TEXT("G  切换       C  换机位       H  净屏"),16,Pale);
        Button(W-621,H-87,173,46,running?TEXT("空格   暂停"):TEXT("空格   运行"),K::Pause,0,running,16);
        Button(W-432,H-87,175,46,TEXT("C   下一机位"),K::Overlook,0,false,16);
        Button(W-242,H-87,200,46,TEXT("回到旗屏"),K::Overlook,1,false,16,2);
        return;
    }
    Print(W*.5f,98,TEXT("北    ·    回读"),15,Gold,1,2);
    for(float l : {x,rx}){
        Fill(l,y,403,584,India);Stroke(l,y,l+403,y,Rule);Fill(l,y,49,3,Gold);
        Stroke(l+23,y+79,l+380,y+79,Rule);
    }
    Print(x+23,y+39,TEXT("旗 屏"),28,Rice,0,2);
    Print(x+377,y+38,TEXT("G   切换"),16,Pale,2);
    const TCHAR* labels[]={TEXT("数字"),TEXT("旗画"),TEXT("邻阵推演")};
    for(int i=0;i<3;++i)Button(x+22+i*121,y+101,116,43,labels[i],K::Banner,i,i==page.mode,18,2);
    Print(rx+23,y+38,rule?TEXT("定  规"):image?TEXT("点 阵 缓 冲"):TEXT("末 端 信 号"),24,Rice,0,2);
    Print(rx+380,y+39,rule?TEXT("T  换规则"):image?TEXT("16 × 16"):TEXT("50 排"),16,Pale,2);
    if(rule){
        Print(x+23,y+202,FString::Printf(TEXT("第  %02d   /   50  排"),page.row+1),28,White,0,2);
        Print(x+378,y+199,page.row==49?TEXT("完成"):running?TEXT("推演中"):TEXT("暂停"),16,Aqua,2);
        words(x,264,TEXT("每一排读取前方相邻的三个方阵。"));
        words(x,299,TEXT("按右侧八条规则决定本阵的旗色。"));
        words(x,334,D->Swap?TEXT("两端外侧视作 0。白为 1，黑为 0。"):TEXT("两端外侧视作 0。黑为 1，白为 0。"));
        Stroke(x+23,y+371,x+378,y+371,Rule);
        words(x,410,TEXT("第一排的初始状态"));
        Button(x+23,y+443,355,48,page.pair?TEXT("B     两个 1"):TEXT("B     一个 1"),K::DoubleSeed,0,false,18,2);
        words(x,538,TEXT("退出推演，继续原来的程序与传令。"));
        Print(rx+23,y+114,TEXT("左    中    右"),15,Pale);
        Print(rx+376,y+114,TEXT("点击翻转输出"),15,Pale,2);
        for(int i=0;i<8;++i){
            float row=y+149+44*i;
            for(int j=0;j<3;++j)Signal(rx+25+j*39,row-10,19,qin::digit(i,2-j));
            Print(rx+166,row,TEXT("→"),16,Gold);
            bool value=qin::digit(page.code,i)!=0;
            Button(rx+223,row-18,156,36,Dec(value),K::TileRule,i,value,16,1);
            Signal(rx+234,row-8,16,value);
        }
        Button(rx+23,y+515,355,44,page.code==90?TEXT("T    两侧异或    /    90"):FString::Printf(TEXT("T    规则    /    %d"),page.code),K::NextRule,0,false,17,2);
    }else{
        Print(x+23,y+202,received?Dec(bus.last):TEXT("…"),38,White,0,1);
        Print(x+378,y+200,received?FString(TEXT("0x"))+Hex(bus.last):TEXT("等待信号"),20,Gold,2);
        for(int i=0;i<8;++i){
            int bit=received?qin::digit(bus.last,7-i):-1;
            Signal(x+23+46*i,y+249,32,bit);
            if(received)Print(x+39+46*i,y+307,Dec(bit),16,Rice,1);
        }
        Stroke(x+23,y+351,x+380,y+351,Rule);
        words(x,390,TEXT("已回读   /   已发出"));
        Print(x+381,y+390,FString::Printf(TEXT("%d    /    %d"),received,bus.sent),18,Aqua,2);
        words(x,432,TEXT("在途的信号优先占用传令排。"));
        words(x,468,image?TEXT("按 P 载入《三日图》，再按 4 看程序。"):TEXT("切换到旗画，可以用指令逐行作图。"));
        Button(x+23,y+510,355,48,TEXT("P     运行绘图程序"),K::Illustrate,0,image&&D->Program==8,18,2);
        if(image){
            for(int i=0;i<256;++i){
                int b=qin::digit(bus.imageByte(i/8),7-i%8);
                Fill(rx+43+(i%16)*20,y+101+(i/16)*20,17,17,b?Rice:i/8<used?Shell:Alpha(Quiet,.13f));
            }
            Print(rx+23,y+453,FString::Printf(TEXT("本幅已收   %d / 32  字节"),used),17,Aqua,0,2);
            words(rx,495,TEXT("每条 OUT 输出八点。两条写满一行。"));
            words(rx,535,TEXT("从左上开始，先高位。1 表示落笔。"));
        }else{
            words(rx,123,TEXT("铜盘实测"));
            int face=D->ReadDials();
            Print(rx+376,y+123,face<0?TEXT("翻转中"):received?Dec(face):TEXT("…"),21,face==bus.last?Aqua:Gold,2);
            words(rx,173,TEXT("传令差错"));
            Print(rx+376,y+173,Dec(bus.faults),19,bus.faults?Flame:Aqua,2);
            Stroke(rx+23,y+209,rx+378,y+209,Rule);
            words(rx,252,TEXT("数字来自最后一排的表决结果。"));
            words(rx,291,TEXT("空闲的传令兵翻旗，在全阵写出读数。"));
            words(rx,330,TEXT("下方八格从左至右对应高位到低位。"));
            words(rx,369,TEXT("实心格为 0，四角标记为 1。"));
            Stroke(rx+23,y+410,rx+378,y+410,Rule);
            Button(rx+23,y+447,355,44,TEXT("3    改写输入"),K::View,3,false,18,2);
            Button(rx+23,y+510,355,44,TEXT("4    书写程序"),K::View,4,false,18,2);
        }
    }
    float b=W*.5f-605;
    Button(b,H-82,165,45,TEXT("Enter   重算"),K::Run);
    Button(b+180,H-82,165,45,running?TEXT("空格   暂停"):TEXT("空格   运行"),K::Pause,0,running);
    Button(b+360,H-82,163,45,rule?TEXT("N    下一排"):TEXT("N    单步"),K::Step);
    Button(b+538,H-82,133,45,TEXT("R    复位"),K::Reset);
    Button(b+691,H-82,47,45,TEXT("−"),K::Faster,-1);
    Print(b+820,H-60,FString::Printf(TEXT("%g %s/秒"),!rule&&D->IsSky()?qview::OrbitRates[rate]:qview::Rates[rate],rule?TEXT("排"):D->IsSky()?TEXT("步"):D->Unit->direct?TEXT("位"):TEXT("指令")),16,Pale,1);
    Button(b+899,H-82,47,45,TEXT("+"),K::Faster,1);
    Button(b+966,H-82,246,45,TEXT("C   从现场看旗屏"),K::Overlook,0,false,17,2);
}


void AQinOverlay::HandsPage()
{
    using Phase=AQinMode::FHands;
    const auto& r=D->Rig;
    const auto& c=r.station;
    const auto& cpu=*D->Unit;
    const bool busy=r.phase==Phase::Working;
    const bool done=r.phase==Phase::Finish;
    const bool ok=done&&r.dial==r.decoded&&r.decoded==D->Relay.last&&r.decoded==r.expected&&!D->Relay.faults;
    const float m=W*.5f;
    const FString eq=D->Single()?FString::Printf(TEXT("%s  %d"),qview::Short[D->Operator],D->Left):
                 FString::Printf(TEXT("%d  %s  %d"),D->Left,qview::Short[D->Operator],D->Right);
    const auto* title=c.sum()?TEXT("十五人全加器"):c.shift()?TEXT("六人移位阵"):TEXT("三人逻辑门");
    const TCHAR* tiers[]={TEXT("拆分本位"),TEXT("加入进位"),TEXT("形成进位")};
    Shade(0,0,W,170,.974f);
    Seal(35,31,39);
    Print(93,50,title,27,Rice,0,2);
    Print(37,101,eq+TEXT("    →    ")+(cpu.ended()?Dec(cpu.out):TEXT("…")),25,cpu.ended()?Gold:White,0,1);
    Shade(0,H-194,W,194,.986f,true);
    if(busy){
        // Every label follows its real location in the world. It doubles as a
        // close-up target and exposes the latched result, never the request.
        const auto labels=[&](int i)->FString{
            if(c.sum()){
                const TCHAR* names[]={TEXT("P  异或"),TEXT("G  与"),TEXT("S  异或"),TEXT("H  与"),TEXT("C  或")};
                return names[i];
            }
            if(c.shift())return i==0?TEXT("Y  移位"):TEXT("C  移出");
            return FString(TEXT("Y  "))+qview::GateNames[c.request(i).gate];
        };
        const auto formula=[&](int i)->FString{
            if(c.sum()){
                const TCHAR* names[]={TEXT("A XOR B"),TEXT("A AND B"),TEXT("P XOR C入"),TEXT("P AND C入"),TEXT("G OR H")};
                if(qin::minus(c.op)&&i<=1)return i==0?TEXT("A XOR 非 B"):TEXT("A AND 非 B");
                return names[i];
            }
            if(c.shift())return i==0?(c.op==qin::Op::SHL?TEXT("取右邻位"):TEXT("取左邻位")):TEXT("取端点位");
            return qview::Gates[c.request(i).gate];
        };
        for(int j=0;j<8;++j){
            const int bit=7-j;
            const float x=m+(j-3.5f)*76;
            const bool fault=r.fault(bit),on=c.bit==bit;
            int v=bit<c.bit?int(qin::digit(cpu.adder.y,bit)):on?c.y[c.result()]:-1;
            bool can=bit>=r.pending();
            bool hot=can&&Area(x-35,18,70,86,K::Invert,bit);
            Fill(x-34,25,68,73,hot?Clay:fault?Ink(.38f,.041f,.012f,.89f):on?Shell:Soft);
            if(on||fault)Edge(x-34,25,68,73,fault?Flame:Gold);
            Print(x,44,Dec(1<<bit),14,on?Gold:Pale,1,1);
            Signal(x-22,65,17,v);
            Print(x+11,74,v>=0?Dec(v):fault?TEXT("!"):TEXT("·"),21,v>=0?White:Gold,1,1);
        }
        Print(m,121,TEXT("点选未读位，令输出兵反举一次。红色标出干预位。"),15,Pale,1);
        Print(W-40,41,FString::Printf(TEXT("第 %d 位    /    共 8 位"),c.bit+1),21,Gold,2);
        Print(W-40,78,c.sum()?FString::Printf(TEXT("A  %d     %s  %d      进位  %d"),c.lhs(),qin::minus(c.op)?TEXT("非 B"):TEXT("B"),c.rhs(),c.cin):
              FString::Printf(TEXT("本位权重  %d"),1<<c.bit),17,Rice,2);
        Print(W-40,112,D->Swap?TEXT("白旗  1      黑旗  0"):TEXT("白旗  0      黑旗  1"),16,Pale,2);
        // Paths also show the dependency on the two parallel pairs. Their
        // endpoints stay attached to the world through aspect/FOV changes.
        if(c.sum()&&!r.seat){
            FVector2D p[5];
            bool ready=true;
            for(int j=0;j<5;++j){
                FVector2D v;
                if(!D->Driver->ProjectWorldLocationToScreen(D->HandsCenter(j)*100.,v)){ready=false;break;}
                p[j]={FMath::Clamp(float(v.X)/S,153.f,W-153.f),FMath::Clamp(float(v.Y)/S+47.f,171.f,H-192.f)};
            }
            if(ready){
                auto wire=[&](int src,int dst,int kind){
                    const bool on=c.y[src]>=0;
                    const Ink color=on?Alpha(Aqua,.81f):Alpha(Pale,.47f);
                    auto link=[&](float x,float y,float X,float Y){
                        Stroke(x,y,X,Y,Alpha(India,.54f),3.7f);
                        Stroke(x,y,X,Y,color,on?1.8f:1.2f);
                    };
                    float a=p[src].X+138,b=p[dst].X-139,u=p[src].Y,v=p[dst].Y;
                    if(kind==1){
                        const float j=(p[1].X+p[3].X)*.5f;
                        link(a,u,j,u);link(j,u,j,v);a=j;
                        Fill(a-3,u-3,6,6,color);
                    }
                    if(kind==2){
                        a=p[1].X+71;b=p[4].X-71;
                        link(a,u+22,a,v+39);link(a,v+39,b,v+39);link(b,v+39,b,v+23);
                        link(b-4,v+28,b,v+23);link(b+4,v+28,b,v+23);
                    }else{
                        link(a,v,b,v);link(b-6,v+4,b,v);link(b-6,v-4,b,v);
                    }
                };
                wire(0,2,0);wire(0,3,1);wire(1,4,2);wire(3,4,0);
                const float x=p[4].X+4,y=p[2].Y-29;
                Fill(x-107,y-62,214,128,Soft);
                Print(x-85,y-32,TEXT("本位和    S"),17,Pale);
                Print(x-85,y+33,TEXT("进  位    C"),17,Pale);
                Stroke(x-85,y,x+85,y,Rule);
                for(int i=0;i<2;++i){
                    int v=c.y[i==0?2:4];
                    float sy=y-33+i*65;
                    Signal(x+30,sy-9,18,v);
                    Print(x+68,sy,v<0?TEXT("·"):Dec(v),20,i==0&&r.fault(c.bit)?Flame:Gold,1,1);
                }
                if(c.y[2]>=0){
                    const float edge=x-143.f;
                    Stroke(p[2].X+139,p[2].Y,edge,p[2].Y,Aqua,1.6f);
                    Stroke(edge,p[2].Y,edge,y-32,Aqua,1.6f);
                    Stroke(edge,y-32,x-107,y-32,Aqua,1.6f);
                    Stroke(x-112,y-36,x-107,y-32,Aqua,1.6f);
                    Stroke(x-112,y-28,x-107,y-32,Aqua,1.6f);
                }
                if(c.y[4]>=0){
                    const float edge=p[4].X+199.f;
                    Stroke(p[4].X+139,p[4].Y,edge,p[4].Y,Aqua,1.6f);
                    Stroke(edge,p[4].Y,edge,y+33,Aqua,1.6f);
                    Stroke(edge,y+33,x+107,y+33,Aqua,1.6f);
                    Stroke(x+112,y+29,x+107,y+33,Aqua,1.6f);
                    Stroke(x+112,y+37,x+107,y+33,Aqua,1.6f);
                }
            }
        }
        for(int i=0;i<c.count();++i){
            if(r.seat>0&&r.seat!=i+1)continue;
            const auto q=c.request(i);
            const bool active=r.tier==c.level(i);
            const bool latched=c.y[i]>=0;
            const bool fault=r.fault(c.bit)&&i==c.result();
            FVector2D loc;
            if(!D->Driver->ProjectWorldLocationToScreen(D->HandsCenter(i)*100.,loc))continue;
            const float x=FMath::Clamp(float(loc.X)/S,153.f,W-153.f);
            const float y=FMath::Clamp(float(loc.Y)/S+47.f,171.f,H-192.f);
            bool hot=Area(x-139,y-25,278,50,K::Seat,r.seat>0?0:i+1);
            Ink line=fault?Flame:latched?Aqua:active?Gold:Pale;
            Fill(x-139,y-23,278,46,hot?Clay:India);
            Fill(x-139,y-23,4,46,line);
            Print(x-122,y,labels(i),17,line);
            if(q.gate<0||c.level(i)>r.tier){
                Print(x+34,y,formula(i),16,Quiet,1);
                Print(x+116,y,TEXT("·"),21,Pale,1);
            }else{
                const int pair[]={q.a,q.b,c.y[i]};
                for(int k=0;k<3;++k){
                    const int a=pair[k];
                    float l=x-47+52*k+(k==2?21:0);
                    if(k==1&&q.b<0)continue;
                    Signal(l,y-7,14,a);
                    Print(l+19,y,a<0?TEXT("…"):Dec(a),17,k==2?line:White,0,1);
                }
                Print(x+49,y,TEXT("→"),16,Gold,1);
            }
        }
        FString detail=c.sum()?FString(tiers[r.tier])+TEXT("    ·    ")+formula(r.tier==0?0:r.tier==1?2:4):
                       c.shift()?TEXT("移位后以零补空位，端点另行读回"):TEXT("输入兵举稳后，第三人返回结果");
        if(r.seat>0)detail=labels(r.seat-1)+TEXT("      ·      ")+formula(r.seat-1)+TEXT("      ·      点旗标回到全景");
        Print(m,H-126,detail+TEXT("       /       ")+(r.paused?TEXT("已暂停"):r.locked?TEXT("读数已稳"):r.stowed?TEXT("收旗"):TEXT("等候旗面")),20,Rice,1,2);
        if(r.pending()<8)Button(W-236,H-144,194,41,r.fault(r.pending())?TEXT("I    取消反举"):FString::Printf(TEXT("I    反举第 %d 位"),r.pending()+1),
                 K::Invert,-1,r.fault(r.pending()),16);
        Print(40,H-124,FString::Printf(TEXT("已读回   %d / %d    次输出旗"),r.reads,c.count()*8),16,Pale);
    }else{
        const TCHAR* caption[]={TEXT(""),TEXT(""),TEXT("王台发令"),TEXT("五十排传令"),TEXT("铜盘回读"),TEXT("全阵写回"),TEXT("末排已回令"),TEXT("读旗超时")};
        Print(W-42,52,caption[r.phase],27,Rice,2,2);
        Print(W-42,99,FString::Printf(TEXT("已实测   %d   次输出旗"),r.reads),17,Pale,2);
        if(done){
            const float x=40,y=H*.5f-165;
            Fill(x,y,313,316,India);Fill(x,y,57,3,ok?Aqua:Flame);
            Print(x+24,y+39,ok?TEXT("三处读数相符"):TEXT("检测到偏差"),24,ok?Aqua:Gold,0,2);
            int numbers[]={r.expected,int(D->Relay.last),r.dial,r.decoded};
            const TCHAR* items[]={TEXT("无干预参考"),TEXT("末排表决"),TEXT("铜盘实测"),TEXT("旗阵实测")};
            for(int i=0;i<4;++i){
                Print(x+24,y+90+i*39,items[i],17,Pale);
                Print(x+285,y+90+i*39,Dec(numbers[i]),20,i==0?Rice:ok?Aqua:Gold,2,1);
            }
            Stroke(x+24,y+239,x+288,y+239,Rule);
            Print(x+24,y+275,r.flips?TEXT("反举位掩码"):TEXT("传令差错"),16,Pale);
            Print(x+285,y+275,r.flips?qview::Bits(r.flips):Dec(D->Relay.faults),17,r.flips?Gold:Aqua,2,1);
            const float right=W-334;
            Fill(right,y,293,219,India);
            Print(right+24,y+39,TEXT("阵面八位    高位在左"),18,Rice);
            Print(right+24,y+87,qview::Bits(r.decoded),26,Gold,0,1);
            Print(right+24,y+128,FString::Printf(TEXT("%s   %d      零标志   %d"),D->Operator==1?TEXT("借位"):c.shift()?TEXT("移出位"):TEXT("进位"),
                                     D->Operator==1?!cpu.carry:int(cpu.carry),cpu.zero),16,Pale);
            Print(right+24,y+173,FString::Printf(TEXT("差异位    %s"),*qview::Bits(r.expected^r.decoded)),16,ok?Aqua:Gold);
            Button(right,y+232,293,49,r.saved.IsEmpty()?TEXT("S    导出实测记录"):TEXT("S    打开记录目录"),K::SaveReading,0,false,17,2);
            if(!r.notice.IsEmpty()){
                Fill(right,y+288,293,35,India);
                Print(right+146,y+305,r.notice,13,r.saved.IsEmpty()?Gold:Aqua,1);
            }
        }else{
            FString line;
            if(r.phase==Phase::Passing)line=FString::Printf(TEXT("第  %02d  排      /      50"),FMath::Clamp(D->Relay.cycles,0,50));
            else if(r.phase==Phase::Bronze)line=FString::Printf(TEXT("末排   %d      ·      %s"),D->Relay.last,*qview::Bits(D->Relay.last));
            else if(r.phase==Phase::Painting)line=FString::Printf(TEXT("已写   %d   /   50   排"),r.drawn);
            else if(r.phase==Phase::Call)line=TEXT("八位就绪，等待发令");
            else line=TEXT("未能取得完整读数。按 Enter 重试。");
            Print(m,H-129,line,22,Rice,1,2);
        }
    }
    const float bar=H-85;
    if(r.finished()){
        Button(m-546,bar,212,48,TEXT("Enter   重新实算"),K::Run,0,true,17);
        if(done)Button(m-321,bar,183,48,TEXT("C    换机位"),K::Seat,-1,false,17);
        Button(m-125,bar,166,48,TEXT("0    旗屏"),K::View,0,false,17);
        Button(m+54,bar,173,48,TEXT("1    王台"),K::View,1,false,17);
        Button(m+240,bar,242,48,TEXT("Esc   回到八位阵"),K::Exit,0,false,17);
    }else{
        Button(m-666,bar,169,46,r.paused?TEXT("空格   继续"):TEXT("空格   暂停"),K::Pause,0,r.paused,17);
        Button(m-486,bar,163,46,busy?TEXT("N   走一层"):TEXT("N   走一步"),K::Step,0,false,17);
        Button(m-312,bar,134,46,TEXT("R   重算"),K::Run,0,false,17);
        Button(m-163,bar,48,46,TEXT("−"),K::Faster,-1,false,22);
        const TCHAR* rates[]={TEXT("慢"),TEXT("常速"),TEXT("快"),TEXT("疾")};
        Print(m-57,bar+23,rates[r.rate],16,Rice,1);
        Button(m-1,bar,48,46,TEXT("+"),K::Faster,1,false,22);
        if(busy)Button(m+64,bar,180,46,TEXT("C    换机位"),K::Seat,-1,false,17);
        Button(m+256,bar,157,46,TEXT("H    净屏"),K::ToggleHUD,0,false,17);
        Button(m+425,bar,222,46,TEXT("Esc   回到八位阵"),K::Exit,0,false,17);
    }
}


// Annotations for the player's take. The three fixed cuts keep their original graphics.
void AQinOverlay::EdictText()
{
    const auto& order=D->Edict;
    const auto& m=*D->Unit;
    const double t=D->MovieTime;
    auto show=[t](double first,double end,double overlap=.60){
        return float(FMath::SmoothStep(first,first+overlap,t)*(1.-FMath::SmoothStep(end-overlap,end,t)));
    };
    const auto title=[&](const FString& header,const FString& large,const FString& hint,float a){
        if(a<.01f)return;
        const float x=.0525f*W;
        Shade(0,H-344,W,344,.83f*a,true);
        Stroke(x,H-162,x+38,H-162,Alpha(Gold,a),1.8f);
        Print(x+55,H-162,header,18,Alpha(Gold,a),0,2);
        Print(x,H-109,large,38,Alpha(Rice,a),0,2);
        Print(x,H-52,hint,19,Alpha(White,.92f*a),0,2);
    };
    const float a=show(.8,7.66);
    if(a>0){
        const TCHAR* hint=D->bAutoCapture?
            (order.flip?TEXT("第二名旗手接到改令，要把黑旗换成白旗。"):TEXT("白旗为零，黑旗为一。先请三名旗手算出最低位。")):
            (order.flip?TEXT("已改令    ·    第二名旗手将保留白旗    /    I  撤回"):
             TEXT("按 I 换第二面旗，改变 A 的最低位    ·    H  净屏"));
        title(TEXT("万  旗     /    阵前听令"),D->EdictLine(),hint,a);
        const float x=.0525f*W,y=H-24;
        if(!D->bAutoCapture){
            Fill(x,y,318,2,Alpha(Quiet,.45f*a));
            Fill(x,y,318.f*float(1.-t/qin::Edict::LockAt),2,Alpha(order.flip?Flame:Gold,a));
        }
    }
    const float b=show(7.72,14.20);
    if(b>0){
        const FString gate=FString::Printf(TEXT("%d   XOR   %d    →    %s"),int(D->GateA),int(D->GateB),
            !order.sampled?TEXT("…"):((order.effective&1)?TEXT("1"):TEXT("0")));
        FString line=TEXT("等候第三面旗升稳");
        if(order.sampled)line=FString::Printf(TEXT("%s    ·    A 的最低位来自这面旗    /    %s"),
            order.effective&1?TEXT("黑旗  1"):TEXT("白旗  0"),*D->EdictLine());
        title(order.flip?TEXT("异  或     /    已改令"):TEXT("异  或     /    读旗"),gate,line,b);
    }
    const float c=show(27.3,40.4);
    if(c>0){
        const float x=.0525f*W;
        title(TEXT("王  台     /    逐位发令"),D->EdictLine(),
            m.adder.bits?FString::Printf(TEXT("已算  %d  位"),m.adder.bits):FString(TEXT("最低位先行")),c);
        for(int i=0;i<8;i++){
            const int bit=7-i;
            const bool known=bit<m.adder.bits;
            const float u=x+147+29*i;
            if(known)Fill(u,H-62,19,19,Alpha(qin::digit(m.adder.y,bit)?India:White,c));
            Edge(u,H-62,19,19,Alpha(known?Gold:Pale,c*.93f));
            if(!known)Stroke(u+5,H-52,u+14,H-52,Alpha(Pale,c*.55f));
        }
    }
    const float d=show(43.0,48.1);
    if(d>0)title(TEXT("起  阵     /    规则 90"),TEXT("一行生一行"),
        TEXT("把八位结果排在中线两旁。前排左右两旗不同，就举黑旗。"),d);
    const float e=show(61.25,67.53,.4);
    if(e>0){
        const int row=FMath::Min(50,int(D->Relay.cycles));
        const float x=.0525f*W;
        Shade(0,H-179,W,179,.68f*e,true);
        Print(x,H-102,TEXT("传  令"),23,Alpha(Gold,e),0,2);
        Print(x,H-60,FString::Printf(TEXT("第  %02d  排   /   50"),row),21,Alpha(Rice,e),0,2);
        for(int i=0;i<50;i++)Fill(x+7*i,H-30,5,6,Alpha((i<row)?Gold:Quiet,e));
    }
    if(D->Relay.arrived){
        const float f=show(70.16,78.87,.76);
        if(f>0){
            const float x=.0525f*W;
            Shade(0,H-326,W,326,.83f*f,true);
            const bool confirmed=D->GateTests==127;
            Print(x,H-172,confirmed?TEXT("末  排   ·   铜  盘   ·   全  阵     /    已核对"):
                (t<74.81?TEXT("回  令     /    收到末排读数"):TEXT("回  令     /    尚未通过核对")),
                18,Alpha(confirmed?Aqua:Gold,f),0,2);
            Print(x,H-118,D->EdictLine(true),35,Alpha(Rice,f),0,2);
            for(int i=0;i<8;++i){
                const float u=x+30*i;
                Fill(u,H-70,21,21,Alpha(qin::digit(D->Relay.last,7-i)?India:White,f));
                Edge(u,H-70,21,21,Alpha(Pale,f));
            }
            Print(x+260,H-59,FString::Printf(TEXT("C  %d     Z  %d"),int(m.carry),int(m.zero)),17,Alpha(Gold,f),0,1);
        }
    }
    if(D->bHold){
        Shade(0,0,W,155,.77f);
        Print(W*.5f,52,t<qin::Edict::LockAt?
            TEXT("已暂停     /     I  改令      空格  继续      H  净屏      Esc  返回"):
            TEXT("已暂停     /     空格  继续      H  净屏      Esc  返回"),20,Rice,1,2);
    }
}

