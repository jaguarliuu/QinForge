#pragma once
// Tian Shu. Portable simulation. A flag is a logical value, colour is presentation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <vector>

namespace qin {
using Byte=std::uint8_t;
constexpr int Cols=60, Rows=50, Units=Cols*Rows, Side=10, Platoons=100, Squad=100;
constexpr int Soldiers=Units*Platoons*Squad;
constexpr int Width=Cols*Side, Height=Rows*Side;
constexpr int Lanes=8, Nodes=7*17;
constexpr int BankSize=256, BytesOfCode=256;
constexpr int RomSize=256;
static_assert(2*Width+2*Height-4>=RomSize*8);
static_assert(Soldiers==30000000);
static_assert(Nodes*Lanes+BankSize*8==Units);

enum class Wire : Byte { Left,Right,Result,Sync,High,Low };
constexpr int key(Wire w){return static_cast<int>(w);}
constexpr int core(int bit,int node) {
    // 8 slices. Viewed from the terrace the MSB is on the left.
    return (16+node/7)*Cols+2+(7-bit)*7+node%7;
}
constexpr bool inCore(int i){
    int x=i%Cols,y=i/Cols;
    return x>=2 && x<58 && y>=16 && y<33;
}
constexpr int address(int addr,int bit){
    int n=(addr&255)*8+7-bit;
    return n<960 ? n : n<1028 ? (16+(n-960)/4)*Cols+((n%4<2)?n%4:56+n%4) : n+952;
}
constexpr int stamp(int t,int p){
    return ((t/Cols)*Side+p/Side)*Width+(t%Cols)*Side+p%Side;
}
constexpr Byte digit(int v,int bit){return Byte((v>>bit)&1);}
constexpr Byte put(Byte v,int bit,Byte value){return Byte((v&~(1<<bit))|(value<<bit));}
struct Signal {
    Byte left=1,right=1,result=1,sync=1;
    Byte wire(Wire w) const {
        switch(w) {
            case Wire::Left:return left;
            case Wire::Right:return right;
            case Wire::Result:return result;
            case Wire::Sync:return sync;
            case Wire::High:return 1;
            default:return 0;
        }
    }
};
struct Formation {
    std::array<Wire,Platoons> role{};
    // Compact indirect indexing makes each vote a collection of contiguous runs.
    std::array<Byte,Platoons> order{};
    std::array<Byte,7> start{};
    Signal level{};
    Byte carrier=1;
    void lay(int tile) {
        int x=tile%Cols,y=tile/Cols;
        start.fill(0);
        for(int i=0;i<100;++i) {
            int a=i%Side,b=i/Side;
            int xx=x*10+a, yy=y*10+b;
            // The central and return lanes are reference lines. Other traces carry
            // real bits. Interlocking stepped tracks avoid a uniform checkerboard.
            if(x>=30)a=9-a;
            if(y>=25)b=9-b;
            int u=x<30?x:59-x, v=y<25?y:49-y;
            if(u%2)a=9-a;
            if(v%2)b=9-b;
            bool vertical=((u/2+v/2*3)%5==0);
            if(vertical)std::swap(a,b);
            int bend=((u/2+v/2)%2?3:6), lo=((u/2+2*v)%2==0?2:3), hi=7;
            Wire w=Wire::High;
            if((b==(a<bend?lo:hi)) || (a==bend&&b>=lo&&b<=hi))
                w=Wire::Result;
            else if((a<2&&b==6) || (a==1&&b==5) || (a==2&&b==5))
                w=Wire::Left;
            else if((a>=7&&b==4)||(a==8&&b==3)||(a==7&&b==3))
                w=Wire::Right;
            else if((b==0&&a>=3) || (a==3&&b==1))
                w=Wire::Sync;
            if(xx==299 || xx==300 || yy==249 || yy==250) w=Wire::Low;
            role[i]=w;
            ++start[key(w)+1];
        }
        for(int i=1;i<=6;++i)start[i]+=start[i-1];
        auto ptr=start;
        for(int i=0;i<100;++i)order[ptr[key(role[i])]++]=Byte(i);
    }
};

// A hundred men in each platoon, grouped by physical position. Stored separately
// so a damaged flag can be injected and majority voting can correct it.
class Field {
    std::vector<Byte> men;
    std::vector<Formation> formations;
    std::vector<Byte> changed;
    std::vector<int> dirty;
    // The central white cross has 2196 platoons separate from the relay and
    // RAM lanes. Map its first 2048 platoons in tile order to a lookup bank.
    std::array<int,RomSize*8> lookup{};
    std::array<Byte,RomSize> nominal{};
    Byte* head(int tile,int p){return men.data()+(tile*100+p)*100;}
    const Byte* head(int tile,int p)const{return men.data()+(tile*100+p)*100;}
public:
    Field():men(Soldiers,1),formations(Units),changed(Units,0){
        dirty.reserve(Units);int cursor=0;
        for(int i=0;i<Units;++i){
            auto& f=formations[i];
            f.lay(i);
            for(int p=0;p<100;++p)
                if(f.role[p]==Wire::Low){
                    if(cursor<RomSize*8)lookup[cursor++]=i*100+p;
                    std::memset(head(i,p),0,100);
                }
            mark(i);
        }
    }
    Field(const Field&)=delete;
    Field& operator=(const Field&)=delete;
    void mark(int i){if(!changed[i]){dirty.push_back(i);changed[i]=1;}}
    void resetDirty(){for(int i:dirty)changed[i]=0;dirty.clear();}
    const std::vector<int>& changes()const{return dirty;}
    const Formation& at(int i)const{return formations[i];}
    Byte peek(int tile,int p,int man=0)const{return head(tile,p)[man];}
    void inject(int tile,int p,int man,Byte value){head(tile,p)[man]=value&1;mark(tile);}
    int count(int tile,Wire wire)const{
        const auto& f=at(tile);
        int w=key(wire);
        return (f.start[w+1]-f.start[w])*100;
    }
    static int ones(const Byte* p){
        unsigned sum=0;
        for(int j=0;j<100;++j)sum+=p[j];
        return int(sum);
    }
    Byte poll(int tile,Wire wire=Wire::Result)const{
        const auto& f=at(tile);
        int w=key(wire), votes=0;
        for(int j=f.start[w];j<f.start[w+1];++j) votes+=ones(head(tile,f.order[j]));
        int total=count(tile,wire);
        // Strict majority. A tie leaves the latch at its previous commanded level.
        return votes*2==total?(wire==Wire::High ? f.carrier : f.level.wire(wire)):Byte(votes*2>total);
    }
    void set(int tile,Signal s,bool force=false){
        auto& f=formations[tile];
        for(int bit=0;bit<4;++bit){
            Wire w=static_cast<Wire>(bit);
            Byte value=s.wire(w);
            if(!force && value==f.level.wire(w))continue;
            for(int j=f.start[bit];j<f.start[bit+1];++j)std::memset(head(tile,f.order[j]),value,100);
            mark(tile);
        }
        f.level=s;
    }
    // The high-idle cohorts form an electrically isolated optical bus.
    void relay(int tile,Byte flag,bool force=false){
        auto& f=formations[tile];
        if(f.carrier==flag&&!force)return;
        f.carrier=flag;
        constexpr int w=key(Wire::High);
        for(int j=f.start[w];j<f.start[w+1];++j)std::memset(head(tile,f.order[j]),flag,100);
        mark(tile);
    }
    int cohort(Byte slot,int bit)const{return lookup[slot*8+bit];}
    void install(const std::array<Byte,RomSize>& image){
        nominal=image;
        for(int i=0;i<RomSize*8;++i){
            int code=lookup[i];
            std::memset(head(code/100,code%100),digit(image[i/8],i%8),100);
            mark(code/100);
        }
    }
    Byte table(Byte index)const{
        Byte value=0;
        for(int bit=0;bit<8;++bit){
            int code=cohort(index,bit);
            int n=ones(head(code/100,code%100));
            value=put(value,bit,n==50?digit(nominal[index],bit):Byte(n>50));
        }
        return value;
    }
    void write(int addr, Byte val, bool select=true){
        for(int i=0;i<8;++i){
            Byte b=digit(val,i);
            set(address(addr,i),select?Signal{digit(addr,i),b,b,0}:Signal{1,1,b,1},true);
        }
    }
    Byte read(int addr)const{
        Byte v=0;
        for(int i=0;i<8;++i)v=put(v,i,poll(address(addr,i)));
        return v;
    }
    void select(int addr,bool active){
        for(int i=0;i<8;++i){
            int cell=address(addr,i);
            Byte b=at(cell).level.result;
            set(cell,active?Signal{digit(addr,i),b,b,0}:Signal{1,1,b,1});
        }
    }
};
} // namespace qin
