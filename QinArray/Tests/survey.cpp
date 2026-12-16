#include "Computer/Directory.h"
#include "Computer/Machine.h"
#include <cstdio>
int main(){
    using namespace qin;
    Machine sys;
    sys.bench(Op::ADDI,13,29);
    sys.instruction();
    int ram=0,logic=0,total=0;
    if(tileAt(0,3000)!=-1||tileAt(6000,0)!=-1||tileAt(.1,-3000)!=0||tileAt(-.0001,0)!=-1)return 7;
    for(int i=0;i<Units;++i){
        auto r=resolve(i);
        if(tileAt((i/Cols)*120+60,(i%Cols)*100+50-3000)!=i)return 1;
        if(r.address>=0){
            if(address(r.address,r.bit)!=i)return 2;
            ++ram;
        }else{
            if(core(r.bit,r.node)!=i)return 3;
            ++logic;
        }
        for(auto w:{Wire::Left,Wire::Right,Wire::Result,Wire::Sync,Wire::High,Wire::Low}){
            int all=sys.field.count(i,w);
            total+=all;
            if(votes(sys.field,i,w)!=all*sys.field.poll(i,w))return 4;
        }
    }
    auto p=assemble(sourceOf(Demo(0)));
    sys.reboot(p.data);
    auto here=resolve(tileAt(60,-1950));
    auto before=sys.field.read(here.address);
    sys.field.write(here.address,Byte(before^(1<<here.bit)),false);
    sys.instruction();
    if(before!=10||here.bit!=5||here.address!=1||sys.acc!=42)return 6;
    std::printf("directory mapped=%d logic=%d memory=%d men=%d  X=60 Y=-1950 -> @%02X.%d LDI before=%d now=%d\n",
        ram+logic,logic,ram,total,here.address,here.bit,before,sys.acc);
    return total==Soldiers?0:5;
}
