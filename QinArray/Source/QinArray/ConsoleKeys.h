#pragma once
#include "CoreMinimal.h"
#include "Computer/Machine.h"
enum class EQinCmd : uint8 {
    None,View,ToggleHUD,Help,Exit,Run,Pause,Step,Micro,Reset,Faster,Op,Pick,Flip,Change,Digit,Erase,Enter,Cancel,
    Gate,GateA,GateB,Pair,TruthLoop,Program,Reload,Inspect,Rewrite,Probe,Alter,Watch,Facing,Detail,Zoom,Shield,Place,Modify,NextBit,Close,Music,Film,Epoch,Orbit,Twin,WatchSky,GoHome,Stop,Resume,Write,Banner,DoubleSeed,NextRule,TileRule,Illustrate,Overlook,Hands,Seat,Invert,SaveReading,Edict
};
namespace qview {
    struct FStop {int32 Camera;const TCHAR* Label;};
    constexpr FStop Walk[]={
        {5,TEXT("层台")},{11,TEXT("百阙")},{25,TEXT("登阶")},{31,TEXT("回盘")},{13,TEXT("朝堂")},{18,TEXT("朝会")},
        {16,TEXT("观星")},{17,TEXT("合璧")},{24,TEXT("临风")},{10,TEXT("执笏")},
        {9,TEXT("垂旒")},{1,TEXT("王台")},{21,TEXT("远眺")},{3,TEXT("前阵")},
        {15,TEXT("入列")},{22,TEXT("队列")},{8,TEXT("执旗")},{23,TEXT("回令")},{6,TEXT("山河")},{7,TEXT("阵心")}
    };
    constexpr qin::Op Choices[]={
        qin::Op::ADDI,qin::Op::SUBI,qin::Op::ANDI,qin::Op::ORI,qin::Op::XORI,
        qin::Op::NANDI,qin::Op::NOT,qin::Op::SHL,qin::Op::SHR};
    constexpr const TCHAR* Short[]={TEXT("+"),TEXT("−"),TEXT("AND"),TEXT("OR"),TEXT("XOR"),TEXT("NAND"),TEXT("NOT"),TEXT("SHL"),TEXT("SHR")};
    constexpr const TCHAR* GateNames[]={TEXT("与"),TEXT("或"),TEXT("异或"),TEXT("与非"),TEXT("非"),TEXT("或非"),TEXT("同或")};
    constexpr const TCHAR* Gates[]={TEXT("AND"),TEXT("OR"),TEXT("XOR"),TEXT("NAND"),TEXT("NOT"),TEXT("NOR"),TEXT("XNOR")};
    constexpr const TCHAR* Programs[]={TEXT("十数求和"),TEXT("斐波那契"),TEXT("累加乘法"),TEXT("循环移位"),TEXT("最大公约数"),TEXT("自编竹简"),TEXT("三星推演"),TEXT("案上新简"),TEXT("三日图")};
    constexpr const TCHAR* Objectives[]={TEXT("10 + 9 + … + 1"),TEXT("1, 2, 3, 5, …, 233"),TEXT("13 × 11"),TEXT("单个高位循环，手动暂停"),TEXT("GCD (84, 36)"),TEXT("user.qin"),TEXT("甲星横坐标   /   每轮 105 条指令"),TEXT("E  回到书案    ·    F9  读外部文件"),TEXT("查表并输出 32 字节    /    16 × 16")};
    constexpr double OrbitRates[]={.25,.5,1.,2.,4.,8.};
    constexpr const TCHAR* Orbits[]={TEXT("共旋"),TEXT("交会"),TEXT("守中")};
    constexpr const TCHAR* Stages[]={TEXT("取指"),TEXT("译码"),TEXT("运算"),TEXT("写回"),TEXT("停机"),TEXT("非法操作码")};
    constexpr double Rates[]={.75,2.0,5.,12.,28.,60.};
    inline bool Truth(int32 Mode,bool A,bool B){
        switch(Mode){
            case 0:return A&&B;
            case 1:return A||B;
            case 2:return A!=B;
            case 3:return !(A&&B);
            case 4:return !A;
            case 5:return !(A||B);
            default:return A==B;
        }
    }
    inline FString Bits(int V){
        FString S;
        for(int i=7;i>=0;--i)S.AppendChar((V&(1<<i))?'1':'0');
        return S;
    }
    inline FString Name(qin::Op Cmd){return UTF8_TO_TCHAR(qin::mnemonic[int(Cmd)]);}
    inline int Wrap(int a,int n){return (a%n+n)%n;}
}
