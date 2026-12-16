#pragma once
#include "Circuits.h"
#include <cctype>
#include <map>
#include <sstream>
#include <string>
namespace qin {
using Image=std::array<Byte,256>;
struct Program {
    Image data{},table{};
    int errorLine=0, instructions=0;
    std::string error;
    explicit operator bool()const{return error.empty() && instructions>0;}
};
// Deliberately tiny text format. Two bytes per instruction. No host system
// calls, recursion or expression evaluation. Labels are resolved in pass two.
inline Program assemble(std::string source) {
    Program result{};
    if(source.size()>=3&&source.compare(0,3,"\xEF\xBB\xBF")==0)source.erase(0,3);
    std::map<std::string,int> symbols;
    int line=0;
    auto fail=[&](const char* msg){result.errorLine=line;result.error=msg;return result;};
    if(source.size()>65536)return fail("source >64 KiB");
    auto scalar=[](const std::string& s,int& val){
        int radix=10;
        size_t p=0;
        if(s.rfind("0X",0)==0){radix=16;p=2;}
        if(s.rfind("0B",0)==0){radix=2;p=2;}
        if(s.size()==p)return false;
        val=0;
        for(;p<s.size();++p){
            int d=(s[p]>='0'&&s[p]<='9')?s[p]-'0':(s[p]>='A'&&s[p]<='F'?s[p]-'A'+10:999);
            if(d>=radix)return false;
            val=val*radix+d;
            if(val>255)return false;
        }
        return true;
    };
    for(int pass=0;pass<2;++pass){
        int pos=0;
        std::istringstream input(source);
        std::string s;
        line=0;
        bool used[256]={},set[256]={};
        while(std::getline(input,s)){
            ++line;
            s=s.substr(0,s.find_first_of(";#"));
            for(char& ch:s)ch=char(std::toupper((unsigned char)ch));
            std::istringstream words(s);
            std::string w,arg,extra;
            if(!(words>>w))continue;
            if(w.back()==':'){
                w.pop_back();
                if(w.empty()||std::isdigit((unsigned char)w.front())||w.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ_0123456789")!=std::string::npos)return fail("invalid label");
                if(pos>255)return fail("label outside RAM");
                if(!pass && !symbols.emplace(w,pos).second)return fail("duplicate label");
                if(!(words>>w))continue;
            }
            words>>arg;
            if(w=="TABLE"){
                std::string literal;
                int row=0,val=0;
                if(!scalar(arg,row)||!(words>>literal)||!scalar(literal,val)||(words>>extra))
                    return fail("TABLE index byte");
                if(set[row])return fail("duplicate TABLE index");
                result.table[row]=Byte(val);set[row]=true;
                continue;
            }
            if(words>>extra)return fail("too many arguments");
            if(w=="ORG"){
                if(!scalar(arg,pos))return fail("ORG 0..255");
                continue;
            }
            bool raw=w=="BYTE";
            int k=0;
            if(!raw){
                while(k<int(Op::Count)&&w!=mnemonic[k])++k;
                if(k==int(Op::Count))return fail("unknown opcode");
            }
            if((raw||requiresArg(Op(k)))!=!arg.empty())return fail("argument count");
            int val=0;
            if(!arg.empty()&&!scalar(arg,val)&&pass){
                auto it=symbols.find(arg);
                if(it==symbols.end())return fail("unknown label or invalid byte");
                val=it->second;
            }
            if(pos+(raw?1:2)>256)return fail("program exceeds RAM");
            if(used[pos]||(!raw&&used[pos+1]))return fail("overlap");
            if(!raw){
                used[pos]=true;result.data[pos++]=Byte(k);
                if(pass)++result.instructions;
            }
            used[pos]=true;result.data[pos++]=Byte(val);
        }
    }
    if(result.instructions==0)return fail("no instruction");
    return result;
}

enum class Demo : Byte { Sum,Fibonacci,Product,Rotate,Euclid };
inline std::string sourceOf(Demo demo){
    switch(demo){
    case Demo::Sum:
        return "LDI 10\nSTA n\nLDI 0\nSTA s\nloop: LDA s\nADD n\nSTA s\nOUT\nLDA n\nSUBI 1\nSTA n\nJNZ loop\nLDA s\nOUT\nHLT\nORG 240\nn: BYTE 0\ns: BYTE 0\n";
    case Demo::Fibonacci:
        return "LDI 0\nSTA lo\nLDI 1\nSTA hi\nOUT\nloop: LDA lo\nADD hi\nJC done\nOUT\nSTA tmp\nLDA hi\nSTA lo\nLDA tmp\nSTA hi\nJMP loop\ndone: LDA hi\nHLT\nORG 240\nlo: BYTE 0\nhi: BYTE 0\ntmp: BYTE 0\n";
    case Demo::Product:
        return "LDI 13\nSTA x\nLDI 11\nSTA n\nLDI 0\nSTA s\nloop: LDA s\nADD x\nSTA s\nOUT\nLDA n\nSUBI 1\nSTA n\nJNZ loop\nLDA s\nHLT\nORG 240\nn: BYTE 0\nx: BYTE 0\ns: BYTE 0\n";
    case Demo::Euclid:
        return "LDI 84\nSTA a\nLDI 36\nSTA b\nloop: LDA a\nSUB b\nJZ done\nJNC small\nSTA a\nJMP loop\nsmall: LDA b\nSUB a\nSTA b\nJMP loop\ndone: LDA a\nOUT\nHLT\nORG 240\na: BYTE 0\nb: BYTE 0\n";
    case Demo::Rotate:
        return "LDI 1\nloop: OUT\nSHL\nJNC loop\nLDI 1\nJMP loop\n";
    }
    return "HLT";
}
} // namespace qin
