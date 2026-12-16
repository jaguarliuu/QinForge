#include "QinOverlay.h"
#include "QinMode.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Rendering/Texture2DResource.h"

void AQinOverlay::SkyPage()
{
    const auto& cpu=*D->Unit;
    const auto& record=D->Sky;
    if(!record.samples||!D->IsSky())return;
    const auto& latest=record.back();
    const bool twin=D->bTwin,waiting=D->Waiting(),running=D->bAuto;
    const float mid=W*.5f,cy=H*.5f-13,top=cy-326;
    const Ink rice(.99f,.88f,.69f,1),chalk(.98f,.965f,.91f,1),gold(.97f,.627f,.263f,1);
    const Ink pale(.704f,.667f,.571f,1),teal(.29f,.871f,.814f,1),clay(.969f,.292f,.137f,1);
    const Ink dim(.445f,.469f,.466f,1),rule(.61f,.458f,.289f,.38f),veil(.009f,.014f,.022f,.82f);
    const Ink colors[]={gold,teal,clay};
    auto alpha=[](Ink c,float a){c.A=a;return c;};
    auto dec=[](int v){return FString::FromInt(v);};
    Fill(0,81,W,H-81,Ink(.002f,.005f,.011f,.71f));
    Shade(0,81,W,370,.48f);
    Shade(0,H-324,W,324,.84f,true);

    // One translucent geometry batch for the astrolabe, the measured history
    // of the CPU and the live positions. No interpolation in the integrator.
    using V=FVector2D;
    TArray<FCanvasUVTri> tris;tris.Reserve(5900);
    auto tri=[&](V a,V b,V c,Ink ca,Ink cb,Ink cc){
        FCanvasUVTri t{};
        t.V0_Pos=a*S;t.V1_Pos=b*S;t.V2_Pos=c*S;
        t.V0_Color=ca;t.V1_Color=cb;t.V2_Color=cc;
        tris.Add(t);
    };
    auto unit=[](int j,int n){
        double a=2.*UE_DOUBLE_PI*j/n;return V(FMath::Cos(a),FMath::Sin(a));
    };
    auto line=[&](V a,V b,double width,Ink ca,Ink cb){
        V delta=b-a,side=V(-delta.Y,delta.X).GetSafeNormal()*(width*.5);
        tri(a+side,a-side,b+side,ca,ca,cb);tri(b+side,a-side,b-side,cb,ca,cb);
    };
    auto glow=[&](V centre,double r,Ink color,Ink edge,int n=32){
        V a=centre+V(r,0.);
        for(int j=1;j<=n;++j){
            V b=centre+unit(j,n)*r;
            tri(centre,a,b,color,edge,edge);a=b;
        }
    };
    auto ring=[&](V centre,double r,double w,Ink color,int count=176){
        V a(1.,0.);
        for(int j=1;j<=count;++j){
            V b=unit(j,count);
            V in=centre+a*(r-w),out=centre+a*r,inner=centre+b*(r-w),outer=centre+b*r;
            tri(in,inner,out,color,color,color);tri(out,inner,outer,color,color,color);
            a=b;
        }
    };
    V core(mid,cy);
    glow(core,405.,Ink(.002f,.005f,.012f,.95f),Ink(.002f,.005f,.012f,0),96);
    glow(core,317.,Ink(.007f,.021f,.033f,.88f),Ink(.001f,.002f,.009f,.81f),120);
    const int samples=int(FMath::Min(uint64(48),uint64(record.samples)));
    double span=64.;
    for(int i=0;i<samples;++i){
        auto& t=record.back(i);
        for(const auto* state:{&t.actual,&t.control})for(int p=0;p<6;p+=2){
            V pos((*state)[p]-128,(*state)[p+1]-128);
            span=FMath::Max(span,8.*FMath::CeilToDouble((pos.Size()+4.)/8.));
        }
    }
    const double zoom=288./span;
    auto where=[&](const qin::sky::State& v,int j){
        return core+V(v[j*2]-128,128-v[j*2+1])*zoom;
    };
    for(int i=1;i<=200;++i){
        const double phi=2.39996323*i+.01*FMath::Sin(double(i));
        const V a=core+V(FMath::Cos(phi),FMath::Sin(phi))*FMath::Sqrt(double(i))*21.6;
        Ink wh=alpha(chalk,.09f+.026f*(i%9));
        glow(a,.58+.08*(i%7),wh,alpha(wh,0),5);
    }
    for(int j=1;j<int(span/16)+1;++j)
        ring(core,j*16.*zoom,.83,alpha(gold,j%2?.133f:.225f),160);
    for(int h=0;h<4;++h){
        V a=unit(h,4);
        line(core+a*6.,core+a*294.,.9,alpha(gold,.2f),alpha(gold,.33f));
    }
    ring(core,318.,1.,alpha(gold,.68f),200);
    ring(core,314.,.85,alpha(gold,.29f),200);
    ring(core,296.,.72,alpha(gold,.43f),200);
    for(int j=0;j<144;++j){
        V a=unit(j,144);
        Ink mark=alpha(gold,j%6?.38f:.9f);
        line(core+a*(j%6?307.:299.),core+a*313.,j%6?1.:1.48,mark,mark);
        if(j%12==0)glow(core+a*318.,j%36?2.4:4.4,mark,mark,4);
    }
    ring(core,5.,1.,alpha(gold,.83f),24);
    for(int layer=twin?1:0;layer>=0;--layer){
        auto state=[&](int age,int p){
            auto& t=record.back(age);return where(layer?t.control:t.actual,p);
        };
        for(int p=0;p<3;++p){
            Ink c=layer?dim:colors[p];
            for(int age=samples-1;age>0;--age){
                V a=state(age,p),b=state(age-1,p);
                if((a-b).Size()<.01)continue;
                float fade=FMath::Square(1.f-float(age)/49.f);
                if(layer){
                    line(a,b,1.8,alpha(c,.12f+fade*.56f),alpha(c,.12f+fade*.56f));
                }else{
                    line(a,b,6.+fade*3.,alpha(c,.053f*fade),alpha(c,.067f*fade));
                    line(a,b,1.15+fade*1.9,alpha(c,.06f+fade*.85f),alpha(c,.06f+fade*.94f));
                    glow(a,1.36+.21*fade,alpha(c,.91f*fade),alpha(c,.6f*fade),8);
                }
            }
            V a=state(0,p);
            if(layer){ring(a,10.,1.6,alpha(chalk,.66f),32);continue;}
            glow(a,32.,alpha(c,.12f),alpha(c,0.f));
            glow(a,21.,alpha(c,.36f),alpha(c,0.f));
            glow(a,12.,alpha(c,.98f),alpha(c,0.f));
            glow(a,8.,chalk,c);
            ring(a,11.8,1.1,alpha(c,.82f),40);
            line(a-V(15,0),a+V(15,0),.82,alpha(c,.12f),alpha(c,.58f));
            for(double sign:{-1.,1.})line(a,a+V(0,sign*22),.92,alpha(chalk,.86f),alpha(c,.0f));
        }
    }
    FCanvasTriangleItem batch(tris,GWhiteTexture);
    batch.BlendMode=SE_BLEND_Translucent;
    Canvas->DrawItem(batch);
    Print(mid,cy-336,TEXT("北"),14,gold,1,2);
    Print(mid,cy+339,FString::Printf(TEXT("每环 16 格       原点   (128, 128)       半径  %d"),int(span)),15,pale,1,2);
    Print(mid-339,cy,TEXT("西"),14,gold,1,2);
    Print(mid+339,cy,TEXT("东"),14,gold,1,2);

    float x=mid-765,y=top;
    Fill(x,y,383,650,veil);
    Stroke(x,y,x+383,y,rule);
    Fill(x,y,53,3,gold);
    Print(x+25,y+47,TEXT("三 星 推 演"),32,rice,0,2);
    Print(x+358,y+48,TEXT("天 文 台"),16,gold,2,2);
    Print(x+26,y+92,TEXT("三颗等质量星体    /    平面离散模型"),16,pale,0,2);
    Stroke(x+25,y+121,x+358,y+121,rule);
    Print(x+25,y+154,TEXT("初始位置与速度"),18,rice,0,2);
    Print(x+358,y+154,TEXT("G    切换"),15,pale,2);
    for(int p=0;p<3;++p)Button(x+25+p*114,y+183,105,42,qview::Orbits[p],K::Orbit,p,D->Orbital==p,19,2);
    const int start=128+qin::sky::Initial[D->Orbital][0],initial=start^int(twin);
    Print(x+25,y+262,TEXT("甲星初始横坐标"),17,rice,0,2);
    Print(x+358,y+262,FString::Printf(TEXT("@E0      %d"),initial),18,gold,2,1);
    for(int k=0;k<8;++k){
        int value=qin::digit(initial,7-k);float pos=x+27+k*42.f;
        Signal(pos,y+292,29,value);
        Print(pos+14,y+338,dec(value),15,k==7?gold:pale,1);
        if(k==7)Edge(pos-4,y+288,37,37,gold,1.65f);
    }
    Button(x+25,y+367,333,46,twin?TEXT("B    恢复原值"):TEXT("B    翻转最低位，双机对照"),K::Twin,0,twin,17,2);
    Print(x+25,y+453,twin?TEXT("灰线为另一台阵列同步算出的原轨迹。"):TEXT("只改一位初值，比较两次推演。"),16,pale,0,2);
    Print(x+25,y+484,twin?FString::Printf(TEXT("最大单轴偏差     %d 格"),latest.deviation):TEXT("按 4 可查看程序和存储阵。"),17,twin?teal:pale,0,2);
    Stroke(x+25,y+514,x+358,y+514,rule);
    Print(x+25,y+548,TEXT("引力查表      16 × 16      软化半径  28"),16,rice,0,2);
    Print(x+25,y+585,TEXT("八位定点近似，结果仅用于演示。"),15,dim,0,2);
    Print(x+25,y+616,TEXT("任意两星单轴相距 120 格时停算。"),15,dim,0,2);

    x=mid+382;
    Fill(x,y,383,650,veil);
    Stroke(x,y,x+383,y,rule);Fill(x,y,53,3,gold);
    Print(x+25,y+40,TEXT("已推演"),18,rice,0,2);
    FString status=record.desync?TEXT("对照失步"):record.limit?TEXT("已到边界"):cpu.ended()?TEXT("已停机"):running?TEXT("运算中"):TEXT("暂停");
    Print(x+358,y+40,status,18,waiting?clay:teal,2,2);
    Print(x+23,y+97,FString::Printf(TEXT("%04llu"),cpu.issued),42,chalk,0,1);
    Print(x+359,y+99,TEXT("步"),19,pale,2,2);
    Stroke(x+25,y+142,x+358,y+142,rule);
    Print(x+25,y+175,TEXT("星体"),15,pale,0,2);Print(x+161,y+175,TEXT("坐标"),15,pale,1,2);Print(x+301,y+175,TEXT("速度"),15,pale,1,2);
    for(int p=0;p<3;++p){
        float v=y+222+p*48.f;
        Fill(x+25,v-5,10,10,colors[p]);
        Print(x+46,v,p==0?TEXT("甲"):p==1?TEXT("乙"):TEXT("丙"),19,colors[p],0,2);
        auto& a=latest.actual;
        Print(x+161,v,FString::Printf(TEXT("%d,  %d"),a[p*2],a[p*2+1]),19,chalk,1);
        Print(x+301,v,FString::Printf(TEXT("%+d,  %+d"),a[6+p*2],a[7+p*2]),18,rice,1);
    }
    Stroke(x+25,y+356,x+358,y+356,rule);
    if(waiting){
        Print(x+25,y+395,record.desync?TEXT("两份程序的输出时序不再一致。"):TEXT("坐标超出查表范围，已停止推演。"),16,clay,0,2);
        Print(x+25,y+432,TEXT("按 Enter 重算或按 G 切换初值。"),16,pale,0,2);
    }else{
        Print(x+25,y+395,TEXT("本步指令"),16,pale,0,2);
        int done=cpu.retired?int((cpu.retired+1)%105):0;
        Print(x+358,y+395,FString::Printf(TEXT("%d   /   105"),done),16,rice,2);
        Fill(x+25,y+420,333,3,rule);
        if(done)Fill(x+25,y+420,333.f*done/105.f,3,gold);
        Print(x+25,y+451,FString::Printf(TEXT("PC   %02X       ACC   %d"),cpu.pc,cpu.acc),16,pale);
        Print(x+358,y+451,qview::Name(cpu.ir),16,rice,2,1);
    }
    Stroke(x+25,y+483,x+358,y+483,rule);
    Print(x+25,y+517,TEXT("甲星 X    /    OUT"),16,pale);
    Print(x+358,y+516,cpu.issued?dec(cpu.out):TEXT("…"),20,gold,2,1);
    Print(x+25,y+559,TEXT("五十排回读"),16,pale,0,2);
    Print(x+358,y+557,D->Relay.arrived?dec(D->Relay.last):TEXT("…"),20,teal,2,1);
    Button(x+25,y+584,333,44,TEXT("4    查看指令与存储阵"),K::View,4,false,17,2);

    y=H-81;x=mid-622;
    Button(x,y,155,45,TEXT("Enter   重算"),K::Run,0,waiting,17);
    Button(x+167,y,169,45,running?TEXT("空格   暂停"):waiting?TEXT("空格   重算"):TEXT("空格   继续"),K::Pause,0,running,17);
    Button(x+348,y,148,45,TEXT("N   推一步"),K::Epoch,0,false,17);
    Button(x+508,y,148,45,TEXT("J   一条指令"),K::Step,0,false,17);
    Button(x+668,y,133,45,TEXT("R   复位"),K::Reset,0,false,17);
    Button(x+834,y,46,45,TEXT("−"),K::Faster,-1,false,24);
    Print(x+975,y+21,FString::Printf(TEXT("目标   %g 步 / 秒"),qview::OrbitRates[D->OrbitSpeed]),16,rice,1);
    Button(x+1070,y,46,45,TEXT("+"),K::Faster,1,false,23);
    Button(x+1131,y,113,45,TEXT("Z   天象"),K::View,9,false,17);
}

