#include "r257.cpp"

// Signed changes relative to the all-reject mask. Even the sum of
// absolute changes fits int16 (40*65 + 8*64).
extern "C" int early259(const int *trace,Byte *out) {
    using namespace transposed;
    if(items.empty()) return -1;
    int reject=0;
    for(int j=0;j<48;j++) {
        if(unsigned(trace[2*j])>=511 || unsigned(trace[2*j+1])>1) return -2;
        reject+=trace[2*j+1]*(64+(j<40));
    }
    std::priority_queue<uint64_t> best;
    for(size_t block=0;block<items.size();block+=width) {
        alignas(32) int16_t delta[5][width]={};
        for(int j=0;j<48;j++) {
            auto row=endpoints.data()+block*511+trace[2*j]*width;
            int change=(1-2*trace[2*j+1])*(64+(j<40));
            const auto weight=_mm256_set1_epi16(change);
            for(size_t k=0;k<width;k+=16) {
                auto ids=_mm256_cvtepu8_epi16(_mm_loadu_si128(
                    reinterpret_cast<const __m128i*>(row+k)));
                for(int s=0;s<5;s++) {
                    auto match=_mm256_cmpeq_epi16(ids,_mm256_set1_epi16(s));
                    auto dest=reinterpret_cast<__m256i*>(delta[s]+k);
                    auto sum=_mm256_add_epi16(_mm256_load_si256(dest),
                                              _mm256_and_si256(match,weight));
                    _mm256_store_si256(dest,sum);
                }
            }
        }
        for(size_t k=0;k<width && block+k<items.size();k++) {
            size_t i=block+k;
            int bound=reject;
            for(auto &state:delta) bound+=std::min(0,int(state[k]));
            // Relax mask validity. Equal loss loses on ascending graph ID.
            if(best.size()==256 && bound>=int(best.top()>>23)) continue;
            int cost[32];
            cost[0]=reject;
            for(unsigned mask=1;mask<32;mask++)
                cost[mask]=cost[mask&(mask-1)]+delta[__builtin_ctz(mask)][k];
            for(unsigned bits=items[i].valid;bits;bits&=bits-1) {
                unsigned mask=__builtin_ctz(bits);
                uint64_t key=(uint64_t(cost[mask])<<23)|(32*i+mask);
                if(best.size()==256 && best.top()<=key) continue;
                best.push(key);
                if(best.size()>256) best.pop();
            }
        }
    }
    for(int k=255;k>=0;k--) {
        auto key=best.top();
        best.pop();
        auto index=key%8388608;
        const auto &t=items[index/32].t;
        out[12*k]=key>>29;
        std::copy(t.begin(),t.end(),out+12*k+1);
        out[12*k+11]=index%32;
    }
    return 256;
}
