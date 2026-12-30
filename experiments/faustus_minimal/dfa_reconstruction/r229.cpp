#include "r225.cpp"

extern "C" int refresh229(const int *trace,Byte *out,int *stats) {
    return transposed::scan222<true,true,false,56>(trace,out,stats);
}

// Exhaustive reference: traverse every valid mask, no SIMD bounds or bins.
extern "C" int check229(const int *trace,Byte *out) {
    using namespace transposed;
    int best=57;
    for(const auto& item:items) {
        int counts[5][2]={};
        for(int j=0;j<56;j++) {
            int q=trace[2*j], y=trace[2*j+1];
            if(unsigned(q)>=511 || unsigned(y)>1) return -2;
            int h=0;
            for(int b=30-__builtin_clz(unsigned(q+1));b>=0;b--)
                h=item.t[2*h+(((q+1)>>b)&1)];
            counts[h][y]++;
        }
        for(unsigned bits=item.valid;bits;bits&=bits-1) {
            int mask=__builtin_ctz(bits),loss=0;
            for(int s=0;s<5;s++) loss+=counts[s][1-((mask>>s)&1)];
            if(loss<best) {
                best=loss;
                out[0]=loss;
                std::copy(item.t.begin(),item.t.end(),out+1);
                out[11]=mask;
            }
        }
    }
    return best;
}
