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

#ifdef R520
#include <tmmintrin.h>
struct VectorScores {
    __m128i lo,hi;
    explicit VectorScores(const Nibbles& t):
        lo(_mm_loadu_si128(reinterpret_cast<const __m128i*>(t.lo))),
        hi(_mm_loadu_si128(reinterpret_cast<const __m128i*>(t.hi))) {}
    __m128i score(const Byte* p) const {
        auto v=_mm_loadu_si128(reinterpret_cast<const __m128i*>(p));
        auto mask=_mm_set1_epi8(15);
        return _mm_xor_si128(_mm_shuffle_epi8(lo,_mm_and_si128(v,mask)),
            _mm_shuffle_epi8(hi,_mm_and_si128(_mm_srli_epi16(v,4),mask)));
    }
    Byte winner_index(const Byte* p,int n) const {
        assert(n>=16 && n<=128 && n%16==0);
        __m128i scores[8];
        auto best=_mm_setzero_si128();
        for(int j=0;j<n;j+=16){
            scores[j/16]=score(p+j);
            best=_mm_max_epu8(best,scores[j/16]);
        }
        best=_mm_max_epu8(best,_mm_srli_si128(best,8));
        best=_mm_max_epu8(best,_mm_srli_si128(best,4));
        best=_mm_max_epu8(best,_mm_srli_si128(best,2));
        best=_mm_max_epu8(best,_mm_srli_si128(best,1));
        auto peak=_mm_shuffle_epi8(best,_mm_setzero_si128());
        for(int j=0;j<n;j+=16){
            unsigned matches=_mm_movemask_epi8(_mm_cmpeq_epi8(scores[j/16],peak));
            if(matches) return j+__builtin_ctz(matches);
        }
        abort();
    }
    Byte winner(const Byte* p,int n) const {
        return p[winner_index(p,n)];
    }
};
#endif
