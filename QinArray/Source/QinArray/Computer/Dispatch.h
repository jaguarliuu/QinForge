#pragma once
#include "Legions.h"
#include <deque>

namespace qin {
// A 50-hop optical line, independent of memory cells in the same square.
// The receiver reconstructs all eight bits from votes, never from metadata.
class Dispatch {
public:
    struct Packet { Byte source=0; int serial=0; };
    std::array<Packet,Rows> stages{};
    std::deque<Packet> queue;
    std::array<Byte,3> panel{};
    int sent=0,arrived=0,faults=0,lastHop=-1,cycles=0;
    int spacing=5,wait=0;
    Byte last=0;
    // The most recent 32 bytes as received at the north row. The page
    // uses this stream, including transmission errors, never the sent bytes.
    std::array<Byte,32> received{};
    Byte imageByte(int i)const{
        if(i<0||i>=32||arrived==0)return 0;
        const int used=(arrived-1)%32+1;
        return i<used?received[i]:0;
    }
    bool panelOn=false;
    static constexpr int lane(int x){return 7-((x+6)&7);}
    static constexpr bool desk(int x,int row){return row>=5&&row<=7&&x>=26&&x<34;}
    static constexpr int deskTile(int reg,int bit){return (7-reg)*Cols+33-bit;}
    bool busy()const{return sent!=arrived;}
    bool blocked()const{return queue.size()>=32;}
    bool transmit(Byte word){
        if(blocked())return false;
        queue.push_back({word,++sent});return true;
    }
    void reset(Field& f){
        for(int i=0;i<Units;++i)f.relay(i,1);
        *this=Dispatch{};
    }
    void display(Field& f,bool visible,Byte a,Byte b,Byte y){
        if(!visible && !panelOn)return;
        panelOn=visible;
        panel={a,b,y};
        for(int n=0;n<3;++n)for(int i=0;i<8;++i)
            f.relay(deskTile(n,i),visible?digit(panel[n],i):1);
    }
    Byte getPanel(const Field& f,int reg)const{
        Byte word=0;
        for(int i=0;i<8;++i)word=put(word,i,f.poll(deskTile(reg,i),Wire::High));
        return word;
    }
    static Byte receive(const Field& f,int row){
        int count[8]={},total[8]={};
        for(int x=0;x<Cols;++x){
            if(desk(x,row))continue;
            const int bit=lane(x);
            count[bit]+=f.poll(row*Cols+x,Wire::High);
            ++total[bit];
        }
        Byte word=0;
        for(int b=0;b<8;++b)word=put(word,b,Byte(2*count[b]>total[b]));
        return word;
    }
    static void lay(Field& f,int row,Byte word){
        for(int x=0;x<Cols;++x)
            if(!desk(x,row))f.relay(row*Cols+x,digit(word,lane(x)));
    }
    void shift(Field& f){
        ++cycles;
        if(wait>0)--wait;
        if(!busy())return;
        // Descending scan: every previous row remains physically intact until read.
        if(stages[Rows-1].serial){
            last=receive(f,Rows-1);
            if(last!=stages[Rows-1].source)++faults;
            received[arrived%32]=last;
            ++arrived;
        }
        int leading=-1;
        for(int k=Rows-1;k>=1;--k){
            if(stages[k-1].serial){
                Byte fresh=receive(f,k-1);
                lay(f,k,fresh);
                if(leading<0)leading=k;
            }else if(stages[k].serial)lay(f,k,255);
            stages[k]=stages[k-1];
        }
        if(wait<=0&&!queue.empty()){
            stages[0]=queue.front();queue.pop_front();
            lay(f,0,stages[0].source);
            wait=spacing;
            if(leading<0)leading=0;
        }else{
            if(stages[0].serial)lay(f,0,255);
            stages[0]={};
        }
        lastHop=leading;
    }
};
} // namespace qin
