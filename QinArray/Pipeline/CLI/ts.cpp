// Tian Shu command-line processor, using the same machine, 30M flags, and
// optical receiver as the Unreal build. Runs entirely offline.
#include "Computer/Machine.h"
#include "Computer/Orbit.h"
#include "Computer/Dispatch.h"
#include <bitset>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
namespace fs=std::filesystem;
using namespace qin;
namespace {
using Args=std::vector<fs::path>;
struct Command { Op op;const char* name; };
constexpr Command cmd[]={
    {Op::ADDI,"add"},{Op::SUBI,"sub"},{Op::ANDI,"and"},{Op::ORI,"or"},
    {Op::XORI,"xor"},{Op::NANDI,"nand"},{Op::NOT,"not"},{Op::SHL,"shl"},{Op::SHR,"shr"}
};
int usage(){
    std::cout<<"TIAN SHU / 30,000,000 flags / 8 bits / 256 B RAM / 256 B ROM\n"
             <<"  TianShuCLI calc add|sub|and|or|xor|nand|not|shl|shr A B\n"
             <<"  TianShuCLI exec filename.qin [instruction-budget] [trace.csv]\n"
             <<"  TianShuCLI sky 1|2|3 [flip]\n"
             <<"  TianShuCLI blender new-track.qtf [operation A B]\n"
             <<"Decimal arguments, 0..255. For unary operations supply B=0. No files overwritten.\n";
    return 0;
}
int number(const fs::path& arg,int lo=0,int hi=255){
    int value=0;
    if(arg.empty())throw std::runtime_error("empty number");
    for(char c:arg.string()){
        if(c<'0'||c>'9')throw std::runtime_error("not a decimal integer");
        value=10*value+int(c-'0');
        if(value>hi)throw std::runtime_error("number too large");
    }
    if(value<lo)throw std::runtime_error("number too small");
    return value;
}
Op op(const fs::path& s){
    for(auto item:cmd)if(s==item.name)return item.op;
    throw std::runtime_error("unknown operation");
}
void writable(const fs::path& name,std::ofstream& stream){
    if(name.empty()||fs::exists(name))throw std::runtime_error("output file already exists or name is empty");
    stream.exceptions(std::ios::failbit|std::ios::badbit);
    stream.open(name,std::ios::binary);
}
void send(Machine& u,Dispatch& relay,Byte b){
    if(!relay.transmit(b))throw std::runtime_error("no free bus slot");
    for(int j=0;j<51;++j)relay.shift(u.field);
    if(relay.last!=b||relay.faults||relay.arrived!=relay.sent)throw std::runtime_error("optical relay error");
}
int calc(const Args& args){
    Machine m;Dispatch r;
    int a=number(args[3]),b=number(args[4]);
    m.bench(op(args[2]),Byte(a),Byte(b));
    std::cout<<"bit,A,B,cin,P,G,Y,cout\n";
    while(!m.ended()){
        m.step();
        if(m.ended())break;
        int i=m.adder.bits-1;
        auto& s=m.adder.trace[i];
        std::cout<<i<<','<<int(s.a)<<','<<int(s.b)<<','<<int(s.cin)<<','<<int(s.p)<<','<<int(s.g)
                 <<','<<int(s.out)<<','<<int(m.adder.c)<<'\n';
    }
    send(m,r,m.out);
    std::cout<<"OUT="<<int(m.out)<<"  "<<std::bitset<8>(m.out)<<"  C="<<int(m.carry)<<"  Z="<<int(m.zero)
             <<"  received="<<int(r.last)<<"  faults="<<r.faults<<'\n';
    return 0;
}
int execute(const Args& args){
    if(!fs::is_regular_file(args[2])||fs::file_size(args[2])>65536)throw std::runtime_error("expected one .qin file (max 64 KiB)");
    std::ifstream f(args[2],std::ios::binary);std::ostringstream src;src<<f.rdbuf();
    if(!f)throw std::runtime_error("source read error");
    auto p=assemble(src.str());
    if(!p){std::cerr<<"line "<<p.errorLine<<" / "<<p.error<<'\n';return 2;}
    std::uint64_t limit=args.size()>=4?number(args[3],1,1000000):5000;
    Machine m;Dispatch r;m.reboot(p.data,p.table);
    std::ofstream trace;
    if(args.size()==5){
        writable(args[4],trace);
        trace<<"instruction,ticks,at,opcode,operand,pc,acc,carry,zero,out,received,packets\n";
    }
    while(!m.ended()&&m.retired<limit){
        auto count=m.issued;
        m.instruction();
        if(m.issued>count){
            send(m,r,m.out);
            std::cout<<"OUT["<<r.sent<<"]="<<int(r.last)<<"  "<<std::bitset<8>(r.last)<<'\n';
        }
        if(trace.is_open())trace<<m.retired<<','<<m.ticks<<','<<int(m.cur)<<','<<mnemonic[int(m.ir)]<<','<<int(m.arg)<<','
            <<int(m.pc)<<','<<int(m.acc)<<','<<int(m.carry)<<','<<int(m.zero)<<','<<int(m.out)<<','
            <<int(r.last)<<','<<r.arrived<<'\n';
    }
    if(trace.is_open())trace.close();
    std::cout<<(m.phase==Phase::Stopped?"HLT":m.ended()?"FAULT":"BUDGET")<<" retired="<<m.retired<<" ticks="<<m.ticks
             <<" ACC="<<int(m.acc)<<" OUT="<<int(m.out)<<" received="<<int(r.last)<<" faults="<<r.faults<<'\n';
    return m.phase==Phase::Stopped?0:m.ended()?4:3;
}
int orbit(const Args& args){
    int ex=number(args[2],1,3)-1;
    bool flip=args.size()==4;
    if(flip&&args[3]!="flip")throw std::runtime_error("use flip or leave blank");
    Machine m;Dispatch r;sky::Record history;
    auto data=assemble(sky::source(ex,flip));
    m.reboot(data.data,data.table);history.begin(m,ex,flip);
    std::cout<<"epoch,ax,ay,bx,by,cx,cy,vax,vay,vbx,vby,vcx,vcy,reference_ax,reference_ay,reference_bx,reference_by,reference_cx,reference_cy,difference,received,limit\n";
    auto start=history.back().actual;
    do{
        m.instruction();
        if(history.observe(m)){
            send(m,r,m.out);
            auto& state=history.back();
            std::cout<<m.issued;
            for(int v:state.actual)std::cout<<','<<v;
            for(int i=0;i<6;++i)std::cout<<','<<state.control[i];
            std::cout<<','<<state.deviation<<','<<int(r.last)<<','<<history.limit<<'\n';
            if(state.actual==start||history.limit)break;
        }
    }while(m.retired<15000&&!m.ended());
    return history.desync||r.faults||(!history.limit&&history.back().actual!=start)?4:0;
}
// Seven words per cohort, 20 binary samples per word. Keep all integers
// below 2^20 for portability across geometry-node implementations.
int blender(const Args& args){
    const Op code=args.size()==6?op(args[3]):Op::ADDI;
    const Byte a=args.size()==6?Byte(number(args[4])):Byte(13);
    const Byte b=args.size()==6?Byte(number(args[5])):Byte(29);
    const bool unary=code>=Op::NOT;
    constexpr int ticks=132,stride=20,words=(ticks+stride-1)/stride;
    constexpr int count=Width*Height;
    std::vector<std::uint32_t> tape(words*count,0);
    std::array<Byte,ticks> receiver{};
    Machine u;Dispatch bus;u.bench(code,a,b);
    for(int t=0;t<ticks;++t){
        if(t==10)bus.transmit(a);
        if(t==22&&!unary)bus.transmit(b);
        if(t>=30&&t<=70&&(t-30)%5==0)u.step();
        if(t==70)bus.transmit(u.out);
        bus.display(u.field,t>=25&&t<79,a,unary?0:b,u.adder.y);
        bus.shift(u.field);receiver[t]=bus.last;
        for(int tile=0;tile<Units;++tile)for(int j=0;j<100;++j){
            const int pos=stamp(tile,j);
            tape[count*(t/stride)+pos]|=std::uint32_t(u.field.peek(tile,j))<<(t%stride);
        }
        u.field.resetDirty();
    }
    if(bus.faults||bus.arrived!=bus.sent||u.out!=bus.last||!u.ended())throw std::runtime_error("bad trace");
    std::ofstream track;writable(args[2],track);
    std::array<std::uint32_t,12> head{0x31465451,Width,Height,ticks,stride,words,std::uint32_t(code),a,b,u.out,u.carry,u.zero};
    track.write(reinterpret_cast<const char*>(head.data()),sizeof(head));
    track.write(reinterpret_cast<const char*>(receiver.data()),ticks);
    track.write(reinterpret_cast<const char*>(tape.data()),tape.size()*sizeof(tape[0]));
    track.close();
    std::cout<<"QTF1 132 epochs @ 3 frames per epoch / "<<int(a)<<" "<<mnemonic[int(code)]<<" "<<int(b)
             <<" = "<<int(receiver.back())<<". Packets="<<bus.arrived<<". Faults="<<bus.faults<<".\n";
    return 0;
}
int run(const Args& args){
    if(args.size()==1||args[1]=="--help")return usage();
    if(args[1]=="calc"&&args.size()==5)return calc(args);
    if(args[1]=="exec"&&args.size()>=3&&args.size()<=5)return execute(args);
    if(args[1]=="sky"&&(args.size()==3||args.size()==4))return orbit(args);
    if(args[1]=="blender"&&(args.size()==3||args.size()==6))return blender(args);
    usage();return 2;
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    try{return run(Args(argv,argv+argc));}
    catch(const std::exception& e){std::cerr<<"error: "<<e.what()<<'\n';return 2;}
}

