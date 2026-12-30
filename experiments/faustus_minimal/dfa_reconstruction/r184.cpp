#include "r177_catalog.hpp"
#include <cstdint>

struct Group {
    size_t first, stop;
    array<Byte,511> invariant;
};
static vector<Group> groups;
extern "C" long long setup() {
    assert(graphs.empty());
    Graph tmp;
    generate(tmp,0,1);
    return languages;
}

extern "C" size_t prepare() {
    assert(groups.empty() && !graphs.empty());
    for(size_t i=0;i<graphs.size();) {
        Group g{i,i+1,graphs[i].endpoint};
        while(g.stop<graphs.size() &&
              equal(graphs[i].t.begin(),graphs[i].t.begin()+8,graphs[g.stop].t.begin())) {
            const auto& h=graphs[g.stop++].endpoint;
            for(int q=0;q<511;q++) if(h[q]!=g.invariant[q]) g.invariant[q]=5;
        }
        groups.push_back(g);
        i=g.stop;
    }
    return sizeof(Group)*groups.capacity();
}

using Bits = uint64_t;
static int lower(const Bits *states,Bits labels) {
    int total=0;
    for(int s=0;s<5;s++) total+=min(__builtin_popcountll(states[s]&labels),
                                     __builtin_popcountll(states[s]&~labels));
    return total;
}

using Panel = array<uint32_t,5>;
template<bool prune, bool cached=false, bool early=false, int N=40>
static int run(const int *trace,Byte *out,int *stats,const Panel *index=nullptr) {
    Bits labels=0;
    int q[N];
    for(int i=0;i<N;i++) {
        q[i]=trace[2*i];
        if(unsigned(q[i])>=511 || unsigned(trace[2*i+1])>1) return -1;
        labels|=Bits(trace[2*i+1])<<i;
    }
    array<vector<pair<const Graph*,int>>,N+1> bins;
    int cutoff=N, kept=0;
    // Ties cannot beat earlier items once the cutoff bin fills.
    auto skip=[&](int bound) {return kept>=1024 && bound>=cutoff;};
    auto scan=[&](size_t first,size_t stop) {
        for(size_t j=first;j<stop;j++) {
            const auto& g=graphs[j];
            Bits states[5]={}, pred[32]={};
            stats[2]++;
            if constexpr(cached) {
                for(int s=0;s<5;s++) states[s]=index[j][s];
                if(early && skip(lower(states,labels))) {
                    stats[5]++;
                    continue;
                }
            }
            for(int i=cached?24:0;i<N;i++) states[g.endpoint[q[i]]]|=Bits(1)<<i;
            if(prune && skip(lower(states,labels))) continue;
            stats[3]++;
            stats[4]+=g.masks.size();
            for(int m=1;m<31;m++) pred[m]=pred[m&(m-1)]|states[__builtin_ctz(m)];
            for(int m:g.masks) {
                int loss=__builtin_popcountll(pred[m]^labels);
                if(loss>cutoff || bins[loss].size()==1024) continue;
                bins[loss].emplace_back(&g,m);
                ++kept;
                while(cutoff && kept-int(bins[cutoff].size())>=1024) {
                    kept-=bins[cutoff].size();
                    --cutoff;
                }
            }
        }
    };
    if(prune) {
        for(const Group& g:groups) {
            Bits states[6]={};
            for(int i=0;i<N;i++) states[g.invariant[q[i]]]|=Bits(1)<<i;
            stats[0]++;
            if(skip(lower(states,labels))) {stats[1]++;continue;}
            scan(g.first,g.stop);
        }
    } else scan(0,graphs.size());
    int n=0;
    for(int loss=0;loss<=cutoff;loss++) for(auto [g,m]:bins[loss]) {
        *out++=loss;
        for(auto v:g->t) *out++=v;
        *out++=m;
        if(++n==1024) return n;
    }
    return n;
}

extern "C" int decode184(int mode,const int *trace,Byte *out,int *stats) {
    fill(stats,stats+5,0);
    return mode ? run<true>(trace,out,stats) : run<false>(trace,out,stats);
}
