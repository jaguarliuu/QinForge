#include "Computer/Dispatch.h"
#include "Computer/Program.h"
#include <cassert>
#include <iostream>
#include <chrono>
using namespace qin;
int main(){
    Field f;Dispatch d;
    for(int a=0;a<256;++a)f.write(a,Byte(a));
    d.display(f,true,13,29,42);
    assert(d.getPanel(f,0)==13&&d.getPanel(f,1)==29&&d.getPanel(f,2)==42);
    int n=0,deliveries=0;
    auto t=std::chrono::steady_clock::now();
    for(int k=0;k<2000;++k){
        if(!d.blocked()&&n<256)assert(d.transmit(Byte(n++)));
        d.shift(f);
        if(d.arrived>deliveries){
            assert(d.last==deliveries);
            ++deliveries;
        }
        if(n==256&&!d.busy())break;
    }
    double time=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
    assert(deliveries==256 && d.faults==0);
    for(int a=0;a<256;++a)assert(f.read(a)==a);
    assert(d.getPanel(f,2)==42);
    std::cout<<"PASS 256 payloads x 50 hops, 256 RAM bytes intact, panel 13+29=42, "<<time*1e6/d.cycles<<" us/shift\n";
    d.reset(f);d.transmit(0);d.shift(f);
    // Deliberately reverse every physical repeater on wire 0 in the first row.
    for(int x=0;x<Cols;++x)if(Dispatch::lane(x)==0)f.relay(x,1);
    for(int j=0;j<50;++j)d.shift(f);
    assert(d.last==1&&d.faults==1);
    std::cout<<"PASS injected 0x00 -> 0x01 at hop 1, received 0x01 at hop 50; mismatch detected.\n";
}
