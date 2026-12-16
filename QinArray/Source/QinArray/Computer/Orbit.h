#pragma once
#include "Machine.h"
#include <cmath>
#include <memory>

namespace qin {
namespace sky {
constexpr int X0=0xE0,V0=0xE6,Base=128;
constexpr int GM=6400, Softening=28;
constexpr int StepsPerOrbit[]={129,62,88};
// Position relative to the barycentre (128,128), then signed velocities.
// Found by a search for recurrence of all twelve integer state variables.
constexpr int Initial[3][12]={
    {46,-7, -17,43, -29,-36, 1,9, -8,-4, 7,-5},
    {35,-1, -35,1, 0,0, 0,6, 0,6, 0,-12},
    {25,8, -25,-8, 0,0, 6,10, -6,-10, 0,0}
};
constexpr int signedVal(int v){return v>=128?v-256:v;}
constexpr int nibble(int k){return ((k+8)&15)-8;}
inline Byte tableValue(int k){
    int dx=16*nibble(k>>4),dy=16*nibble(k&15);
    double r2=double(dx*dx+dy*dy+Softening*Softening);
    return Byte(int(std::round(GM*dx/(r2*std::sqrt(r2)))));
}

// This is an assembler source generator. No trajectory samples or host-side
// integration are used. Its output can also be loaded via the F9 text reader.
inline std::string source(int example=0,bool flipped=false){
    if(example<0||example>=3)example=0;
    std::ostringstream out;
    out<<"; TIAN SHU / three equal masses / preset "<<example+1<<"\n"
       <<"; Coordinates 0..255, velocities in two's complement. Epoch = one OUT.\n"
       <<"; Domain: stop before another step if any pair differs by >=120 along either axis.\n"
       <<"; Round relative coordinates to multiples of 16; ties go toward +infinity.\n"
       <<"; ROM( (dx << 4) | dy ) contains a signed, softened x-acceleration.\n"
       <<"; The y component uses the same ROM after swapping nibbles.\n"
       <<"; Each pair has equal and opposite impulses, followed by simultaneous drift.\n\n"
       <<"start:\n";
    for(int i=0;i<3;++i){
        char a="abc"[i],b="bca"[i];
        out<<"; Pair "<<a<<b<<"\n"
           <<"LDA "<<b<<"x\nSUB "<<a<<"x\nADDI 8\nANDI 240\nSTA dx\n"
           <<"LDA "<<b<<"y\nSUB "<<a<<"y\nADDI 8\nANDI 240\nSWAP\nOR dx\nSTA vector\n";
        for(char axis:{'x','y'}){
            if(axis=='y')out<<"LDA vector\nSWAP\n";
            out<<"ROM\nSTA force\nADD "<<a<<"v"<<axis<<"\nSTA "<<a<<"v"<<axis
               <<"\nLDA "<<b<<"v"<<axis<<"\nSUB force\nSTA "<<b<<"v"<<axis<<"\n";
        }
        out<<"\n";
    }
    out<<"; Symplectic Euler: x' = x + v'\n";
    for(char star:{'a','b','c'})for(char axis:{'x','y'}){
        out<<"LDA "<<star<<axis<<"\nADD "<<star<<"v"<<axis<<"\nSTA "<<star<<axis<<"\n";
    }
    out<<"LDA ax\nOUT\nJMP start\n\nORG 0xE0\n";
    constexpr const char* names[]={"ax","ay","bx","by","cx","cy","avx","avy","bvx","bvy","cvx","cvy"};
    for(int i=0;i<12;++i){
        int value=Byte(Initial[example][i]+(i<6?Base:0));
        if(flipped&&i==0)value^=1;
        out<<names[i]<<": BYTE "<<value<<"\n";
    }
    out<<"dx: BYTE 0\nvector: BYTE 0\nforce: BYTE 0\n\n"
       <<"; 16 x 16 universal force table. Gm=6400, softening=28, dt=1.\n";
    for(int i=0;i<256;++i)out<<"TABLE "<<i<<" "<<int(tableValue(i))<<"\n";
    return out.str();
}
using State=std::array<int,12>;
inline State snapshot(const Field& field){
    State s{};
    for(int index=0;index<12;++index){
        int v=field.read(X0+index);
        s[index]=index<6?v:signedVal(v);
    }
    return s;
}
inline bool valid(const State& s){
    for(int i=0;i<6;++i){
        if(std::abs(s[i]-s[(i+2)%6])>=120)return false;
        // Conservative guard. Maximum absolute contribution of one pair
        // to one component is 3; two pairs act on each body every epoch.
        int next=s[i]+s[i+6];
        if(next<6||next>249||std::abs(s[i+6])>121)return false;
    }
    return true;
}
struct Exposure {
    State actual{},control{};
    int deviation=0;
};
struct Record {
    static constexpr unsigned Capacity=144;
    std::array<Exposure,Capacity> tape{};
    std::unique_ptr<Machine> reference;
    bool limit=false,desync=false,edited=false;
    std::uint64_t samples=0,previous=0;
    void clear(){
        limit=desync=edited=false;
        samples=previous=0;
        reference.reset();
    }
    const Exposure& back(unsigned age=0)const{
        return tape[(samples-1-age)%Capacity];
    }
    void measure(const Machine& main){
        Exposure& state=tape[samples%Capacity];
        state.actual=snapshot(main.field);
        state.control=reference?snapshot(reference->field):state.actual;
        state.deviation=0;
        for(int i=0;i<6;++i)
            state.deviation=std::max(state.deviation,std::abs(state.actual[i]-state.control[i]));
        ++samples;
        limit=!valid(state.actual);
    }
    void begin(const Machine& main,int example,bool twin){
        clear();
        if(twin){
            auto p=assemble(source(example,false));
            reference=std::make_unique<Machine>();
            reference->reboot(p.data,p.table);
        }
        measure(main);
    }
    // Called after one microcycle or instruction. The comparison machine
    // retires precisely one instruction for each instruction on the plain.
    bool observe(const Machine& main){
        if(main.retired==previous)return false;
        previous=main.retired;
        if(reference){
            reference->instruction();
            if(reference->issued!=main.issued)desync=true;
        }
        if(main.issued<samples)return false;
        measure(main);
        return true;
    }
};
} // namespace sky
} // namespace qin

