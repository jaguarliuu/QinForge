#include "Computer/Edict.h"
#include <bit>
#include <cassert>
#include <iostream>
#include <memory>
#include <set>
using namespace qin;

// Independent seven-segment sampler reads the rendered numeral strokes,
// not the little binary indicators or the byte used to make them.
static int optical(const Field& field){
    auto white=[&](int x,int y){return !field.poll(y*Cols+x,Wire::High);};
    int result=0;
    if(white(28,21)&&white(30,32)&&white(22,32)&&white(36,18)&&!white(35,24)&&!white(24,25))return 1;
    const unsigned patterns[10]={63,6,91,79,102,109,125,7,127,111};
    auto glyph=[&](int x){
        const unsigned m=white(x+6,39)+2*white(x+12,33)+4*white(x+12,22)+
            8*white(x+6,17)+16*white(x+1,23)+32*white(x+1,33)+64*white(x+6,28);
        for(int i=0;i<10;++i)if(patterns[i]==m)return i;
        return -1;
    };
    for(int count:{1,2,3}){
        int v=0;
        bool valid=true;
        for(int i=0;i<count;++i){
            int n=glyph(23-9*(count-1)+18*i);
            if(n<0||(!i&&!n&&count>1)){valid=false;break;}
            v=10*v+n;
        }
        if(valid){
            Banner temp;temp.board(Byte(v));
            for(int j=16*Cols;j<41*Cols&&valid;++j)
                valid=field.poll(j,Wire::High)==temp.color[j];
            if(valid){result=v;return result;}
        }
    }
    return -1;
}
int main(){
    auto machine=std::make_unique<Machine>();
    auto& m=*machine;
    auto& f=m.field;
    std::set<std::uint64_t> seen;
    int lo=Units,hi=0;
    for(int word=0;word<256;word++){
        const Byte a=Byte(word);
        const auto seed=Edict::seed(a);
        assert(seen.insert(seed).second);
        assert(std::popcount(seed)==2+2*std::popcount(unsigned(a)));
        Edict order;order.active=true;order.left=a;
        assert(!order.latch(7.,true,false));
        assert(!order.intervene(Edict::LockAt));
        assert(!order.latch(11.,false,false));
        assert(!order.latch(13.,true,false));
        const bool actual=order.firstPin()!=order.secondPin(8.);
        assert(order.latch(11.,true,actual));
        assert(order.effective==a&&order.accepted());
        assert(!order.latch(12.,true,!actual));
        Edict surprise;surprise.active=true;surprise.left=a;
        assert(surprise.latch(10.5,true,!actual));
        assert(!surprise.accepted()&&surprise.effective==(a^1));
        Edict reverse;reverse.active=true;reverse.left=a;
        assert(reverse.intervene(5.)&&!reverse.secondPin(10.5));
        assert(reverse.latch(10.5,true,reverse.firstPin())&&reverse.accepted()&&reverse.effective==(a^1));
        m.bench(Op::ADDI,a,0);
        for(int i=0;i<8;++i)m.step();
        assert(order.matches(m)&&Edict::sumLine(f)==a&&!m.issued);
        Banner live;Dispatch relay;
        live.begin(f,relay,Banner::Rule);
        Edict::plant(f);
        int population=0;
        auto row=seed;
        for(int y=0;y<Rows;y++){
            if(y)live.advance(f);
            for(int x=0;x<Cols;x++){
                const int sample=f.poll(y*Cols+x,Wire::High);
                assert(sample==int((row>>x)&1));
                assert(sample==f.poll(y*Cols+Cols-1-x,Wire::High));
                population+=sample;
            }
            row=((row<<1)^(row>>1))&((1ull<<Cols)-1);
        }
        lo=std::min(lo,population);hi=std::max(hi,population);
        m.step();relay.transmit(m.out);
        for(int y=0;y<=Rows;++y)relay.shift(f);
        assert(relay.arrived==1&&relay.last==a&&!relay.faults);
        Edict::writeBoard(live,relay.last);
        for(int i=0;i<Units;i++)f.relay(i,live.color[i]);
        assert(optical(f)==a);
        assert(Edict::decimal(f,a<10?1:a<100?2:3)==a);
        for(int i=0;i<8;i++)assert(f.poll(7*Cols+50-i*6,Wire::High)==digit(a,i));
    }
    assert(lo>0&&hi<Units);
    std::cout<<"PASS 256 live order words, unique mirrored seeds; population "<<lo<<".."<<hi<<"\n";
    std::cout<<"PASS 768000 rule cells, transmission, optical decimal strokes and binary receipts\n";
    std::cout<<"PASS early, stale, late, unavailable and inverted samples; unexpected cloth value retained and flagged\n";
}

