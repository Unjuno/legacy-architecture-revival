// Independent scalar catalogue and exact cutoff test on sampled prefixes.
#include "r177_catalog.hpp"
extern "C" void init359() {
    Graph g;
    generate(g,0,1);
}
extern "C" int check359(int* trace,int* weight,Byte* bank) {
    using Key=pair<int,array<Byte,11>>;
    vector<Key> expected;
    for(int i=0;i<1024;i++) {
        array<Byte,11> t;
        copy_n(bank+12*i+1,11,t.begin());
        int cost=0;
        for(int j=0;j<36;j++) {
            int q=trace[2*j]+1,h=0;
            for(int k=30-__builtin_clz(unsigned(q));k>=0;k--) h=t[2*h+((q>>k)&1)];
            cost+=weight[j]*(((t[10]>>h)&1)!=trace[2*j+1]);
        }
        expected.push_back({cost,t});
    }
    sort(expected.begin(),expected.end());
    Key limit=expected.back();
    vector<Key> found;
    for(const auto& g:graphs) {
        int yes[5]={},no[5]={};
        for(int j=0;j<36;j++) {
            int h=g.endpoint[trace[2*j]];
            (trace[2*j+1]?yes:no)[h]+=weight[j];
        }
        for(int mask:g.masks) {
            int cost=0;
            for(int k=0;k<5;k++) cost+=(mask>>k)&1?no[k]:yes[k];
            if(cost>limit.first) continue;
            Key v{cost,{}};
            copy(g.t.begin(),g.t.end(),v.second.begin());
            v.second[10]=mask;
            if(v<=limit) found.push_back(v);
        }
    }
    sort(found.begin(),found.end());
    return found==expected;
}
