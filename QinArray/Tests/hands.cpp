#include "Computer/Hands.h"
#include "Computer/Machine.h"
#include "Computer/Dispatch.h"
#include <cassert>
#include <iostream>
using namespace qin;
int main(){
    constexpr Op ops[]={Op::ADDI,Op::SUBI,Op::ANDI,Op::ORI,Op::XORI,Op::NANDI,Op::NOT,Op::SHL,Op::SHR};
    constexpr int samples=9*256*256;
    int reads=0;
    for(auto op:ops)for(int a=0;a<=255;++a)for(int b=0;b<=255;++b){
        ALU peripheral,control;
        peripheral.start(op,Byte(a),Byte(b));control=peripheral;
        Ideal pins;
        for(int bit=0;bit<8;bit++){
            Hands c;c.begin(peripheral);
            if(c.sum()){assert(!c.accept(3,0)&&!c.accept(4,1));}
            for(int stage=0;stage<c.levels();++stage){
                assert(!c.complete(stage));
                for(int i=c.count()-1;i>=0;--i)if(c.level(i)==stage){
                    auto q=c.request(i);
                    assert(q.gate>=0&&q.a>=0&&(q.gate==4||q.b>=0));
                    assert(c.accept(i,Hands::truth(q.gate,q.a,q.b)));++reads;
                    assert(!c.accept(i,c.y[i]));
                }
                assert(c.complete(stage));
            }
            assert(c.matches(peripheral));
            control.step(pins);
            struct SlicePins{
                const Hands& c;
                Byte drive(int,int node,Byte,Byte,Byte v){return c.sample(node,v);}
            } input{c};
            peripheral.step(input);
            assert(control.y==peripheral.y&&control.c==peripheral.c);
        }
    }
    std::cout<<samples<<" physical sequences, "<<reads<<" gate returns, all eight clock edges checked.\n";
    Machine m;
    auto test=[&](Op op,int bit,int station){
        m.bench(op,13,29);
        for(int i=0;i<8;i++){
            Hands c;c.begin(m.adder);
            assert(!m.measured(c)&&m.ticks==std::uint64_t(i));
            for(int j=0;j<c.count();j++){
                auto q=c.request(j);
                assert(c.accept(j,Hands::truth(q.gate,q.a,q.b)^(bit==i&&j==station)));
            }
            assert(m.measured(c)&&!m.measured(c));
            if(c.sum())assert(m.field.poll(core(i,GateS))==c.y[Hands::S]);
        }
        m.step();
        Dispatch d;d.transmit(m.out);
        for(int i=0;i<51;++i)d.shift(m.field);
        assert(d.arrived==1&&d.last==m.out&&m.issued==1&&!d.faults&&m.ended());
        return d.last;
    };
    assert(test(Op::ADDI,-1,-1)==42);
    assert(test(Op::ADDI,0,Hands::S)==43);
    assert(test(Op::ADDI,0,Hands::K)==40);
    assert(test(Op::ADDI,0,Hands::G)==40);
    assert(test(Op::SUBI,0,Hands::S)==241);
    assert(test(Op::ANDI,0,0)==12);
    assert(test(Op::NANDI,0,0)==243);
    assert(test(Op::XORI,0,0)==17);
    assert(test(Op::ORI,0,0)==28);
    assert(test(Op::NOT,0,0)==243);
    assert(test(Op::SHL,0,0)==27);
    assert(test(Op::SHR,0,0)==7);
    std::cout<<"PASS 13+29 observed as 42, reversed S0 yields 43, reversed C0 yields 40.\n";
    std::cout<<"Stale reads and missing links rejected. Inverted sensor propagates to the 50th row in every mode.\n";
}

