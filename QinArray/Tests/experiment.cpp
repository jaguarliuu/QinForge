#include "Computer/Experiment.h"
#include <iostream>
#include <cassert>
using namespace qin;

int main(){
    Field f;Dispatch bus;Experiment lab;
    for(int i=0;i<256;++i)f.write(i,Byte(255-i));
    int cases=0;
    for(int w:{0,1,42,127,128,255})for(int k=0;k<8;++k)for(int n=0;n<4;++n){
        lab.input=Byte(w);lab.bit=k;lab.example=n;
        lab.begin(bus,f,true);
        for(int i=0;i<51;++i){
            lab.shift(bus,f);
            assert(lab.sampled==(i>=24));
            if(i<50)assert(!bus.arrived);
        }
        Byte want=Byte(n==3?w^(1<<k):w);
        assert(lab.hop==50&&lab.local==want);
        assert(bus.arrived==1&&bus.last==want&&bus.faults==(n==3));
        assert(lab.total==7||lab.total==8);
        assert(lab.plurality==(n==3?0:lab.total-(n==2)));
        assert(lab.flipped==(n==0?0:n==1?1:n==2?lab.firstVoters:lab.flipped));
        if(w==42&&k==0) std::cout<<"42   mode "<<n<<"   reversed "<<lab.flipped<<"   preserved tiles "<<lab.plurality<<"/"<<lab.total<<"   sample "<<int(lab.local)<<"   received "<<int(bus.last)<<"\n";
        ++cases;
    }
    lab.example=1;lab.bit=2;lab.begin(bus,f,true);
    for(int i=0;i<25;++i)lab.shift(bus,f);
    lab.begin(bus,f,false);
    for(int i=0;i<Units;++i)for(int p=0;p<100;++p)
        if(f.at(i).role[p]==Wire::High)assert(f.peek(i,p,99)==1);
    for(int i=0;i<256;++i)assert(f.read(i)==255-i);
    std::cout<<"PASS "<<cases<<" real 50-hop interference experiments and mid-flight cancellation. All 256 bytes retained.\n";
}
