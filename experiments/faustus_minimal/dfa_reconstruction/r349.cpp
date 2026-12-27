#include "r340.cpp"
#include <queue>
#include <tuple>

namespace transposed {
// Catalogue iteration order is lexicographic in edges then mask.
extern "C" int retrieve349(const int* trace,const int* w,Byte* out) {
    if(items.size()!=topology_count) return -1;
    int total=0, delta[36];
    for(int j=0;j<36;j++) {
        int q=trace[2*j], y=trace[2*j+1];
        if(unsigned(q)>=511 || unsigned(y)>1) return -1;
        int weight=w[31-__builtin_clz(unsigned(q+1))];
        if(weight<1 || weight>10000) return -1;
        total+=weight*y;
        delta[j]=weight*(1-2*y);
    }
    priority_queue<pair<int,int>> best;
    for(size_t i=0;i<items.size();i+=32) {
        const auto* base=endpoints.data()+(i/width)*Partial::columns*width+i%width;
        int diff[5][32]={};
        for(int j=0;j<36;j++) {
            alignas(32) Byte state[32];
            _mm256_store_si256(reinterpret_cast<__m256i*>(state),Partial::load(base,trace[2*j]));
            for(int k=0;k<32;k++) diff[state[k]][k]+=delta[j];
        }
        for(int k=0;k<32 && i+k<items.size();k++) {
            int bound=total;
            for(auto& d:diff) bound+=min(0,d[k]);
            if(best.size()==1024 && bound>=best.top().first) continue;
            int cost[32]={total};
            for(int a=1;a<31;a++) cost[a]=cost[a&(a-1)]+diff[__builtin_ctz(a)][k];
            for(unsigned bits=items[i+k].valid;bits;bits&=bits-1) {
                int a=__builtin_ctz(bits);
                if(best.size()==1024) {
                    if(cost[a]>=best.top().first) continue;
                    best.pop();
                }
                best.emplace(cost[a],32*(i+k)+a);
            }
        }
    }
    if(best.size()!=1024) return -1;
    while(!best.empty()) {
        int id=best.top().second;
        Byte* row=out+11*(best.size()-1);
        copy_n(items[id/32].t.begin(),10,row);
        row[10]=id%32;
        best.pop();
    }
    return 1024;
}
}

// Trusted internal rows. Match tie priority even if bank order differs.
extern "C" int choose349(const int* trace,const int* w,const Byte* rows) {
    int winner=-1;
    tuple<int,int,array<Byte,11>> best;
    for(int i=0;i<1024;i++) {
        const auto* t=rows+i*11;
        int cost=0,prefix=0;
        for(int j=0;j<48;j++) {
            unsigned word=trace[2*j]+1;
            int h=0, length=31-__builtin_clz(word);
            for(int k=length-1;k>=0;k--) h=t[2*h+((word>>k)&1)];
            if(((t[10]>>h)&1)!=trace[2*j+1]) {
                cost+=w[length];
                prefix+=j<36;
            }
            if(winner>=0 && cost>get<0>(best)) break;
        }
        array<Byte,11> table;
        copy_n(t,11,table.begin());
        auto priority=make_tuple(cost,prefix,table);
        if(winner<0 || priority<best) {winner=i; best=priority;}
    }
    return winner;
}
