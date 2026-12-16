#pragma once
#include "Machine.h"
#include "Banner.h"

namespace qin {
// A live order is a separate, reversible session. The output of the initial
// three-person XOR is the only source of A0. No sample means no clock.
struct Edict {
    bool active=false,flip=false,sampled=false,priorCaption=true;
    int op=0;
    Byte left=1,right=0,effective=0;
    static constexpr double LockAt=7.67;
    static constexpr double LatchAt=10.40;
    static constexpr double GiveUpAt=12.75;
    bool firstPin()const{return !(left&1);}
    bool secondPin(double t)const{return t>=LockAt&&!flip;}
    bool intervene(double t){
        if(!active||t>=LockAt||sampled)return false;
        flip=!flip;
        return true;
    }
    bool latch(double t,bool ready,bool measured){
        if(!active||sampled||!ready||t<LatchAt||t>=GiveUpAt)return false;
        effective=put(left,0,Byte(measured));
        sampled=true;
        return true;
    }
    // These four tests are independent verification. No value returned here
    // is used to initialize a register, transmit a packet or paint the field.
    static Byte reference(Op command,Byte a,Byte b){
        switch(command){
            case Op::ADDI:return Byte(a+b);
            case Op::SUBI:return Byte(a-b);
            case Op::ANDI:return Byte(a&b);
            case Op::ORI:return Byte(a|b);
            case Op::XORI:return Byte(a^b);
            case Op::NANDI:return Byte(~(a&b));
            case Op::NOT:return Byte(~a);
            case Op::SHL:return Byte(a<<1);
            case Op::SHR:return Byte(a>>1);
            default:return 0;
        }
    }
    static Byte checkCarry(Op command,Byte a,Byte b){
        return Byte(command==Op::ADDI?(a+b)>255:command==Op::SUBI?(a>=b):
                    command==Op::SHL?(a>>7):command==Op::SHR?(a&1):0);
    }
    bool accepted()const{return sampled&&effective==Byte(left^Byte(flip));}
    bool matches(const Machine& m)const{
        return accepted()&&m.adder.bits==8&&m.adder.a==effective&&m.adder.b==right&&
            m.adder.y==reference(m.ir,effective,right)&&m.adder.c==checkCarry(m.ir,effective,right);
    }
    // The two centre markers are present even for a zero result. Each of
    // the eight actual Sum lanes staffs a mirror pair three columns apart.
    static std::uint64_t seed(Byte word){
        std::uint64_t row=3ull<<29;
        for(int k=0;k<8;k++)if(digit(word,k))
            row|=(1ull<<(26-3*k))|(1ull<<(33+3*k));
        return row;
    }
    static Byte sumLine(const Field& f){
        Byte word=0;
        for(int k=0;k<8;k++)word=put(word,k,f.poll(core(k,Sum)));
        return word;
    }
    // The one-stroke numeral on a page of its own needs optical centring.
    // All multi-digit numbers retain the regular spacing of the other board.
    static void writeBoard(Banner& banner,Byte word){
        banner.board(word);
        if(word!=1)return;
        for(int y=16;y<=40;++y)for(int x=23;x<37;++x)banner.color[y*Cols+x]=1;
        banner.ink(28,16,4,25);
        banner.ink(23,16,14,3);
        for(int i=0;i<6;i++)banner.ink(22+i,32+i,2,3);
    }
    // Decode the visible strokes independently from the eight binary squares.
    static int decimal(const Field& field,int digits){
        auto white=[&](int x,int y){return !field.poll(y*Cols+x,Wire::High);};
        constexpr unsigned patterns[10]={63,6,91,79,102,109,125,7,127,111};
        if(digits==1&&white(29,33)&&white(30,22)&&white(23,33)&&white(24,17)&&
            !white(35,33)&&!white(25,28))return 1;
        int v=0;
        for(int i=0;i<digits;i++){
            const int x=23-9*(digits-1)+18*i;
            const unsigned m=white(x+6,39)+2*white(x+12,33)+4*white(x+12,22)+
                8*white(x+6,17)+16*white(x+1,23)+32*white(x+1,33)+64*white(x+6,28);
            int n=0;
            while(n<10&&patterns[n]!=m)n++;
            if(n==10||(!i&&!n&&digits>1))return -1;
            v=10*v+n;
        }
        return v;
    }
    static void plant(Field& f){
        const std::uint64_t row=seed(sumLine(f));
        for(int x=0;x<Cols;++x)f.relay(x,Byte((row>>x)&1));
    }
};
}

