#include "r256.cpp"

extern "C" int audit257(const int *trace,const Byte *target,Byte *out,int *stats,Byte *early) {
    return auditRanks(trace,target,out,stats,early);
}

// Encode the priority tuple as one additive integer. Unlike the scalar
// verifier, use the endpoint index and a 32-mask subset sum recurrence.
extern "C" int early257(const int *trace,Byte *out) {
    using namespace transposed;
    if(items.empty()) return -1;
    for(int j=0;j<48;j++)
        if(unsigned(trace[2*j])>=511 || unsigned(trace[2*j+1])>1) return -2;
    std::priority_queue<uint64_t> best;
    for(size_t i=0;i<items.size();i++) {
        const auto *base=endpoints.data()+(i/width)*width*511+i%width;
        int cost[32]={},delta[5]={};
        for(int j=0;j<48;j++) {
            int value=64+(j<40);
            int sign=trace[2*j+1];
            cost[0]+=sign*value;
            delta[base[trace[2*j]*width]]+=sign ? -value : value;
        }
        for(unsigned mask=1;mask<31;mask++)
            cost[mask]=cost[mask&(mask-1)]+delta[__builtin_ctz(mask)];
        for(unsigned bits=items[i].valid;bits;bits&=bits-1) {
            unsigned mask=__builtin_ctz(bits);
            uint64_t key=(uint64_t(cost[mask])<<23)|(32*i+mask);
            if(best.size()==256 && best.top()<=key) continue;
            best.push(key);
            if(best.size()>256) best.pop();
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
