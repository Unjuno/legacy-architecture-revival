#pragma once
#include <immintrin.h>

// Bit zero corresponds to the first candidate in this chunk.
inline Byte chunk_index(const Rule& rule,const Byte* p,int n){
    uint64_t live=n==64?~uint64_t(0):(uint64_t(1)<<n)-1;
    auto v=_mm512_maskz_loadu_epi8(live,p);
    for(int b:rule){
        auto bit=_mm512_set1_epi8(1<<(b>>1));
        uint64_t mask=_mm512_test_epi8_mask(v,bit);
        if(!(b&1)) mask=~mask;
        if(uint64_t next=live&mask) live=next;
        if(!(live&(live-1))) break;
    }
    return __builtin_ctzll(live);
}
inline Byte chunk_winner(const Rule& rule,const Byte* p,int n){
    return p[chunk_index(rule,p,n)];
}
inline Byte mask_winner(const Rule& rule,const Byte* p,int n){
    assert(n>0 && n<=128);
    Byte a=chunk_winner(rule,p,min(n,64));
    if(n<=64) return a;
    Byte b=chunk_winner(rule,p+64,n-64);
    for(int f:rule) if(((a^b)>>(f>>1))&1)
        return ((a>>(f>>1))&1)==(f&1)?a:b;
    return a;
}
