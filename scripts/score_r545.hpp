#pragma once
#ifdef R547
Byte weights[128+94];
#elif defined(LIVE545)
float weights[97];
#else
float weights[4096];
#endif

inline float learned_score(int n,int count,int yes,int no){
    if(count*2>n || (count*2==n && yes>no)){
        count=n-count;
        swap(yes,no);
    }
#ifdef R547
    int offset=weights[n*16+count*4+yes];
    int tie=weights[128+offset+no-1];
    return 16*(yes+no)+tie;
#elif defined(LIVE545)
    auto z=_mm512_loadu_ps(weights+80);
    int i=0;
    for(int x:{n,count,yes,no}){
        auto input=_mm512_set1_ps(float(x)/7.f);
        z=_mm512_add_ps(z,_mm512_mul_ps(input,_mm512_loadu_ps(weights+16*i++)));
    }
    float terms[16];
    _mm512_storeu_ps(terms,_mm512_mul_ps(_mm512_max_ps(z,_mm512_setzero_ps()),_mm512_loadu_ps(weights+64)));
    float score=weights[96];
    for(float v:terms) score+=v;
    return score;
#else
    return weights[512*n+64*count+8*yes+no];
#endif
}
