#pragma once
#include "Legions.h"

namespace qin {
enum class Op : Byte {
    HLT, LDI, LDA, STA, ADDI, ADD, SUBI, SUB, ANDI, AND, ORI, OR,
    XORI, XOR, NANDI, NAND, NOT, SHL, SHR, JMP, JZ, JNZ, JC, JNC, Output, NOP, Lookup, Exchange, Count
};
constexpr const char* mnemonic[]={
    "HLT","LDI","LDA","STA","ADDI","ADD","SUBI","SUB","ANDI","AND","ORI","OR",
    "XORI","XOR","NANDI","NAND","NOT","SHL","SHR","JMP","JZ","JNZ","JC","JNC","OUT","NOP","ROM","SWAP"
};
static_assert(sizeof(mnemonic)/sizeof(*mnemonic)==int(Op::Count));
constexpr bool alu(Op op){return op>=Op::ADDI && op<=Op::SHR;}
constexpr bool memory(Op op){
    return op==Op::LDA||op==Op::ADD||op==Op::SUB||op==Op::AND||op==Op::OR||op==Op::XOR||op==Op::NAND;
}
constexpr bool requiresArg(Op op){return (op>=Op::LDI&&op<=Op::NAND)||(op>=Op::JMP&&op<=Op::JNC);}
constexpr bool minus(Op op){return op==Op::SUBI||op==Op::SUB;}
constexpr bool ripple(Op op){return op>=Op::ADDI&&op<=Op::SUB;}
constexpr bool calcGate(Op op,Byte a,Byte b){
    switch(op){
        case Op::AND:case Op::ANDI:return a&&b;
        case Op::ORI:case Op::OR:return a||b;
        case Op::NOT:return !a;
        case Op::NANDI:case Op::NAND:return !(a&&b);
        default:return a!=b;
    }
}
// Physical register paths across each slice. Branches are sampled after the
// preceding link. The same single-bit logic is used by both machine modes.
enum Relay : int {
    APC=0, Opcode=7, Operand=14, MemBus=21, Acc=28, Src=35,
    PinA=42,PinB=43,PinC=44,Inv=45,GateP=46,GateG=47,GateH=48,
    GateS=49,GateC=50,GateOR=51,GateAND=52,GateXOR=53,GateNAND=54,GateNOT=55,
    GateShift=56, Mux=57, Carry=58, Sum=59, Spindle=60, LineSync=61, BitSelect=62,
    ResultBus=63, Latch=70, Port=77, Status=84, Clock=91, AddressBus=98, ReturnBus=105, Echo=112
};
struct Slice {
    Byte a=0,b=0,cin=0,eff=0,p=0,g=0,h=0,s=0,out=0,cout=0;
};
struct ALU {
    std::array<Slice,8> trace{};
    Op op=Op::ADDI;
    Byte a=0,b=0,y=0,c=0;
    int bits=0;
    void start(Op cmd, Byte left,Byte right){
        *this=ALU{};op=cmd;a=left;b=right;c=Byte(minus(op));
    }
    template<class Pins> void step(Pins& hw){
        if(bits>=8)return;
        const int i=bits;
        auto& t=trace[i];
        auto drive=[&](int node,Byte x,Byte z,Byte v){
            return hw.drive(i,node,x,z,v);
        };
        t.a=drive(PinA,digit(a,i),1,digit(a,i));
        t.b=drive(PinB,digit(b,i),1,digit(b,i));
        t.cin=drive(PinC,c,1,c);
        t.eff=drive(Inv,t.b,Byte(minus(op)),t.b^Byte(minus(op)));
        t.p=drive(GateP,t.a,t.eff,t.a^t.eff);
        t.g=drive(GateG,t.a,t.eff,t.a&t.eff);
        t.h=drive(GateH,t.p,t.cin,t.p&t.cin);
        t.s=drive(GateS,t.p,t.cin,t.p^t.cin);
        t.cout=drive(GateC,t.g,t.h,t.g|t.h);
        Byte ored=drive(GateOR,t.a,t.b,t.a|t.b);
        Byte anded=drive(GateAND,t.a,t.b,t.a&t.b);
        Byte xored=drive(GateXOR,t.a,t.b,t.a^t.b);
        Byte nanded=drive(GateNAND,t.a,t.b,Byte(!anded));
        Byte notted=drive(GateNOT,t.a,1,Byte(!t.a));
        Byte shift=op==Op::SHR?(i==7?0:digit(a,i+1)):(i==0?0:digit(a,i-1));
        shift=drive(GateShift,t.a,shift,shift);
        Byte v=0;
        switch(op){
            case Op::ADD:case Op::ADDI:case Op::SUB:case Op::SUBI:v=t.s;break;
            case Op::AND:case Op::ANDI:v=anded;break;
            case Op::OR:case Op::ORI:v=ored;break;
            case Op::XOR:case Op::XORI:v=xored;break;
            case Op::NANDI:case Op::NAND:v=nanded;break;
            case Op::NOT:v=notted;break;
            case Op::SHL:case Op::SHR:v=shift;break;
            default:v=t.b;break;
        }
        t.out=drive(Mux,t.s,v,v);
        Byte next=ripple(op)?t.cout:Byte(op==Op::SHL?digit(a,7):op==Op::SHR?digit(a,0):0);
        c=drive(Carry,t.cin,t.cout,next);
        t.out=drive(Sum,t.a,t.b,t.out);
        y=put(y,i,t.out);
        ++bits;
    }
};
struct Ideal {
    constexpr Byte drive(int,int,Byte,Byte,Byte v)const{return v;}
};
} // namespace qin
