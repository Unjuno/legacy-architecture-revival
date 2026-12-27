#include "r225.cpp"
#include <queue>

extern "C" int refresh256(const int *trace, Byte *out) {
    int stats[6]={};
    return transposed::scan222<true,true,false,52>(trace,out,stats);
}

// Independently traverse every topology and valid mask, ignoring SIMD bounds.
// Key fields: cumulative losses (6 bits each), then catalogue ID (23 bits).
using Key256 = uint64_t;
static Key256 key256(int a,int b,int c,unsigned id) {
    return (((Key256(a)*64+b)*64+c)<<23)|id;
}
static int auditRanks(const int *trace,const Byte *target,Byte *out,int *stats,Byte *early) {
    using namespace transposed;
    using Heap = std::priority_queue<Key256>;
    Heap best[2],prefix;
    int count=0,rank=1,before=1;
    unsigned id=0;
    while(id<items.size() && !std::equal(items[id].t.begin(),items[id].t.end(),target)) ++id;
    if(id==items.size() || target[10]>=32 || !(items[id].valid&(1u<<target[10]))) return -1;
    unsigned code=id*32+target[10];
    int gold[3]={};
    for(int j=0;j<52;j++) {
        unsigned q=trace[2*j],y=trace[2*j+1];
        if(q>=511 || y>1) return -2;
        int h=0;
        for(int bit=30-__builtin_clz(q+1);bit>=0;--bit)
            h=target[2*h+(((q+1)>>bit)&1)];
        gold[(j>=40)+(j>=48)]+=int(((target[10]>>h)&1)!=y);
    }
    Key256 wanted=key256(gold[0]+gold[1]+gold[2],gold[0]+gold[1],gold[0],code);
    for(unsigned i=0;i<items.size();++i) {
        const auto &item=items[i];
        int counts[3][5][2]={};
        for(int j=0;j<52;j++) {
            unsigned word=trace[2*j]+1;
            int h=0;
            for(int bit=30-__builtin_clz(word);bit>=0;--bit)
                h=item.t[2*h+((word>>bit)&1)];
            counts[(j>=40)+(j>=48)][h][trace[2*j+1]]++;
        }
        for(unsigned bits=item.valid;bits;bits&=bits-1) {
            int mask=__builtin_ctz(bits),loss[3]={};
            for(int s=0;s<5;++s)
                for(int j=0;j<3;++j) loss[j]+=counts[j][s][1-((mask>>s)&1)];
            unsigned index=i*32+mask;
            int mid=loss[0]+loss[1],last=mid+loss[2];
            Key256 keys[]={key256(last,mid,loss[0],index),key256(last,0,0,index)};
            if(early) {
                auto key=key256(mid,loss[0],0,index);
                if(prefix.size()<256 || key<prefix.top()) {
                    prefix.push(key);
                    if(prefix.size()>256) prefix.pop();
                }
            }
            rank+=keys[0]<wanted;
            before+=loss[0]<gold[0] || (loss[0]==gold[0] && index<code);
            ++count;
            for(int j=0;j<2;++j) {
                if(best[j].size()==16 && best[j].top()<=keys[j]) continue;
                best[j].push(keys[j]);
                if(best[j].size()>16) best[j].pop();
            }
        }
    }
    if(early) for(int k=255;k>=0;--k) {
        auto key=prefix.top();
        prefix.pop();
        unsigned index=key&((1u<<23)-1);
        auto row=early+12*k;
        row[0]=key>>35;
        const auto &t=items[index>>5].t;
        std::copy(t.begin(),t.end(),row+1);
        row[11]=index&31;
    }
    stats[0]=rank;
    stats[1]=before;
    for(int j=0;j<2;++j) for(int k=15;k>=0;--k) {
        auto key=best[j].top();
        best[j].pop();
        unsigned index=key&((1u<<23)-1);
        auto row=out+12*(16*j+k);
        row[0]=key>>35;
        const auto &t=items[index>>5].t;
        std::copy(t.begin(),t.end(),row+1);
        row[11]=index&31;
    }
    return count;
}

extern "C" int audit256(const int *trace,const Byte *target,Byte *out,int *stats) {
    return auditRanks(trace,target,out,stats,nullptr);
}
