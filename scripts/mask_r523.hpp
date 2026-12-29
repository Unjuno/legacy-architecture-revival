#pragma once
#include <immintrin.h>

// One bit per candidate, in the original order. No input transpose.
template<class T> inline uint64_t ones(const T* p,T bit){
    constexpr int lanes=64/sizeof(T);
    uint64_t mask=0;
    for(int i=0;i<64;i+=lanes){
        auto group=_mm512_loadu_si512(p+i);
        uint64_t word;
        if constexpr(sizeof(T)==1) word=_mm512_test_epi8_mask(group,_mm512_set1_epi8(bit));
        else if constexpr(sizeof(T)==2) word=_mm512_test_epi16_mask(group,_mm512_set1_epi16(bit));
        else if constexpr(sizeof(T)==4) word=_mm512_test_epi32_mask(group,_mm512_set1_epi32(bit));
        else word=_mm512_test_epi64_mask(group,_mm512_set1_epi64(bit));
        mask|=word<<i;
    }
    return mask;
}

template<class T> inline Byte filter(const Task<T>& task,const T* p){
    uint64_t alive=~uint64_t(0);
    for(int b:task.rule){
        uint64_t mask=ones(p,T(T(1)<<(b>>1)));
        if(!(b&1)) mask=~mask;
        if(uint64_t next=mask&alive) alive=next;
        if(!(alive&(alive-1))) break;
    }
    return Byte(__builtin_ctzll(alive));
}
