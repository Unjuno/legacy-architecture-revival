#include "r225.cpp"

namespace transposed {
struct Partial {
    #ifdef R315_NO_PANEL
    static constexpr int cached=0;
#else
    static constexpr int cached=24;
#endif
    static constexpr int logical_columns=31+80+cached;
#ifdef R382_PACKED
    static constexpr int columns=(logical_columns+1)/2;
#else
    static constexpr int columns=logical_columns;
#endif
    static inline int direct_col[511];
    static inline __m256i load(const Byte* base,int q) {
        auto read=[&](int col) {
#ifdef R382_PACKED
            auto pair=_mm256_loadu_si256(reinterpret_cast<const __m256i*>(base+(col/2)*width));
            // Mask each byte after shifting so the adjacent lane cannot contribute.
            if(col&1) pair=_mm256_srli_epi16(pair,4);
            return _mm256_and_si256(pair,_mm256_set1_epi8(15));
#else
            return _mm256_loadu_si256(reinterpret_cast<const __m256i*>(base+col*width));
#endif
        };
        if(direct_col[q]>=0) return read(direct_col[q]);
        auto prefix=read(((q+1)>>4)-1);
        int offset=31+5*((q+1)&15);
        auto result=read(offset);
        for(int s=1;s<5;s++)
            result=_mm256_blendv_epi8(result,read(offset+s),
                                      _mm256_cmpeq_epi8(prefix,_mm256_set1_epi8(s)));
        return result;
    }
};

static void collect314(array<Byte,10>& t,int pos,int seen,const int* fixed,
                       const Byte* keep=nullptr,size_t* ordinal=nullptr) {
    if(pos<10) {
        if(pos/2>=seen) return;
        for(int x=0;x<=min(seen,4);x++) {
            t[pos]=x;
            collect314(t,pos+1,max(seen,x+1),fixed,keep,ordinal);
        }
        return;
    }
    if(seen!=5) return;
    if(keep && !keep[(*ordinal)++]) return;
    const auto j=items.size();
    items.push_back(Item{t,valid_masks(t)});
    Byte row[Partial::logical_columns+1]={};
    for(int q=1;q<31;q++) row[q]=t[2*row[(q-1)/2]+(q-1)%2];
    for(int s=0;s<5;s++) {
        Byte tree[31];
        tree[0]=s;
        for(int q=1;q<31;q++) tree[q]=t[2*tree[(q-1)/2]+(q-1)%2];
        for(int k=0;k<16;k++) row[31+5*k+s]=tree[15+k];
    }
    for(int k=0;k<Partial::cached;k++) {
        int v=fixed[k]+1;
        row[111+k]=v<=31 ? row[v-1] : row[31+5*(v&15)+row[(v>>4)-1]];
    }
    auto dest=endpoints.data()+(j/width)*Partial::columns*width+j%width;
#ifdef R382_PACKED
    for(int k=0;k<Partial::columns;k++) dest[k*width]=row[2*k]|(row[2*k+1]<<4);
#else
    for(int k=0;k<Partial::columns;k++) dest[k*width]=row[k];
#endif
}

extern "C" size_t build314(const int* fixed) {
    if(!items.empty() || !graphs.empty()) return 0;
    for(int q=0;q<511;q++) Partial::direct_col[q]=q<31?q:-1;
    for(int k=0;k<Partial::cached;k++) {
        if(unsigned(fixed[k])>=511) return 0;
        Partial::direct_col[fixed[k]]=111+k;
    }
    items.reserve(topology_count);
    endpoints.resize(((topology_count+width-1)/width)*Partial::columns*width);
    array<Byte,10> t{};
    collect314(t,0,1,fixed);
    assert(items.size()==topology_count);
    return endpoints.capacity()+sizeof(Item)*items.capacity()+sizeof(Partial::direct_col);
}

extern "C" int decode314(int,int,const int* trace,Byte* out,int* stats) {
    return scan222<true,true,false,40,Partial>(trace,out,stats);
}
}
