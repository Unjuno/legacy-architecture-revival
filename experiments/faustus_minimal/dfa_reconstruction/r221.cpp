#include "r220.cpp"

static bool complete(int code) {
    int a=code&7, b=(code>>3)&7, c=(code>>6)&7, left=15^a;
    return (left&b) && (left&~b) && (a&c) && (a&~c);
}

template<bool lookup>
static int early(const Byte *t,int *ids,const uint16_t *lut) {
    Byte states[4][511]={};
    int mask=0,code=0;
    for(int q=0;q<511;q++) {
        int col=0;
        for(int i=0;i<4;i++) {
            auto table=t+11*i;
            if(q) states[i][q]=table[2*states[i][(q-1)/2]+((q-1)%2)];
            col=2*col+((table[10]>>states[i][q])&1);
        }
        int cut=col>=8 ? 15^col : col;
        if(!cut || (mask&(1<<(cut-1)))) continue;
        ids[cut]=q|(int(col>=8)<<9);
        mask|=1<<(cut-1);
        code=lookup ? lut[mask] : greedy(mask);
        if(complete(code)) break;
    }
    return code;
}

extern "C" uint64_t timed(int mode,int n,int repeats,const Byte *inputs,
                          const uint16_t *lut,uint32_t *out) {
    using Clock=std::chrono::steady_clock;
    auto start=Clock::now();
    for(int r=0;r<repeats;r++) for(int i=0;i<n;i++) {
        int ids[8]={};
        const Byte *t=inputs+44*i;
        int code=mode==0 ? greedy(encode(t,ids)) :
                 mode==1 ? early<false>(t,ids,lut) : early<true>(t,ids,lut);
        int a=ids[code&7],b=ids[(code>>3)&7],c=ids[(code>>6)&7];
        if(a>>9) std::swap(b,c);
        out[r*n+i]=(a&511)|((b&511)<<9)|((c&511)<<18);
    }
    return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();
}
