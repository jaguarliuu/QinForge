#include "Computer/Orbit.h"
#include <cassert>
#include <fstream>
#include <iostream>
#include <chrono>
using namespace qin;
// Independent reference in signed int/double with explicit force equation.
// Neither the ROM contents nor the low-level eight-bit routines are reused.
sky::State predict(sky::State s){
    for(int i=0;i<3;++i){
        int a=i*2,b=(a+2)%6;
        double x=std::floor((s[b]-s[a])/16.+.5)*16;
        double y=std::floor((s[b+1]-s[a+1])/16.+.5)*16;
        for(int d=0;d<2;++d){
            int dv=int(std::lround(6400.*(d?y:x)/std::pow(x*x+y*y+784.,1.5)));
            s[6+a+d]+=dv;s[6+b+d]-=dv;
        }
    }
    for(int i=0;i<6;++i)s[i]+=s[i+6];
    return s;
}
int main(int argc,char**argv){
    Machine m;
    auto bad={"ROM 2","SWAP a","TABLE 1\nHLT","TABLE 4 22 7\nHLT",
              "TABLE 1 1\nTABLE 1 4\nHLT","TABLE 256 1\nHLT","TABLE 1 256\nHLT"};
    for(auto s:bad)assert(!assemble(s));
    auto diag=assemble("SWAP\nROM\nOUT\nHLT\nTABLE 0x12 99\n");
    m.reboot(diag.data,diag.table);m.acc=0x21;
    for(int i=0;i<4;++i)m.instruction();
    assert(m.out==99&&m.ended());
    int cohort=m.field.cohort(0x12,0);
    for(int j=0;j<50;++j)m.field.inject(cohort/100,cohort%100,j,0);
    assert(m.field.table(0x12)==99);
    m.field.inject(cohort/100,cohort%100,50,0);
    assert(m.field.table(0x12)==98);
    int maxForce=0;
    for(int i=0;i<256;++i)maxForce=std::max(maxForce,std::abs(sky::signedVal(sky::tableValue(i))));
    assert(maxForce<=3);
    for(int ex=0;ex<3;++ex){
        std::string script=sky::source(ex);
        if(argc>1&&std::string(argv[1])=="--emit"){
            std::ofstream file(std::string("Content/Programs/stars")+char('1'+ex)+".qin",std::ios::binary);
            file<<script;assert(file.good());
        }else{
            std::ifstream file(std::string("Content/Programs/stars")+char('1'+ex)+".qin",std::ios::binary);
            std::ostringstream read;read<<file.rdbuf();
            auto s=read.str();s.erase(std::remove(s.begin(),s.end(),'\r'),s.end());
            assert(s==script);
        }
        for(int twin:{0,1}){
            auto code=assemble(sky::source(ex,twin!=0));
            assert(code&&code.instructions==105);
            m.reboot(code.data,code.table);
            for(int i=0;i<256;++i)assert(m.field.table(Byte(i))==code.table[i]);
            sky::Record film;
            film.begin(m,ex,twin!=0);
            int n=0;
            auto t=std::chrono::steady_clock::now();
            sky::State expected=film.back().actual,start=expected,compare=film.back().control;
            assert((start[0]^compare[0])==twin);
            int changed=-1,first=-1,peak=0;
            while(!film.limit&&n<(twin?180:sky::StepsPerOrbit[ex]+2)){
                auto before=m.retired;
                bool next=false;
                while(!next&&!m.ended()&&m.retired-before<=106){
                    if(n%3==1)m.step();else m.instruction();
                    next=film.observe(m);
                }
                assert(next&&!m.ended()&&!film.desync);
                ++n;
                assert(m.issued==std::uint64_t(n)&&m.retired==std::uint64_t(n*105-1));
                expected=predict(expected);compare=predict(compare);
                assert(expected==film.back().actual);
                if(twin)assert(compare==film.back().control);
                assert(m.out==expected[0]);
                for(int d=0;d<2;++d)assert(expected[6+d]+expected[8+d]+expected[10+d]==0);
                if(first<0&&expected==start)first=n;
                int deviation=film.back().deviation;
                if(changed<0&&deviation>3)changed=n;
                peak=std::max(peak,deviation);
            }
            const double cost=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
            std::cout<<"preset "<<ex+1<<" twin "<<twin<<" epochs "<<n<<" cycle "<<first<<" limit "<<film.limit
                     <<" first drift >3 "<<changed<<" peak "<<peak<<" instructions "<<m.retired
                     <<" clocks "<<m.ticks<<" ms/epoch "<<1000.*cost/n<<std::endl;
            if(!twin)assert(!film.limit&&first==sky::StepsPerOrbit[ex]);
            else {constexpr int max[]={28,73,88},onset[]={7,6,8};
                assert(film.limit&&n==max[ex]&&changed==onset[ex]);}
        }
    }
    m.bench(Op::ADDI,13,29);m.instruction();
    for(int i=0;i<256;++i)assert(m.field.table(Byte(i))==0);
    assert(m.out==42);
    std::cout<<"PASS"<<std::endl;
}
