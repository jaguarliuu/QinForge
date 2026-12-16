#pragma once
#include "Circuits.h"

namespace qin {
// A single physical slice. Every gate is staffed by three skeletal readers.
// Two independent gates can raise their flags together. Subsequent levels
// have no input until their predecessors have returned real cloth readings.
struct Hands {
    enum : int { P=0,G=1,S=2,H=3,K=4 };
    struct Ask { int gate=-1,a=-1,b=-1; };
    Op op=Op::HLT;
    int bit=0;
    Byte a=0,b=0,cin=0;
    std::array<int,5> y{{-1,-1,-1,-1,-1}};
    bool sum()const{return ripple(op);}
    bool shift()const{return op==Op::SHL||op==Op::SHR;}
    int levels()const{return sum()?3:1;}
    int count()const{return sum()?5:shift()?2:1;}
    int result()const{return sum()?S:P;}
    static constexpr int level(int i){return i/2;}
    void begin(const ALU& u){
        y.fill(-1);
        op=u.op;bit=u.bits;a=u.a;b=u.b;cin=u.c;
    }
    int lhs()const{return digit(a,bit);}
    int rhs()const{return digit(b,bit)^int(minus(op));}
    Ask request(int i)const{
        if(i<0||i>=count()||bit<0||bit>=8)return {};
        if(sum()){
            if(i==P||i==G)return {i==P?2:0,lhs(),rhs()};
            if(i==S||i==H)return y[P]<0?Ask{}:Ask{i==S?2:0,y[P],cin};
            return y[G]<0||y[H]<0?Ask{}:Ask{1,y[G],y[H]};
        }
        if(shift()){
            const int j=i==P?(op==Op::SHL?bit-1:bit+1):(op==Op::SHL?7:0);
            return {2,(j<0||j>7)?0:digit(a,j),0};
        }
        int gate=op==Op::ANDI||op==Op::AND?0:op==Op::ORI||op==Op::OR?1:
            op==Op::XORI||op==Op::XOR?2:op==Op::NOT?4:3;
        return {gate,lhs(),gate==4?-1:rhs()};
    }
    bool accept(int i,int value){
        if(value<0||value>1||request(i).gate<0||y[i]>=0)return false;
        y[i]=value;return true;
    }
    bool complete(int stage)const{
        for(int i=0;i<count();++i)if(level(i)<=stage&&y[i]<0)return false;
        return true;
    }
    bool matches(const ALU& u)const{
        return alu(op)&&bit>=0&&bit<8&&u.op==op&&u.bits==bit&&u.a==a&&u.b==b&&u.c==cin&&complete(levels()-1);
    }
    Byte sample(int node,Byte otherwise)const{
        if(sum()){
            if(node==GateP)return Byte(y[P]);
            if(node==GateG)return Byte(y[G]);
            if(node==GateS)return Byte(y[S]);
            if(node==GateH)return Byte(y[H]);
            if(node==GateC)return Byte(y[K]);
        }else if(shift()){
            if(node==GateShift)return Byte(y[P]);
            if(node==Carry)return Byte(y[G]);
        }else{
            const int pins[]={GateAND,GateOR,GateXOR,GateNAND,GateNOT};
            if(node==pins[request(0).gate])return Byte(y[P]);
        }
        return otherwise;
    }
    // A reference wire for diagnostics only. Never used to fill a missing flag.
    static int truth(int gate,int x,int z){
        switch(gate){
            case 0:return x&&z;
            case 1:return x||z;
            case 2:return x!=z;
            case 3:return !(x&&z);
            case 4:return !x;
            case 5:return !(x||z);
            default:return x==z;
        }
    }
};
} // namespace qin

