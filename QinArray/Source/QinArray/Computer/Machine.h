#pragma once
#include "Program.h"
namespace qin {
enum class Phase : Byte { Fetch, Decode, Execute, Commit, Stopped, Fault };
class Machine {
    int selected=-1;
    void activate(Byte a){
        if(selected>=0&&selected!=a)field.select(selected,false);
        selected=a;
        field.select(a,true);
    }
    Byte load(Byte a){
        activate(a);
        route(AddressBus,a);
        return route(MemBus,field.read(a));
    }
    void commit(){
        if(alu(ir)){
            acc=route(Acc,route(ResultBus,adder.y));
            carry=adder.c;
            zero=Byte(acc==0);
        }else switch(ir){
            case Op::LDI:case Op::LDA:
                acc=route(Acc,src);zero=Byte(acc==0);break;
            case Op::STA:
                activate(arg);route(AddressBus,arg);
                field.write(arg,route(ReturnBus,acc));break;
            case Op::JMP:pc=arg;break;
            case Op::JZ:if(zero)pc=arg;break;
            case Op::JNZ:if(!zero)pc=arg;break;
            case Op::JC:if(carry)pc=arg;break;
            case Op::JNC:if(!carry)pc=arg;break;
            case Op::Lookup:{
                const Byte row=route(AddressBus,acc);
                acc=route(Acc,route(MemBus,field.table(row)));zero=Byte(acc==0);break;
            }
            case Op::Exchange:{
                // A fixed crossover permutation. Copies bits 4..7 to 0..3 and vice versa.
                Byte v=0;
                for(int k=0;k<8;++k)v=put(v,k,digit(acc,k^4));
                acc=route(Acc,route(ResultBus,v));zero=Byte(acc==0);break;
            }
            case Op::Output:publish();break;
            default:break;
        }
        ++retired;
        route(APC,pc);
        route(Status,Byte(carry+2*zero));
        if(direct)publish();
        phase=ir==Op::HLT||direct?Phase::Stopped:Phase::Fetch;
    }
    void publish(){
        out=route(Port,route(Latch,acc));
        history[issued%history.size()]=out;
        ++issued;
    }
    void pulse(){
        ++ticks;
        route(Clock,Byte(ticks^(ticks>>1)));
        unsigned stage=alu(ir)&&phase==Phase::Execute?adder.bits:8;
        for(int k=0;k<8;++k){
            Byte sel=Byte(unsigned(k)==stage);
            Byte sync=Byte((ticks+k)&1);
            drive(k,Spindle,sync,sel,sync^sel);
            drive(k,LineSync,sel,sync,sync);
            drive(k,BitSelect,sel,sync,sel);
        }
        // Live fan-out to the return path. During execution this is a partial word.
        route(Echo,alu(ir)&&(phase==Phase::Execute||phase==Phase::Commit)?adder.y:acc);
    }
public:
    Field field;
    ALU adder;
    std::array<Byte,16> history{};
    std::uint64_t ticks=0,retired=0,issued=0;
    Phase phase=Phase::Stopped;
    Op ir=Op::HLT;
    bool direct=false;
    Byte pc=0,cur=0,arg=0,acc=0,src=0,out=0,carry=0,zero=1;
    Byte drive(int bit,int node,Byte x,Byte z,Byte y){
        const int tile=core(bit,node);
        field.set(tile,{x,z,y,Byte(ticks&1)});
        return field.poll(tile);
    }
    Byte route(int bus,Byte word){
        Byte v=0;
        for(int i=0;i<8;++i){
            Byte b=digit(word,i);
            for(int n=0;n<7;++n)b=drive(i,bus+n,b,1,b);
            v=put(v,i,b);
        }
        return v;
    }
    int active()const{return selected;}
    bool ended()const{return phase==Phase::Stopped||phase==Phase::Fault;}
    void reboot(const Image& rom,const Image& table=Image{}){
        field.install(table);
        selected=-1;ticks=retired=issued=0;history.fill(0);
        direct=false;pc=cur=arg=acc=src=out=carry=0;zero=1;phase=Phase::Fetch;ir=Op::HLT;
        adder=ALU{};
        for(int j=0;j<BankSize;++j)field.write(j,rom[j],false);
        for(int k=0;k<8;++k)for(int j=0;j<Nodes;++j)field.set(core(k,j),{1,1,0,1},true);
        route(Status,2);
    }
    // A single instruction placed on the front panel. Operands are also in RAM.
    void bench(Op op,Byte x,Byte y) {
        Image image{};
        image[0]=Byte(op);image[1]=y;
        image[240]=x;image[241]=y;
        reboot(image);
        direct=true;
        if(!alu(op)){phase=Phase::Fault;return;}
        acc=route(Acc,load(240));zero=Byte(acc==0);
        ir=Op(route(Opcode,load(0)));src=arg=route(Src,load(241));
        route(Operand,src);
        adder.start(ir,acc,src);
        phase=Phase::Execute;
    }
    // One hardware clock driven by external flag measurements. No pin, no
    // clock edge. A stale row or missing cloth root cannot advance the machine.
    template<class Reader> bool measured(const Reader& reader){
        if(!direct||phase!=Phase::Execute||!reader.matches(adder))return false;
        struct Pins {
            Machine& m;
            const Reader& sensor;
            Byte drive(int bit,int node,Byte x,Byte z,Byte proposed){
                return m.drive(bit,node,x,z,sensor.sample(node,proposed));
            }
        } pins{*this,reader};
        pulse();
        adder.step(pins);
        if(adder.bits==8)phase=Phase::Commit;
        return true;
    }
    void step(){
        if(ended())return;
        pulse();
        switch(phase){
            case Phase::Fetch:{
                cur=pc;
                Byte code=route(Opcode,load(pc));
                if(code>=Byte(Op::Count)){phase=Phase::Fault;ir=Op::HLT;return;}
                ir=Op(code);
                pc=Byte(pc+1);
                phase=Phase::Decode;break;
            }
            case Phase::Decode:
                arg=route(Operand,load(pc));pc=Byte(pc+1);
                src=route(Src,memory(ir)?load(arg):arg);
                if(alu(ir)){adder.start(ir,acc,src);phase=Phase::Execute;}
                else phase=Phase::Commit;
                break;
            case Phase::Execute:
                adder.step(*this);
                if(adder.bits==8)phase=Phase::Commit;
                break;
            case Phase::Commit:commit();break;
            default:break;
        }
    }
    void instruction(){
        if(ended())return;
        auto r=retired;
        do step();while(!ended() && retired==r);
    }
};
} // namespace qin
