#include "Computer/Machine.h"
#include <cassert>
#include <chrono>
#include <iostream>
#include <random>
using namespace qin;
void reference(Op op,int a,int b,Byte y,int carry){
    int expect=0,c=0;
    switch(op){
        case Op::ADDI:expect=a+b;c=expect>255;break;
        case Op::SUBI:expect=a-b;c=a>=b;break;
        case Op::XORI:expect=a^b;break;
        case Op::NANDI:expect=~(a&b);break;
        case Op::ANDI:expect=a&b;break;
        case Op::ORI:expect=a|b;break;
        case Op::NOT:expect=~a;break;
        case Op::SHR:expect=a>>1;c=a&1;break;
        case Op::SHL:expect=a<<1;c=a>=128;break;
        default:assert(false);
    }
    assert(Byte(expect)==y&&c==carry);
}
int main(){
    Ideal hw;
    ALU aluTest;
    std::vector<Op> ops{Op::ADDI,Op::SUBI,Op::XORI,Op::ANDI,Op::ORI,Op::NANDI,Op::NOT,Op::SHR,Op::SHL};
    int combos=0;
    for(Op op:ops)for(int a=0;a<256;++a)for(int b=0;b<256;++b){
        aluTest.start(op,Byte(a),Byte(b));
        for(int k=0;k<8;++k)aluTest.step(hw);
        reference(op,a,b,aluTest.y,aluTest.c);++combos;
    }
    std::cout<<combos<<" exhaustive logical vectors passed\n";
    Machine m;
    std::mt19937 gen(2026);
    for(int i=0;i<300;++i){
        Op op=ops[gen()%ops.size()];
        Byte x=Byte(gen()),y=Byte(gen());
        m.bench(op,x,y);
        m.instruction();
        assert(m.issued==1 && m.ended() && m.acc==m.out&& m.ticks==9);
        reference(op,x,y,m.out,m.carry);
    }
    std::cout<<"300 randomized full 30M field vectors passed\n";
    for(auto bad:{"", "ABC","ADD 512","BYTE -1","LDA nope","LDI 4 5","HLT 1","x: HLT\nx: OUT","ORG 255\nHLT","NOP\nORG 1\nBYTE 0","ORG 256\nHLT"})
        assert(!assemble(bad));
    for(auto demo:{Demo::Product,Demo::Fibonacci,Demo::Sum,Demo::Euclid,Demo::Rotate}){
        auto p=assemble(sourceOf(demo));
        assert(p);
        m.reboot(p.data);
        auto t=std::chrono::steady_clock::now();
        do m.instruction();while(!m.ended() && m.retired<500);
        double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
        std::cout<<"demo "<<int(demo)<<" instructions "<<m.retired<<", ticks "<<m.ticks<<", final "<<int(m.out)<<", "<<elapsed*1e6/m.ticks<<" us/tick\n";
        if(demo==Demo::Rotate){assert(!m.ended()&&m.issued>100);continue;}
        assert(m.phase==Phase::Stopped);
        int expected=demo==Demo::Product?143:demo==Demo::Fibonacci?233:demo==Demo::Sum?55:12;
        assert(m.out==expected&&m.acc==expected);
    }
    auto p=assemble("ldi 0B11\nSTA r\nldi 0xff\nand r\nor r\nxor r\nnand r\nout\nhlt\norg 250\nr: byte 0");
    assert(p);m.reboot(p.data);
    for(int i=0;i<20;++i)m.instruction();
    assert(m.ended()&&m.out==255);
    m.reboot(assemble("ORG 0\nBYTE 255\nHLT").data);m.step();
    assert(m.phase==Phase::Fault);
    std::cout<<"PASS\n";
}
