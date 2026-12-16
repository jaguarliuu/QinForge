#pragma once
#include "Circuits.h"
namespace qin {
// Reverse the physical layout. The columns next to the core hold four memory
// bits per row. A byte may therefore straddle several rows of terrain.
struct Slot {int address,bit,node;};
inline constexpr Slot resolve(int tile){
    int row=tile/Cols,x=tile%Cols;
    if(tile<0||tile>=Units)return {-1,-1,-1};
    if(inCore(tile))return {-1,7-(x-2)/7,(row-16)*7+(x-2)%7};
    int id=row<16?tile:row>=33?tile-Nodes*8:960+(row-16)*4+(x<2?x:x-56);
    return {id/8,7-id%8,-1};
}
inline constexpr int columnAt(double east){return east>=-3000.&&east<3000.?int((east+3000.)*.01):-1;}
inline constexpr int rowAt(double north){return north>=0.&&north<6000.?int(north/120.):-1;}
inline int tileAt(double north,double east){
    int x=columnAt(east),y=rowAt(north);
    return x<0||y<0?-1:y*Cols+x;
}
// Count from the physical flags. The pinned group may include a dissenting man.
inline int votes(const Field& f,int tile,Wire w){
    auto const& form=f.at(tile);
    int count=0;
    for(int i=form.start[key(w)];i<form.start[key(w)+1];++i){
        int p=form.order[i];
        for(int k=0;k<Squad;++k)count+=f.peek(tile,p,k);
    }
    return count;
}
static_assert(resolve(address(12,3)).bit==3&&resolve(core(2,GateP)).node==GateP);
}

