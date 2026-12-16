#include "QinMode.h"
#include "QinOverlay.h"
#include "Computer/Directory.h"
#include "GameFramework/PlayerController.h"

int32 AQinMode::PickTile(double X,double Y)const
{
    FVector origin,ray;
    if(!Driver||!Driver->DeprojectScreenPositionToWorld(float(X),float(Y),origin,ray)||ray.Z>-.0001)return -1;
    FVector ground=(origin-ray*(origin.Z/ray.Z))*.01;
    return qin::tileAt(ground.X,ground.Y);
}
void AQinMode::Locate(int Tile)
{
    if(Tile<0||Tile>=qin::Units)return;
    if(Page!=6)OpenView(6);
    SelectedTile=Tile;
    const qin::Slot q=qin::resolve(Tile);
    if(q.address>=0)InspectCell=q.address;
    SetPose(FQinPose({(Tile/60+.5)*120.,(Tile%60+.5)*100.-3000.,219.},FRotator(-89.98,0.,0.),68.f),true);
    FlightSpeed=39.;
    Beat(EBeat::Wind,.24f,1.18f);
}
void AQinMode::Zoom()
{
    if(Page==5){
        const auto begin=Pose;
        OpenView(6);SetPose(begin,true);
        FlightSpeed=Pose.Position.Z>26000.?145.:Pose.Position.Z>13000.?30.:5.;
        return;
    }
    if(Page==3){
        Locate(qin::core(FMath::Clamp(Unit->adder.bits-1,0,7),qin::Sum));return;
    }
    if(Page==4){Locate(qin::address(InspectCell,0));return;}
    if(Page==6){
        int w,h;Driver->GetViewportSize(w,h);
        if(SelectedTile<0)SelectedTile=PickTile(w*.5,h*.5);
        if(SelectedTile>=0)Locate(SelectedTile);
        else Say(TEXT("请点选校场中的一个方阵"));
    }
}

static FString Label(int n)
{
    static const TCHAR* buses[]={
        TEXT("程序计数器"),TEXT("操作码"),TEXT("操作数"),TEXT("读存储"),TEXT("累加器"),TEXT("源操作数"),
        TEXT("信号"),TEXT("信号"),TEXT("信号"),
        TEXT("结果总线"),TEXT("写回锁存"),TEXT("输出端口"),TEXT("状态标志"),TEXT("灰码时钟"),
        TEXT("地址总线"),TEXT("写存储"),TEXT("回显")
    };
    static const TCHAR* individual[]={
        TEXT("输入 A"),TEXT("输入 B"),TEXT("输入进位"),TEXT("补码选择"),TEXT("异或  P"),TEXT("与  G"),TEXT("与  H"),
        TEXT("异或  和"),TEXT("或  进位"),TEXT("或  OR"),TEXT("与  AND"),TEXT("异或  XOR"),TEXT("与非  NAND"),TEXT("非  NOT"),
        TEXT("移位"),TEXT("选择器"),TEXT("进位锁存"),TEXT("结果位"),TEXT("分相"),TEXT("同步"),TEXT("选位")};
    if(n>=42&&n<63)return individual[n-42];
    return FString::Printf(TEXT("%s   %d / 7"),buses[n/7],n%7+1);
}


void AQinOverlay::SurveyTile()
{
    using namespace qin;
    auto dec=[](int n){return FString::FromInt(n);};
    const Ink rice(.983f,.912f,.746f,1),gold(.975f,.622f,.234f,1),pale(.726f,.66f,.552f,1);
    const Ink aqua(.354f,.83f,.694f,1),rule(.67f,.454f,.298f,.59f),shell(.016f,.015f,.016f,.926f);
    const int pin=D->SelectedTile;
    const int hover=MouseX>0&&MouseY>72.f*S&&MouseY<(H-103)*S&&!D->bMoved?D->PickTile(MouseX,MouseY):-1;
    auto frame=[this](int tile,Ink color,float width){
        if(tile<0||D->Pose.Position.Z<2200.)return;
        // Project the real rectangular corners of the voting field.
        double x=(tile/60)*12000.,y=(tile%60)*10000.-300000.;
        FVector2D c[4];
        for(int k=0;k<4;++k){
            FVector point(x+(k==1||k==2?11640.:360.),y+(k>=2?9700.:300.),166.);
            if(!D->Driver->ProjectWorldLocationToScreen(point,c[k])||c[k].Size()>W*9.*S)return;
        }
        for(int k=0;k<4;++k){
            FVector2D a=c[k]/double(S),b=c[(k+1)%4]/double(S);
            Stroke(float(a.X),float(a.Y),float(b.X),float(b.Y),color,width);
        }
    };
    const float x=W-342,y=94;
    if(hover!=pin&&(pin<0||MouseX<x*S||MouseY>(y+573)*S))frame(hover,pale,1.3f);
    if(pin<0){
        Fill(33,99,394,47,shell);
        Print(53,122,TEXT("点击方阵查旗位     ·     L  俯瞰选中阵"),18,rice,0,2);
        return;
    }
    frame(pin,gold,2.2f);
    auto& cpu=*D->Unit;
    auto& field=cpu.field;
    auto slot=qin::resolve(pin);
    bool memory=slot.address>=0;
    const auto& data=field.at(pin);
    if(D->Pose.Position.Z>=6400.&&D->Pose.Position.Z<=59500.&&D->Pose.Aim.Pitch< -28.){
        // Pin markers to platoon centres in world space. A 1 has black enamel by default.
        for(int n=0;n<100;++n){
            FVector loc((pin/60)*12000.+336.+(n/10+.5)*1132.8,
                        (pin%60)*10000.-299720.+(n%10+.5)*944.,156.);
            FVector2D uv;
            if(!D->Driver->ProjectWorldLocationToScreen(loc,uv))continue;
            float u=float(uv.X)/S,v=float(uv.Y)/S;
            if(u<15||u>W-15||v<=85||v>=H-95)continue;
            const bool result=data.role[n]==Wire::Result;
            const bool active=(data.role[n]!=Wire::High&&data.role[n]!=Wire::Low&&data.level.wire(data.role[n])==0);
            if(!active&&!result)continue;
            float pixels=FMath::Clamp(281000.f/float(FVector::Dist(D->Pose.Position,loc)),3.f,14.f);
            float sz=result?pixels:.49f*pixels;
            const int f=field.peek(pin,n);
            Ink chip=f==int(D->Swap)?rice:Ink(.0015f,.0014f,.0015f,.96f);
            Fill(u-sz,v-sz,sz*2,sz*2,chip);
            Edge(u-sz,v-sz,sz*2,sz*2,result?gold:aqua,result?1.7f:1.f);
            if(result&&sz>=8.)Print(u,v,dec(f),1.24f*sz,f==int(D->Swap)?shell:rice,1,1);
        }
    }
    Fill(x,y,314,570,shell);
    Area(x,y,314,570,K::Shield);
    Stroke(x,y,x+314,y,gold,1.4f);
    Print(x+20,y+31,FString::Printf(TEXT("第 %02d 排    第 %02d 列"),pin/60+1,pin%60+1),20,rice,0,2);
    Button(x+246,y+12,51,34,TEXT("关闭"),K::Close,0,false,15,2);
    Print(x+20,y+77,memory?FString::Printf(TEXT("存储    @%02X"),slot.address):Label(slot.node),23,gold,0,2);
    Button(x+209,y+59,88,37,TEXT("位 ")+dec(slot.bit)+TEXT("  ›"),K::NextBit,0,false,17);
    float ox=x+22,oy=y+121;
    for(int n=0;n<100;++n){
        const int stride=n%10,row=9-n/10;
        int b=field.peek(pin,n);
        Signal(ox+stride*15,oy+row*15,13,b);
        if(data.role[n]==Wire::Result)Edge(ox+stride*15,oy+row*15,13,13,gold,1.65f);
    }
    Print(x+222,y+131,TEXT("结果线"),16,pale,1,2);
    Print(x+222,y+172,dec(field.poll(pin)),36,gold,1,1);
    Print(x+222,y+222,memory?TEXT("字节值"):TEXT("逻辑阵"),15,pale,1,2);
    Print(x+222,y+251,memory?dec(field.read(slot.address)):dec(slot.node),21,rice,1,1);
    Print(x+22,y+289,TEXT("一格百人    ·    金边为结果线"),15,pale,0,2);
    Stroke(x+20,y+312,x+294,y+312,rule);
    for(int i=0;i<3;++i){
        auto type=i==0?Wire::Result:i==1?Wire::High:Wire::Sync;
        const TCHAR* title=i==0?TEXT("结果"):i==1?TEXT("传令"):TEXT("同步");
        Print(x+21,y+334+26*i,title,16,pale,0,2);
        Print(x+292,y+334+26*i,FString::Printf(TEXT("%s    %d / %d"),D->Swap?TEXT("白旗"):TEXT("黑旗"),votes(field,pin,type),field.count(pin,type)),16,i==0?gold:rice,2);
    }
    Stroke(x+20,y+408,x+294,y+408,rule);
    Button(x+20,y+428,128,40,TEXT("L   俯瞰"),K::Zoom,0,false,17);
    Button(x+162,y+428,132,40,D->bAuto?TEXT("暂停"):cpu.ended()?TEXT("重新运行"):TEXT("继续运行"),K::Pause,0,false,17,2);
    if(memory&&!cpu.direct)Button(x+20,y+479,128,40,TEXT("B   改写此位"),K::Modify,0,true,16);
    else Print(x+24,y+500,FString::Printf(TEXT("A %d      B %d"),field.poll(pin,Wire::Left),field.poll(pin,Wire::Right)),17,pale);
    Button(x+162,y+479,132,40,TEXT("N   单步"),K::Step,0,false,17);
    Print(x+20,y+544,FString::Printf(TEXT("PC  %02X       ACC  %d       OUT  %d"),cpu.pc,cpu.acc,cpu.out),16,aqua);
}

