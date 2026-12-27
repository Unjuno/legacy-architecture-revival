#define R305_LIBRARY
#include "r305.cpp"

namespace {
vector<Entry> cache307;
vector<array<Byte,31>> prefix307;
}
extern "C" int init307() {
    int dummy[80]={};
    cache307.reserve(160675);
    Builder(dummy).collect(cache307);
    prefix307.resize(cache307.size());
    for(size_t i=0;i<cache307.size();i++) {
        auto &p=prefix307[i];
        p[0]=0;
        for(int q=1;q<31;q++)
            p[q]=cache307[i].edges[2*p[(q-1)/2]+(q-1)%2];
    }
    return cache307.size()==160675;
}

extern "C" int scan307(int* x, Byte* out) {
    for(int i=0;i<80;i++) if(unsigned(x[i])>unsigned(i%2?1:510)) return -1;
    stream303::Search<5> s(x);
    int skip=0;
    while(skip<s.count && s.nodes[skip]<31) ++skip;
    for(size_t i=0;i<cache307.size();i++) {
        s.t=cache307[i].edges;
        s.score<31>(cache307[i].mask,prefix307[i].data(),skip);
    }
    int n=0;
    for(auto &bin:s.bins) for(auto &r:bin) {
        if(n==1024) return n;
        copy(r.begin(),r.end(),out+n++*r.size());
    }
    return n;
}
