#pragma once
#include "Dispatch.h"

namespace qin {
// One word is sent down the existing optical line. Interference occurs after row
// 25 has latched it and before its successor samples it. Only physical flags are
// altered. The transmitter, the address bus and the scoreboard are not touched.
struct Experiment {
    static constexpr int probe=24;
    int example=1,bit=0;
    Byte input=42,local=0;
    int hop=0,flipped=0,total=0,plurality=0,first=-1,firstVoters=0;
    bool sampled=false;
    void mend(Field& f)const{
        if(sampled&&first>=0)
            f.relay(first,f.at(first).carrier,true);
    }
    void begin(Dispatch& bus,Field& f,bool start){
        mend(f);
        hop=flipped=total=plurality=firstVoters=0;
        sampled=false;first=-1;local=0;
        bus.reset(f);
        if(start)bus.transmit(input);
    }
    void shift(Dispatch& bus,Field& f){
        if(!bus.busy())return;
        if(hop==probe+1&&sampled){
            bus.shift(f);mend(f);
        }else bus.shift(f);
        if(hop==probe){
            const Byte truth=digit(input,bit);
            for(int x=0;x<Cols;++x){
                if(Dispatch::lane(x)!=bit)continue;
                int tile=probe*Cols+x;
                int voters=f.count(tile,Wire::High);
                if(first<0){
                    first=tile;firstVoters=voters;
                    if(example==1){
                        const auto& map=f.at(tile);
                        int p=map.order[map.start[key(Wire::High)]];
                        f.inject(tile,p,99,truth^1);
                        ++flipped;
                    }
                    if(example==2){f.relay(tile,truth^1);flipped+=voters;}
                }
                if(example==3){f.relay(tile,truth^1);flipped+=voters;}
                ++total;
                if(f.poll(tile,Wire::High)==truth)++plurality;
            }
            local=Dispatch::receive(f,probe);
            sampled=true;
        }
        if(hop<Rows)++hop;
    }
};
} // namespace qin

