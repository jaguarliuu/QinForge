#include "QinMode.h"
#include "QinOverlay.h"

// The two executions start with identical flags. The second input of the XOR
// changes in shot three. We wait for the output cloth to settle before writing
// its measured bit to RAM. Only the reference retains its original 174.
void AQinMode::EpochFilm(double t,double before)
{
    GateA=false;
    GateB=t>=13.25;
    if(t>=11.&&t<13.2&&GateReady&&!GateY)GateTests|=1;
    if(t>=14.1&&t<16.5&&GateReady&&GateY)GateTests|=2;
    if(t>=18.25&&!bSentA&&GateReady){
        bSentA=true;
        auto& field=Unit->field;
        qin::Byte x=field.read(qin::sky::X0);
        field.write(qin::sky::X0,qin::put(x,0,GateY?1:0),false);
        Sky.samples=0;Sky.measure(*Unit);
        if(x==174&&Sky.back().actual[0]==175&&Sky.back().control[0]==174)GateTests|=4;
        UE_LOG(LogTemp,Display,TEXT("QIN_EPOCH cloth=%d address=E0 old=%d new=%d"),GateY,x,field.read(qin::sky::X0));
    }
    // 7 steps, a deliberate hold, and 21 steps. The last projection is
    // allowed to settle before the final packet reaches the return drums.
    const double duration=15.75/21.;
    const double phase=t<29.?FMath::Clamp((t-21.5)/.75,0.,7.):7.+FMath::Clamp((t-29.)/duration,0.,21.);
    const uint64 wanted=uint64(FMath::Min(2939,FMath::FloorToInt(phase*105.)));
    while(!Unit->ended()&&Unit->retired<wanted&&!Sky.limit&&!Sky.desync){
        Unit->instruction();
        if(Sky.observe(*Unit)){
            EpochAt=Now;
            Relay.transmit(Unit->out);
            const auto& sample=Sky.back();
            if(Unit->issued==7&&sample.actual[4]==164&&sample.control[4]==160&&sample.deviation==4)GateTests|=8;
            if(Unit->issued==28&&Sky.limit&&sample.actual[3]-sample.actual[1]==128)GateTests|=16;
            UE_LOG(LogTemp,Display,TEXT("QIN_EPOCH n=%llu t=%.4f actual=%d,%d %d,%d %d,%d control=%d,%d %d,%d %d,%d drift=%d bound=%d"),
                Unit->issued,t,sample.actual[0],sample.actual[1],sample.actual[2],sample.actual[3],sample.actual[4],sample.actual[5],
                sample.control[0],sample.control[1],sample.control[2],sample.control[3],sample.control[4],sample.control[5],sample.deviation,Sky.limit);
        }
    }
    if(int(t*4.)!=int(before*4.))EpochCount=Unit->retired;
    RelayAge+=t-before;
    while(RelayAge>=.052){
        Relay.shift(Unit->field);
        RelayAge-=.052;
    }
    TransitPhase=FMath::Clamp((Now-EpochAt)/.75,0.,1.);
    const auto ease=[t](double a,double b){return FMath::SmoothStep(a,b,t);};
    Order=float(.31*ease(1.,4.3)+.69*ease(12.01,14.69)-.22*ease(46.,52.));
    EpochCamera(t);
}

void AQinMode::EpochCamera(double t)
{
    constexpr double cuts[]={0.,5.75,10.5,16.5,21.5,26.75,31.25,35.75,39.875,45.75,49.875,56.};
    int track=0;
    while(track<10&&t>=cuts[track+1])++track;
    const bool cut=CutIndex!=track;
    CutIndex=track;
    const double u=FMath::Clamp((t-cuts[track])/(cuts[track+1]-cuts[track]),0.,1.);
    const double k=FMath::Lerp(u,u*u*(3.-2.*u),.48);
    const auto v=[k](FVector a,FVector b){return FMath::Lerp(a,b,k);};
    const auto f=[k](double a,double b){return float(FMath::Lerp(a,b,k));};
    const auto head=[&](FVector p,double pitch,double yaw,float angle,float focus=0.f,float stop=2.6f){
        SetPose(FQinPose(p,FRotator(pitch,yaw,0),angle),cut);
        SetFocus(focus,stop);
    };
    const auto look=[&](FVector p,FVector subject,float angle,float focus=0.f,float stop=2.6f){
        SetPose(FQinPose(p,subject,angle),cut);
        SetFocus(focus<0.f?(subject-p).Size():focus,stop);
    };
    switch(track){
        case 0:
            head(v({-174.,-.41,109.68},{-158.,.08,109.39}),f(6.9,5.9),f(2.1,1.2),f(78.,69.));break;
        case 1:
            head(v({-150.98,-9.67,109.56},{-149.37,-7.72,108.87}),f(6.2,8.5),f(3.,-.76),f(61.,57.),f(7.2,6.12),4.4f);break;
        case 2:
            look(v({-17.61,4.82,1.52},{-16.4,2.87,1.56}),v({-12.35,2.675,1.71},{-12.49,2.485,1.863}),
                    f(42.,45.),-1.f,2.3f);break;
        case 3:
            // Byte E0 spans columns 44 through 51 in row 45 (zero based).
            head({5460.,1800.,808.},-89.99,0.,68.);break;
        case 4:
            head(v({1350.,-571.,404.},{2424.,-693.,939.}),f(-14.,-45.),f(27.,18.),f(73.,65.));break;
        case 5:
            head(v({-137.44,1.46,109.688},{-135.96,1.11,109.63}),f(3.6,4.7),f(5.,6.),f(78.,72.));break;
        case 6:
            head(v({-5.73,-4.1,1.39},{-5.26,.547,1.799}),f(6.1,9.6),f(4.8,-5.2),f(79.,74.));break;
        case 7:
            head(v({893.,-214.,67.},{1448.,222.,165.}),f(1.3,4.05),f(7.,-3.),f(81.,74.));break;
        case 8:
            head(v({-135.96,.64,109.57},{-134.59,.49,109.41}),f(6.4,4.2),f(-1.,2.36),f(78.,77.));break;
        case 9:
            look(v({-67.44,-6.8,56.9},{-58.4,1.09,62.78}),v({-93.48,.01,54.3},{-93.1,-.063,54.24}),f(61.,52.));break;
        default:
            head(v({-134.67,.69,109.54},{-140.45,.81,110.07}),f(5.6,7.2),f(2.79,.03),f(74.,71.));break;
    }
    if(cut&&bAutoCapture&&track>0)Preroll=12;
    if(cut)UE_LOG(LogTemp,Display,TEXT("QIN_CUT orbit %02d frame=%d t=%.4f"),track,FilmFrame,t);
}

void AQinOverlay::EpochText()
{
    const double t=D->MovieTime;
    const float m=W*.5f,cy=H*.5f;
    const auto& cpu=*D->Unit;
    if(!D->Sky.samples)return;
    const auto& ep=D->Sky.back();
    auto ramp=[t](double a,double b){return float(FMath::SmoothStep(a,b,t));};
    auto show=[&](double a,double b,double rise=.39){return ramp(a,a+rise)*(1.f-ramp(b-rise,b));};
    auto alpha=[](Ink c,float a){c.A*=a;return c;};
    const Ink rice(.99f,.881f,.69f,1),pale(.76f,.699f,.597f,1),gold(.97f,.627f,.263f,1);
    const Ink teal(.251f,.902f,.795f,1),white(.99f,.97f,.86f,1),coal(.002f,.002f,.002f,1),ember(.99f,.32f,.136f,1);
    auto mark=[&](float x,float y,float w,int bit,float a){
        Fill(x,y,w,w,alpha(bit?coal:white,a));Edge(x,y,w,w,alpha(pale,a));
    };
    auto lower=[&](float a,const FString& main,const FString& sub){
        Shade(0,H-269,W,269,.87f*a,true);
        Print(m,H-112,main,27,alpha(rice,a),1,2);
        Stroke(m-33,H-82,m+33,H-82,alpha(gold,a));
        Print(m,H-52,sub,17,alpha(pale,a),1,2);
    };
    if(D->bFilmInfo){
        float a=show(.68,5.58,.74);
        if(a>.001f){
            Shade(0,H-354,W,354,.92f*a,true);
            Print(m,H-187,TEXT("天    枢      /      贰"),17,alpha(gold,a),1,2);
            Print(m,H-118,TEXT("一 位 之 差"),52,alpha(rice,a),1,2);
            Stroke(m-98,H-60,m+98,H-60,alpha(gold,a));
        }
        a=show(5.89,10.35,.56);
        if(a>.001f)lower(a,TEXT("三颗星的初始位置和速度，写进十二个字节"),TEXT("等质量   ·   八位离散模型"));
        a=show(10.78,16.31);
        if(a>.001f){
            const int bit=D->GateReady?int(D->GateY):-1;
            Shade(0,H-247,W,247,.87f*a,true);
            Print(m-22,H-92,TEXT("异或门输出"),24,alpha(rice,a),2,2);
            if(bit>=0)mark(m+13,H-103,23,bit,a);
            Print(m+58,H-91,bit<0?TEXT("换旗"):FString::FromInt(bit),24,alpha(rice,a),0,2);
        }
        a=show(16.64,21.37);
        if(a>.001f){
            const int val=cpu.field.read(224);
            const float horizontal=FMath::Min(W,H*16.f/9.f),span=horizontal/(1616.f*FMath::Tan(FMath::DegreesToRadians(34.f)));
            const float pitch=100.f*span;
            Shade(0,0,W,cy-84,.89f*a);
            Print(m,cy-221,TEXT("甲星初始横坐标      /      存储阵   E0"),24,alpha(rice,a),1,2);
            for(int j=0;j<8;++j){
                float x=m+(j-3.5f)*pitch;
                int value=qin::digit(val,7-j);
                Edge(x-pitch*.48f,cy-pitch*.583f,pitch*.96f,pitch*1.166f,alpha(gold,(j==7?1.f:.28f)*a),j==7?2.4f:1.f);
                mark(x-10,cy-139,20,value,a);
                Print(x,cy+128,FString::FromInt(value),24,alpha(j==7?gold:white,a),1,1);
            }
            Shade(0,cy+147,W,H-cy-147,.94f*a,true);
            Print(m,H-106,val==174?TEXT("174"):FString::Printf(TEXT("174      →      %d"),val),35,alpha(white,a),1,1);
            Print(m,H-53,TEXT("只翻转最低位"),18,alpha(gold,a),1,2);
        }
        a=show(21.72,26.57,.42);
        if(a>.001f){
            lower(a,FString::Printf(TEXT("已执行   %llu   条指令"),D->EpochCount),
                TEXT("同一段程序   ·   两份初值   ·   每轮一百零五条指令"));
        }
        a=show(26.91,31.08,.38);
        if(a>.001f&&D->Sky.samples>=8){
            const auto& seventh=D->Sky.back(unsigned(D->Sky.samples-8));
            const float x=W*.727f,y=H*.674f;
            Shade(0,H-451,W,451,.88f*a,true);
            Print(x,y-14,TEXT("第 七 步    /    丙星横坐标"),21,alpha(rice,a),1,2);
            Stroke(x-196,y+19,x+196,y+19,alpha(gold,.8f*a));
            Print(x-99,y+58,TEXT("原始"),18,alpha(pale,a),1,2);
            Print(x+99,y+58,TEXT("改写"),18,alpha(gold,a),1,2);
            Print(x-99,y+108,FString::FromInt(seventh.control[4]),34,alpha(white,a),1,1);
            Print(x+99,y+108,FString::FromInt(seventh.actual[4]),34,alpha(ember,a),1,1);
            Print(x,y+170,FString::Printf(TEXT("相差   %d   格"),seventh.deviation),21,alpha(rice,a),1,2);
        }
        a=show(31.56,35.45,.6);
        if(a>.001f)lower(a,TEXT("旗阵每输出一次，天上的位置随之改变"),TEXT("天象投影   /   每步读取三组坐标"));
        a=show(36.04,39.63,.48);
        if(a>.001f){
            Shade(0,H-218,W,218,.85f*a,true);
            Print(m,H-86,FString::Printf(TEXT("第  %02llu  步          最大单轴偏差   %d  格"),cpu.issued,ep.deviation),23,alpha(rice,a),1,2);
        }
        a=show(45.93,49.77,.33);
        if(a>.001f){
            Shade(0,H-224,W,224,.85f*a,true);
            const int value=D->ReadDials();
            FString stamp=value<0?TEXT("翻板回转"):qview::Bits(value)+TEXT("       /       ")+FString::FromInt(value);
            Print(m,H-72,TEXT("甲星横坐标     ·     回读       ")+stamp,22,alpha(rice,a),1,2);
        }
        a=show(50.14,55.24,.67);
        if(a>.001f&&D->Sky.limit){
            Shade(0,H-294,W,294,.90f*a,true);
            const float x=W*.677f;
            Print(x,H-151,FString::Printf(TEXT("第 %llu 步   ·   推演停止"),cpu.issued),32,alpha(rice,a),1,2);
            Stroke(x-82,H-107,x+82,H-107,alpha(gold,a));
            Print(x,H-68,FString::Printf(TEXT("两星纵向相距 %d 格，超出查表上限 119 格"),ep.actual[3]-ep.actual[1]),19,alpha(pale,a),1,2);
        }
    }
    const float fade=1.f-show(0.,55.96,1.04);
    if(fade>.001f)Fill(0,0,W,H,Ink(0.f,0.f,0.f,fade));
    if(D->bHold){
        Shade(0,H-160,W,160,.97f,true);
        Print(m,H-43,TEXT("已暂停      /      空格  继续      Esc  返回"),19,teal,1);
    }
}

