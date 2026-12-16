#include "QinMode.h"

void AQinMode::BeginEdict(int OpIndex,int A,int B,bool Flip)
{
    if(bMovie||Rig.active()||!Unit||OpIndex<0||OpIndex>=UE_ARRAY_COUNT(qview::Choices))return;
    Edict={};Edict.active=true;Edict.op=OpIndex;Edict.flip=Flip;
    Edict.left=qin::Byte(A);Edict.right=OpIndex>=6?0:qin::Byte(B);
    Edict.priorCaption=bFilmInfo;
    if(!bAutoCapture)bFilmInfo=true;
    ShowFilm(true,false,true);
    UE_LOG(LogTemp,Display,TEXT("QIN_EDICT order=%d a=%d b=%d invert=%d"),OpIndex,int(Edict.left),int(Edict.right),Flip);
}

FString AQinMode::EdictLine(bool WithResult)const
{
    int a=Edict.sampled?Edict.effective:Edict.left;
    const TCHAR* symbol=qview::Short[Edict.op];
    FString eq=Edict.op>=6?FString::Printf(TEXT("%s  %d"),symbol,a):
        FString::Printf(TEXT("%d  %s  %d"),a,symbol,int(Edict.right));
    if(WithResult&&Relay.arrived)eq+=FString::Printf(TEXT("   →   %d"),int(Relay.last));
    return eq;
}

// 万旗 | An unbroken flight. The crew at the gate really supplies bit zero.
// Camera time controls when a computation may take place, never its answer.
void AQinMode::River(double t,double before)
{
    auto& field=Unit->field;
    const auto cross=[&](double point){return before<point&&t>=point;};
    const auto ease=[&](double a,double b){return FMath::SmoothStep(a,b,t);};
    const auto read=[&](int x,int row){return field.poll(row*qin::Cols+x,qin::Wire::High);};
    Gate=2;
    GateA=Edict.active&&Edict.firstPin();
    GateB=Edict.active?Edict.secondPin(t):t>=7.67;
    if(cross(7.40)){
        if(GateReady&&GateY==GateA)GateTests|=1;
        UE_LOG(LogTemp,Display,TEXT("QIN_RIVER XOR=%d0 t=%.3f steady=%d read=%d"),GateA,t,GateReady,GateY);
    }
    if(Edict.active){
        if(Edict.latch(t,GateReady,GateY)){
            Unit->bench(qview::Choices[Edict.op],Edict.effective,Edict.right);
            if(Edict.accepted()&&field.read(240)==Edict.effective&&field.read(241)==Edict.right)GateTests|=2;
            UE_LOG(LogTemp,Display,TEXT("QIN_EDICT XOR=%d%d t=%.3f steady=%d read=%d A=%d B=%d invert=%d"),
                GateA,GateB,t,GateReady,GateY,field.read(240),field.read(241),Edict.flip);
        }
        if(!Edict.sampled&&t>=qin::Edict::GiveUpAt){
            UE_LOG(LogTemp,Error,TEXT("QIN_EDICT missing stable gate output"));
            if(bAutoCapture)FPlatformMisc::RequestExit(false);
            else {ShowFilm(false);Say(TEXT("未读到稳定的旗面    /    停止本次发令，原阵已恢复"));}
            return;
        }
    }else if(cross(10.40)){
        const qin::Byte data=12|int(GateReady&&GateY);
        Unit->bench(qin::Op::ADDI,data,29);
        if(data==13&&field.read(240)==13)GateTests|=2;
        UE_LOG(LogTemp,Display,TEXT("QIN_RIVER XOR=01 t=%.3f steady=%d read=%d A=%d"),t,GateReady,GateY,field.read(240));
    }
    Order=float(ease(26.88,29.44)*(1.-.17*ease(35.,39.5)));
    const double wave=FMath::Max(0.,t-28.87);
    Sweep=float(FMath::Min(-310.+wave*(241.+48.2*wave),10000.));
    const int steps=t<30.05?0:t>=61.25?9:FMath::Min(8,1+int((t-30.05)/1.06));
    while(Unit->ticks<uint64(steps)&&!Unit->ended()){
        Unit->step();
        if(Unit->ended())Relay.transmit(Unit->out);
        UE_LOG(LogTemp,Display,TEXT("QIN_RIVER ALU t=%.4f tick=%d y=%d issued=%d"),t,int(Unit->ticks),Unit->adder.y,int(Unit->issued));
    }
    if(cross(43.0)){
        if(Unit->ticks==8&&!Unit->issued&&(Edict.active?
            (Edict.matches(*Unit)&&qin::Edict::sumLine(field)==Unit->adder.y):Unit->adder.y==42))GateTests|=4;
        Voyage.begin(field,Relay,qin::Banner::Rule);
        if(Edict.active)qin::Edict::plant(field);
        else field.relay(30,field.read(240)&1);
    }
    if(t>=43.){
        const int row=FMath::Min(qin::Rows-1,int((t-43.)/.31));
        while(Voyage.row<row)Voyage.advance(field);
    }
    if(cross(59.15)){
        // Independent bit-parallel check against actual votes, all 3000 cells.
        uint64 expected=Edict.active?qin::Edict::seed(Unit->adder.y):(1ull<<30);
        int mismatch=0,population=0;
        for(int y=0;y<qin::Rows;++y){
            for(int x=0;x<qin::Cols;++x){
                const int v=read(x,y);
                mismatch+=v!=((expected>>x)&1);
                population+=v;
            }
            expected=((expected<<1)^(expected>>1))&((1ull<<qin::Cols)-1);
        }
        if(!mismatch&&Voyage.row==49)GateTests|=8;
        UE_LOG(LogTemp,Display,TEXT("QIN_RIVER rule=%d rows=%d population=%d errors=%d"),Voyage.code,Voyage.row+1,population,mismatch);
    }
    if(t>=61.25){
        const int hops=FMath::Min(qin::Rows+1,1+int((t-61.25)/.119));
        while(Relay.cycles<hops){
            Relay.shift(field);
            const int row=Relay.cycles-1;
            for(int x=0;x<qin::Cols;++x)if(qin::Dispatch::desk(x,row))field.relay(row*qin::Cols+x,1);
            if(Relay.arrived){
                if(Edict.active)qin::Edict::writeBoard(Voyage,Relay.last);
                else Voyage.board(Relay.last);
                Voyage.painted=0;
                if(Relay.arrived==1&&Relay.last==(Edict.active?Unit->adder.y:42)&&!Relay.faults)GateTests|=16;
                UE_LOG(LogTemp,Display,TEXT("QIN_RIVER t=%.4f received=%d errors=%d"),t,Relay.last,Relay.faults);
            }
        }
    }
    if(t>=67.66&&Relay.arrived){
        const int rows=FMath::Min(qin::Rows,1+int((t-67.66)/.119));
        while(Voyage.painted<rows){
            const int y=qin::Rows-1-Voyage.painted++;
            for(int i=y*qin::Cols;i<(y+1)*qin::Cols;++i)field.relay(i,Voyage.color[i]);
        }
    }
    if(cross(74.81)){
        int value=0,mismatch=0;
        for(int bit=0;bit<8;++bit)value|=int(read(50-bit*6,7))<<bit;
        for(int i=0;i<qin::Units;++i)mismatch+=field.poll(i,qin::Wire::High)!=Voyage.color[i];
        const bool face=Edict.active?(value==Relay.last&&Unit->zero==int(value==0)&&Edict.matches(*Unit)&&
            qin::Edict::decimal(field,value<10?1:value<100?2:3)==value):
            (value==42&&read(20,38)&&!read(15,30)&&!read(40,38)&&!read(40,17)&&!read(34,24)&&read(37,24));
        if(!mismatch&&face)GateTests|=32;
        if(ReadDials()==value&&value==Unit->out&&Unit->issued==1)GateTests|=64;
        UE_LOG(LogTemp,Display,TEXT("QIN_RIVER field=%d dials=%d cpu=%d mismatch=%d mask=%d"),value,ReadDials(),Unit->out,mismatch,GateTests);
    }
    RiverCamera(t);
}


// Non-uniform shape-preserving cubic track (metres, degrees). A short
// symmetric low-pass removes acceleration discontinuities at the knots.
// No world teleport, second camera, projection swap or history reset.
void AQinMode::RiverCamera(double t)
{
    static constexpr double key[][10]={
        // time      x        y       z      pitch   yaw    roll    hfov    focus     f/
        { -1.0,  -14.43,    1.97,    1.49,     5.6,  18.2,   0.0,   34.5,   2.01,   1.8},
        {  2.1,  -14.85,    2.45,    1.56,     4.4,   7.1,    .2,   36.0,   2.34,   1.65},
        {  4.6,  -16.50,    2.76,    1.54,     3.9,   -.3,    .4,   42.5,   4.01,   1.91},
        {  6.7,  -19.74,     .58,    1.46,      .6,   1.6,    .0,   55.5,   7.62,   2.65},
        {  9.3,  -20.59,    -.67,    1.48,     -.5,   4.8,    .0,   55.0,   8.84,   3.21},
        { 11.5,  -21.38,    -.97,    1.59,     -.9,   6.3,    .1,   55.0,   9.57,   4.1},
        { 13.7,  -26.16,    -.53,    3.51,    -5.4,   3.7,    .3,   58.1,  15.20,   5.1},
        { 15.2,  -34.91,    1.25,   13.92,   -12.5,   1.7,    .7,   62.5,  42.60,   5.6},
        { 17.8,  -62.41,    6.46,   56.75,   -16.2,   1.2,   1.4,   69.6, 164.00,   6.3},
        { 20.3,  -96.71,    6.98,   97.41,   -13.3,   1.1,    .7,   73.7, 246.70,   7.0},
        { 22.5, -119.80,    3.32,  110.85,    -9.2,   1.4,    .1,   72.2,  51.00,   7.0},
        { 23.9, -129.27,    1.43,  111.32,    -8.1,   1.8,    .0,   70.2,   7.94,   7.0},
        { 25.3, -133.36,     .71,  109.96,    -8.5,   2.3,    .0,   69.3,   4.94,   6.6},
        { 27.6, -134.48,     .20,  109.47,    -7.4,   3.7,    .0,   66.8,   5.47,   5.8},
        { 30.3, -135.14,    -.51,  109.63,    -8.9,   5.3,    .0,   64.4,   6.15,   5.8},
        { 33.5, -138.42,    -.37,  109.94,    -7.4,   3.4,    .0,   60.5,   9.73,   6.3},
        { 36.2, -152.14,     .11,  110.12,    -4.2,   1.4,    .0,   57.8,  25.10,   6.4},
        { 38.3, -171.27,     .26,  113.76,    -4.6,    .8,    .0,   60.9,  49.21,   6.7},
        { 40.1, -209.92,    -.24,  154.00,   -14.1,    .4,    .1,   67.9, 120.00,   7.0},
        { 41.9, -301.75,   -5.40,  262.61,   -23.6,    .4,    .4,   72.6, 340.00,   7.0},
        { 44.5, -762.14,  -69.87,  878.32,   -30.7,   1.4,    .6,   78.2,1950.00,   7.0},
        { 47.7,-1994.81, -282.25, 3262.14,   -39.3,   3.2,    .8,   76.2,3889.00,   7.0},
        { 51.6,-2897.07, -310.10, 6084.50,   -49.1,   3.3,    .2,   71.6,6812.00,   7.0},
        { 55.4,-1660.77, -152.10, 7910.40,   -60.9,   2.1,    .0,   70.9,8200.00,   7.0},
        { 60.1, 1665.16,  -21.03, 8840.20,   -81.4,    .7,    .0,   71.2,8870.00,   7.0},
        { 64.9, 3000.00,     .00, 8875.00,   -89.99,   .0,    .0,   70.8,8875.00,   7.0},
        { 71.0, 3000.00,     .00, 8626.00,   -89.99,   .0,    .0,   70.0,8626.00,   7.0},
        { 76.9, 3000.00,     .00, 9050.00,   -89.99,   .0,    .0,   72.0,9050.00,   7.0},
        { 81.0, 3000.00,     .00,10500.00,   -89.99,   .0,    .0,   75.0,10500.00,   7.0}
    };
    constexpr int last=UE_ARRAY_COUNT(key)-1;
    double path[10]{},amount=0.;
    for(int k=-8;k<=8;++k){
        const double value=t+.081*k;
        const double weight=FMath::Exp(-k*k*.064);
        amount+=weight;
        int i=0;
        while(i<last-1&&value>key[i+1][0])++i;
        const double width=key[i+1][0]-key[i][0];
        const double u=FMath::Clamp((value-key[i][0])/width,0.,1.);
        for(int j=1;j<10;++j){
            auto slope=[j](int n){return (key[n+1][j]-key[n][j])/(key[n+1][0]-key[n][0]);};
            auto rate=[&](int n){
                if(n==0)return slope(0);
                if(n==last)return slope(last-1);
                const double a=slope(n-1),b=slope(n);
                if(a*b<=0.)return 0.;
                const double l=key[n][0]-key[n-1][0],r=key[n+1][0]-key[n][0];
                return 3.*(l+r)/((l+2.*r)/a+(2.*l+r)/b);
            };
            path[j]+=weight*(FMath::Lerp(key[i][j],key[i+1][j],u*u*(3.-2.*u))+
                          width*u*(1.-u)*((1.-u)*rate(i)-u*rate(i+1)));
        }
    }
    for(double& v:path)v/=amount;
    const bool start=CutIndex<0;
    if(start)UE_LOG(LogTemp,Display,TEXT("QIN_CUT 00 one take"));
    CutIndex=0;
    SetPose(FQinPose({path[1],path[2],path[3]},FRotator(path[4],path[5],path[6]),float(path[7])),start);
    SetFocus(float(path[8]),float(path[9]));
}

