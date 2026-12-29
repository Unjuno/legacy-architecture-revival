#pragma once
// Input bit i toggles exactly the score bit belonging to field i.
struct Nibbles {
    Byte lo[16],hi[16];
    explicit Nibbles(const Rule& rule){
        Byte toggles[8]={};
        int base=0;
        for(int j=0;j<8;j++){
            int value=1<<(7-j);
            toggles[rule[j]>>1]=value;
            if(!(rule[j]&1)) base|=value;
        }
        lo[0]=base;
        hi[0]=0;
        for(unsigned i=1;i<16;i++){
            unsigned prev=i&(i-1),bit=__builtin_ctz(i);
            lo[i]=lo[prev]^toggles[bit];
            hi[i]=hi[prev]^toggles[bit+4];
        }
    }
    int score(unsigned v) const {return lo[v&15]^hi[v>>4];}
};
static_assert(sizeof(Nibbles)==32);
