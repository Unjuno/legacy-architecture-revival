#include "r359.cpp"
#include <cmath>

// Internal binding for fixed R359 bank and validated length weights.
extern "C" int acquire360(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight) {
    vector<Byte> votes(1024*512);
    int cost[1024]={};
    for(int i=0;i<1024;i++) {
        const auto* r=bank+12*i;
        Byte h[511]={};
        auto* v=votes.data()+512*i;
        for(int q=0;q<511;q++) {
            if(q) h[q]=r[1+2*h[(q-1)/2]+(q-1)%2];
            v[q]=(r[11]>>h[q])&1;
        }
        for(int j=0;j<36;j++) {
            int q=prefix[2*j];
            if(v[q]!=prefix[2*j+1]) cost[i]+=weight[31-__builtin_clz(unsigned(q+1))];
        }
    }
    for(int step=0;step<12;step++) {
        int best=*min_element(cost,cost+1024);
        int yes[512]={},total=0;
        for(int i=0;i<1024;i++) {
            int gap=cost[i]-best;
            if(gap>7624) continue;
            int mass=int(lround(1024*exp(-gap/1000.0)));
            total+=mass;
            for(int q=0;q<512;q++) yes[q]+=mass*votes[i*512+q];
        }
        long long high=-1;
        int idx=-1;
        for(int j=0;j<475;j++) {
            int q=order[j];
            if(q<0) continue;
            int len=31-__builtin_clz(unsigned(q+1));
            long long score=1LL*yes[q]*(total-yes[q])*factors[len];
            if(score>high) {high=score; idx=j;}
        }
        int q=order[idx],y=ask(q);
        order[idx]=-1;
        for(int i=0;i<1024;i++)
            if(votes[i*512+q]!=y) cost[i]+=weight[31-__builtin_clz(unsigned(q+1))];
    }
    return int(min_element(cost,cost+1024)-cost);
}
