#include "Computer/Banner.h"
#include "Computer/Machine.h"
#include <cassert>
#include <iostream>
using namespace qin;
static void expect(bool ok,int at){if(!ok){std::cerr<<"FAIL "<<at<<'\n';std::exit(5);}}
#define EXPECT(b) expect((b),__LINE__)
int main(){
    Machine m;
    auto& f=m.field;
    Dispatch r;Banner panel;
    auto read=[&](int x,int y){return f.poll(y*Cols+x,Wire::High);};
    static constexpr int bars[]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,7,0x7f,0x6f};
    for(int k=0;k<256;++k){
        panel.board(Byte(k));
        auto white=[&](int x,int y){return int(!panel.color[y*Cols+x]);};
        int n=k<10?1:k<100?2:3,dec=0,bin=0;
        for(int i=0,x=23-9*(n-1);i<n;++i,x+=18){
            int mask=white(x+7,39)|(white(x+12,32)<<1)|(white(x+12,22)<<2)|
                     (white(x+7,17)<<3)|(white(x+1,22)<<4)|(white(x+1,32)<<5)|(white(x+7,28)<<6);
            int d=0;while(d<10&&mask!=bars[d])++d;
            EXPECT(d<10);dec=dec*10+d;
        }
        for(int i=0;i<8;++i)bin=bin*2+(1-white(8+i*6,7));
        EXPECT(bin==dec&&dec==k);
    }
    std::cout<<"256 display words decoded in decimal and binary\n";
    for(int i=0;i<256;++i)f.write(i,Byte(i^121));
    r.transmit(0xa6);r.transmit(0x39);
    for(int i=0;i<18;++i)r.shift(f);
    panel.update(f,r,true);
    panel.begin(f,r,Banner::Rule);
    int probes=0;
    for(int pair=0;pair<2;++pair)for(int rule=0;rule<256;++rule){
        panel.code=Byte(rule);panel.pair=bool(pair);
        panel.reset(f,true);
        unsigned long long state=(1ull<<30)|(pair?1ull<<29:0);
        for(int j=0;j<50;++j){
            if(j>0)panel.advance(f);
            EXPECT(panel.row==j);
            for(int x=0;x<60;++x){
                EXPECT(f.at(60*j+x).carrier==((state>>x)&1ull));++probes;
            }
            unsigned long long v=0;
            for(int key=0;key<8;++key)if(rule&(1<<key)){
                auto left=state<<1,mid=state,right=state>>1;
                v|=((key&4)?left:~left)&((key&2)?mid:~mid)&((key&1)?right:~right);
            }
            state=v&((1ull<<60)-1);
        }
        EXPECT(!panel.playing);
    }
    std::cout<<"512 grids, "<<probes<<" cell tests\n";
    panel.code=90;panel.pair=false;panel.reset(f,true);
    // Directly suppress the initial 1 in actual flag memory. Adjacent
    // cells must read it as 0 in spite of the nominal instruction.
    for(int j=0;j<100;++j)if(f.at(30).role[j]==Wire::High)
        for(int man=0;man<100;++man)f.inject(30,j,man,0);
    panel.advance(f);
    EXPECT(!read(29,1)&&!read(31,1));
    f.relay(30,0,true);
    panel.begin(f,r,Banner::Numerals);
    for(int i=0;i<60;++i){r.shift(f);panel.update(f,r);}
    EXPECT(r.arrived==2&&!r.faults&&r.last==0x39&&r.received[0]==0xa6&&r.received[1]==0x39);
    for(int x=0;x<256;++x)EXPECT(f.read(x)==(x^121));
    panel.release(f,r);
    for(int i=0;i<Units;++i)EXPECT(f.poll(i,Wire::High));
    std::cout<<"wire mutation, paused partial transmission & RAM preserved\n";
    auto p=assemble(Banner::source());EXPECT(bool(p));
    m.reboot(p.data,p.table);r.reset(f);
    panel.begin(f,r,Banner::Image16);
    for(int i=0;i<4096;++i){
        auto start=m.issued;
        if(!m.ended())m.instruction();
        if(m.issued>start)EXPECT(r.transmit(m.out));
        r.shift(f);panel.update(f,r);
        if(!r.busy()&&m.ended())break;
    }
    EXPECT(!r.faults&&r.arrived==32&&m.issued==32&&m.retired==259&&m.ended());
    for(int i=0;i<32;++i){
        EXPECT(r.received[i]==f.table(Byte(i)));
        int d=0;
        for(int k=0;k<8;++k)d=d*2+1-read(7+(k+8*(i%2))*3,47-i/2*3);
        EXPECT(d==r.received[i]);
    }
    std::cout<<"259 instructions, 32 packets, physical display decoded\nPASS\n";
}
