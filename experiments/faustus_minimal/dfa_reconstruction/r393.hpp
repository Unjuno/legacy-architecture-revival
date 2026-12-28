#pragma once
#include <immintrin.h>

// One-based heap numbering. Each block of 16 parents produces 32 children.
static void votes393(const Byte* row,Byte* out) {
    alignas(16) Byte h[512]={},lookup[16]={};
    for(int q=2;q<32;q++) h[q]=row[1+2*h[q/2]+q%2];
    for(int k=0;k<5;k++) lookup[k]=(row[11]>>k)&1;
    auto labels=_mm_load_si128((const __m128i*)lookup);
    for(int k=0;k<10;k++) lookup[k]=row[1+k];
    auto edge=_mm_load_si128((const __m128i*)lookup);
    for(int q=16;q<256;q+=16) {
        auto parents=_mm_load_si128((const __m128i*)(h+q));
        auto idx=_mm_add_epi8(parents,parents);
        auto left=_mm_shuffle_epi8(edge,idx);
        auto right=_mm_shuffle_epi8(edge,_mm_add_epi8(idx,_mm_set1_epi8(1)));
        _mm_store_si128((__m128i*)(h+2*q),_mm_unpacklo_epi8(left,right));
        _mm_store_si128((__m128i*)(h+2*q+16),_mm_unpackhi_epi8(left,right));
    }
    for(int q=1;q<496;q+=16)
        _mm_storeu_si128((__m128i*)(out+q-1),_mm_shuffle_epi8(labels,_mm_loadu_si128((const __m128i*)(h+q))));
    for(int q=497;q<512;q++) out[q-1]=(row[11]>>h[q])&1;
    out[511]=0;
}
