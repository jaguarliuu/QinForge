#pragma once
#include "Dispatch.h"
#include <sstream>
#include <string>
namespace qin {
// The optical bus borrows its empty time slots for display. RAM, ROM and
// compute lanes remain electrically independent. x points east, y north.
struct Banner {
    enum : int { Numerals, Image16, Rule };
    std::array<Byte,Units> color{};
    int mode=Numerals,decoded=-1,painted=-1;
    int row=0;
    bool pair=false,playing=false;
    Byte code=90;
    // Pixels are made with the white side of the flag. Black is still bit 1.
    void ink(int x,int y,int width=1,int height=1){
        for(int j=y;j<y+height;++j)for(int i=x;i<x+width;++i)
            if(i>=0&&i<Cols&&j>=0&&j<Rows)color[j*Cols+i]=0;
    }
    void numeral(int left,int n){
        // Seven separate strokes. Digits span 14 tiles by 25 rows.
        constexpr int digits[10]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f};
        int m=digits[n];
        if(m&1)ink(left+1,38,12,3);
        if(m&2)ink(left+11,29,3,10);
        if(m&4)ink(left+11,18,3,10);
        if(m&8)ink(left+1,16,12,3);
        if(m&16)ink(left,18,3,10);
        if(m&32)ink(left,29,3,10);
        if(m&64)ink(left+1,27,12,3);
    }
    void board(Byte word){
        color.fill(1);
        const Byte wordCopy=word;
        const int n=word<10?1:word<100?2:3;
        for(int i=0,x=23+9*(n-1);i<n;++i,x-=18){
            numeral(x,word%10);word=Byte(word/10);
        }
        // Four little corners show an unset bit. Solid white encodes 0.
        for(int i=0;i<8;++i){
            int x=7+i*6;
            if(!digit(wordCopy,7-i))ink(x,6,4,4);
            else{
                ink(x,6);ink(x+3,6);ink(x,9);ink(x+3,9);
            }
        }
    }
    void bitmap(const Dispatch& r){
        color.fill(1);
        for(int y=0;y<16;++y)for(int x=0;x<16;++x){
            if(digit(r.imageByte(y*2+x/8),7-x%8))ink(6+3*x,46-3*y,3,3);
        }
    }
    void update(Field& f,const Dispatch& r,bool force=false){
        if(mode==Rule)return;
        if(!force&&painted==r.cycles&&decoded==r.arrived)return;
        if(force||r.arrived!=decoded){
            if(!r.arrived)color.fill(1);
            else if(mode==Numerals)board(r.last);
            else bitmap(r);
            decoded=r.arrived;
        }
        for(int y=0;y<Rows;++y){
            // A signal in transit has priority over the display.
            if(r.stages[y].serial)continue;
            for(int i=y*Cols;i<(y+1)*Cols;++i)f.relay(i,color[i]);
        }
        painted=r.cycles;
    }
    // Return the optical carrier to the paused relay without changing any
    // command, memory, result or lookup flags. Retain the received payload.
    std::array<Byte,Units> saved{};
    void release(Field& f,const Dispatch& r){
        for(int y=0;y<Rows;++y)for(int x=0;x<Cols;++x){
            if(mode==Rule)f.relay(y*Cols+x,saved[y*Cols+x]);
            else if(!r.stages[y].serial||Dispatch::desk(x,y))f.relay(y*Cols+x,1);
        }
        playing=false;painted=decoded=-1;
    }
    void begin(Field& f,const Dispatch& r,int next,bool start=true){
        release(f,r);
        mode=next;
        if(next==Rule){
            for(int i=0;i<Units;++i)saved[i]=f.at(i).carrier;
            reset(f,start);
        }else update(f,r,true);
    }
    void reset(Field& f,bool go){
        for(int i=0;i<Units;++i)f.relay(i,1);
        row=0;playing=go;
        for(int x=0;x<Cols;++x)f.relay(x,Byte(x==30||(pair&&x==29)));
    }
    void advance(Field& f){
        if(row+1>=Rows){playing=false;return;}
        std::array<int,Cols+2> cells{};
        for(int x=0;x<Cols;++x)cells[x+1]=f.poll(row*Cols+x,Wire::High);
        ++row;
        for(int x=0;x<Cols;++x){
            int value=(cells[x]<<2)|(cells[x+1]<<1)|cells[x+2];
            f.relay(row*Cols+x,digit(code,value));
        }
        if(row==Rows-1)playing=false;
    }
    // One image in the ROM is streamed out by a real 8-bit loop. There
    // is no image table in the UE renderer. Replace this program freely.
    static std::string source(){
        static constexpr unsigned glyph[]={
            0x0180,0x03c0,0x03c0,0x0180,0x0000,0x180c,0x180c,0x0000,
            0x0080,0x01c0,0x43e0,0xe7f2,0xfffe,0x0000,0x0ff0,0x7ffe
        };
        std::ostringstream src;
        src<<"; 16 x 16. Two bytes per line. MSB on the left.\n"
           <<"LDI 0\nSTA n\nnext: LDA n\nROM\nOUT\nLDA n\nADDI 1\nSTA n\nSUBI 32\nJNZ next\nHLT\n"
           <<"ORG 240\nn: BYTE 0\n\n";
        for(int i=0;i<32;++i)src<<"TABLE "<<i<<" "<<((glyph[i/2]>>(i%2?0:8))&255)<<"\n";
        return src.str();
    }
};
} // namespace qin
