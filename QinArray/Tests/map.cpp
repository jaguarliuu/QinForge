#include "Computer/Legions.h"
#include <iostream>
#include <cassert>
using namespace qin;
int main(){
    Field f;
    int minpop[6]={10000,10000,10000,10000,10000,10000},pop[6]={};
    bool seen[Units]={};
    for(int b=0;b<8;++b){
        for(int j=0;j<Nodes;++j){
            int u=core(b,j);
            assert(!seen[u] && inCore(u));
            seen[u]=true;
        }
        for(int a=0;a<256;++a){
            int u=address(a,b);
            assert(!seen[u] && !inCore(u));
            seen[u]=true;
        }
    }
    for(int j=0;j<Units;++j){
        assert(seen[j]);
        for(int w=0;w<6;++w){
            int n=f.count(j,Wire(w));
            minpop[w]=std::min(minpop[w],n);
            pop[w]+=n;
        }
    }
    int total=0;
    for(int i=0;i<6;++i){
        total+=pop[i];
        std::cout<<"wire "<<i<<" min="<<minpop[i]<<" total="<<pop[i]<<std::endl;
        if(i<5)assert(minpop[i]>0);
    }
    assert(total==30000000);
    for(int i=0;i<256;++i)f.write(i,Byte(i));
    for(int i=0;i<256;++i)assert(f.read(i)==i);
    int t=address(0,0),n=f.count(t,Wire::Result),invalid=0;
    for(int p=0;p<100&&invalid<=n/2;++p)if(f.at(t).role[p]==Wire::Result){
        for(int j=0;j<100&&invalid<=n/2;++j){
            f.inject(t,p,j,1);
            assert(f.read(0)==int(++invalid>n/2));
        }
    }
    f.write(0,0);
    assert(f.read(0)==0);
    std::cout<<"PASS "<<total<<" soldiers, "<<Units<<" units, all 256 addresses; corrupted bit flipped on dissent "<<invalid<<"/"<<n<<", restored on rewrite.\n";
}
