#include "r375.cpp"
#define R367_LIBRARY
#include "r367.cpp"

using Clock381=chrono::steady_clock;
static int64_t elapsed(Clock381::time_point start) {
    return chrono::duration_cast<chrono::nanoseconds>(Clock381::now()-start).count();
}
template<class T> void read381(T& v) {
    cin.read(reinterpret_cast<char*>(&v),sizeof v);
    assert(cin);
}
template<class T> void write381(const T& v) {
    cout.write(reinterpret_cast<const char*>(&v),sizeof v);
}
static int peak381() {
    ifstream f("/proc/self/status");
    string line;
    while(getline(f,line)) if(line.find("VmHWM:")==0) return stoi(line.substr(6));
    abort();
}
static size_t build381(int* fixed) {
    using namespace transposed;
    vector<Byte> keep(topology_count);
    cin.read(reinterpret_cast<char*>(keep.data()),keep.size());
    assert(cin);
    size_t n=count(keep.begin(),keep.end(),1);
    for(int q=0;q<511;q++) Partial::direct_col[q]=q<31?q:-1;
    for(int k=0;k<Partial::cached;k++) Partial::direct_col[fixed[k]]=111+k;
    items.reserve(n);
    endpoints.resize(((n+width-1)/width)*Partial::columns*width);
    size_t ordinal=0;
    array<Byte,10> t{};
    collect314(t,0,1,fixed,keep.data(),&ordinal);
    assert(ordinal==topology_count && items.size()==n);
    return endpoints.capacity()+sizeof(Item)*items.capacity()+sizeof(Partial::direct_col);
}
static Byte target381[11],noise381[48];
static int trace381[96],at381;
static int answer381(int n,const int* ids,int* out) {
    for(int i=0;i<n;i++) {
        int q=ids[i]+1,h=0;
        assert(at381<48 && q>=1 && q<=511);
        for(int b=30-__builtin_clz(unsigned(q));b>=0;b--)
            h=target381[2*h+((q>>b)&1)];
        out[i]=((target381[10]>>h)&1)^((noise381[at381]>>(q>=128))&1);
        trace381[2*at381]=ids[i];
        trace381[2*at381+1]=out[i];
        ++at381;
    }
    return 0;
}
#ifdef R383
#include "incumbent383.hpp"
#ifdef R392
static_assert(sizeof(Search::Slot)==16 && sizeof(Search::Pending)==12);
static __attribute__((noinline)) void compact392(Search& s) {
    Search::Slot scratch[128]={};
    s.slots=scratch;
    s.visit(0,1);
    s.slots=nullptr;
}
static __attribute__((noinline)) void dense392(Search& s) {
    Search::Pending scratch[5*512]={};
    s.pending=scratch;
    s.visit(0,1);
    s.pending=nullptr;
}
#endif
int main(int argc,char** argv) {
#ifdef R387
    assert(argc==2 || argc==3);
#else
    assert(argc==2);
#endif
    char mode=argv[1][0];
#if defined(R384) || defined(R389)
    assert(mode=='S' || mode=='H' || mode=='B');
#else
    assert(mode=='U' || mode=='F' || mode=='B');
#endif
#else
int main() {
#endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int panel[24];
    read381(panel);
    auto tick=Clock381::now();
#ifdef R387
    Head387 head;
    if(mode=='H') { assert(argc==3); head.load(argv[2]); }
#endif
    int64_t bytes=build381(panel);
    write381(bytes);
    write381(elapsed(tick));
    for(int task=0;task<128;task++) {
        int prefix[36],answers[36],order[475],w[9],factor[9],stats[6]={};
        Byte bank[12288],words[128][70],labels[128];
        read381(target381); read381(noise381); read381(prefix); read381(order);
        read381(w); read381(factor); read381(words);
        tick=Clock381::now();
        at381=0;
        answer381(36,prefix,answers);
#ifdef R395
        using namespace transposed;
        if(mode=='H') {
            assert((scan222<true,true,false,36,Partial,false,true,false,false,1>(trace381,bank,stats)==1024));
        } else
#elif defined(R394)
        using namespace transposed;
        if(mode=='H') {
            assert((scan222<true,true,false,36,Partial,false,true,false,false,2>(trace381,bank,stats)==1024));
        } else if(mode=='S') {
            assert((scan222<true,true,false,36,Partial,false,true,false,false,1>(trace381,bank,stats)==1024));
        } else
#endif
        assert(decode364(36,trace381,bank,stats)==1024);
        auto retrieval=elapsed(tick);
#ifdef R384
#if defined(R387)
        if(mode!='B') {
            int predictions[511],count387;
            if(mode=='H') head.predict(trace381,predictions);
            assert((acquire_batch<6,false,true,false,true,1024,1024,64,true>(bank,order,nullptr,factor,trace381,w,&count387,answer381,mode=='H'?predictions:nullptr)==0));
        } else
#elif defined(R386)
        int count386;
        if(mode=='H') {
            assert((acquire_batch<6,false,true,false,true,1024,1024,128>(bank,order,nullptr,factor,trace381,w,&count386,answer381)==0));
        } else if(mode=='S') {
            assert((acquire_batch<6,false,true,false,true,1024,128>(bank,order,nullptr,factor,trace381,w,&count386,answer381)==0));
        } else
#elif defined(R385)
        int count385;
        if(mode=='H') {
            assert((acquire_batch<6,false,true,false,true,1024,128>(bank,order,nullptr,factor,trace381,w,&count385,answer381)==0));
        } else if(mode=='S') {
            assert((acquire_batch<6,false,true,false,true,128>(bank,order,nullptr,factor,trace381,w,&count385,answer381)==0));
        } else
#else
        int count384;
        if(mode=='S') {
            assert((acquire_batch<6,false,true,false,true,64>(bank,order,nullptr,factor,trace381,w,&count384,answer381)==0));
        } else if(mode=='H') {
            assert((acquire_batch<6,false,true,false,true,128>(bank,order,nullptr,factor,trace381,w,&count384,answer381)==0));
        } else
#endif
#endif
#ifdef R395
        if(mode!='B') {
            int count395;
            assert((acquire_batch<6,false,true,false,true,1024,1024,0,false,2>(bank,order,nullptr,factor,trace381,w,&count395,answer381)==0));
        } else
#elif defined(R393)
        int count393;
#ifdef R394
        {
#else
        if(mode=='H') {
#endif
            assert((acquire_batch<6,false,true,false,true,1024,1024,0,false,2>(bank,order,nullptr,factor,trace381,w,&count393,answer381)==0));
        }
#ifndef R394
        else if(mode=='S') {
            assert((acquire_batch<6,false,true,false,true,1024,1024,0,false,1>(bank,order,nullptr,factor,trace381,w,&count393,answer381)==0));
        } else
#endif
#endif
#if !defined(R394) || defined(R395)
        assert(rounds375(1,bank,order,answer381,factor,trace381,w)==0 && at381==48);
#endif
        assert(at381==48);
        auto acquisition=elapsed(tick);
        Search s;
        for(int i=0;i<48;i++) {
            s.q[i]=trace381[2*i]+1;
            s.y[i]=trace381[2*i+1];
            s.w[i]=w[31-__builtin_clz(unsigned(s.q[i]))];
        }
#ifdef R383
        int idx=-1,upper=-1,scored=0;
        if(mode!='U') {
            idx=mode=='F' ? 0 : select348(bank,trace381,w,&scored);
            assert(idx>=0 && idx<1024);
            upper=cost383(s,bank+12*idx);
            if(upper<0) return 2;
            // Preserve ties until DFS encounters its own first optimum.
            s.best=upper+1;
        }
        auto seeded=elapsed(tick);
#endif
#ifdef R389
#ifdef R390
        int bound=-1;
#if defined(R393) && !defined(R395)
        {
#elif defined(R391) && !defined(R392)
        if(mode!='S') {
#else
        if(mode!='B') {
#endif
            int d=bank[12*1023];
            assert(d<=36);
            bound=d*(*min_element(w,w+9));
#ifndef R391
            if(mode=='H')
#endif
            {
                int weights[36];
                copy_n(s.w,36,weights);
                sort(weights,weights+36);
                bound=0;
                for(int i=0;i<d;i++) bound+=weights[i];
            }
        }
        if(bound>upper) {
#else
        if(mode!='B') {
#endif
            const Byte* chosen=bank+12*idx+1;
#ifndef R390
            if(mode=='S')
#endif
            {
                int floor=*min_element(w,w+9);
                for(int i=idx+1;i<1024 && bank[12*i]*floor<=upper;i++) {
                    const Byte* t=bank+12*i+1;
                    if(lexicographical_compare(t,t+11,chosen,chosen+11)
                       && cost383(s,t-1)==upper) chosen=t;
                }
            }
            copy_n(chosen,11,s.winner.begin());
            s.best=upper;
        } else
#endif
#ifdef R395
        if(mode=='B') s.visit(0,1);
        else compact392(s);
#elif defined(R393)
        compact392(s);
#elif defined(R392)
        if(mode=='H') compact392(s);
        else if(mode=='S') dense392(s);
        else
#elif defined(R391)
        if(mode=='H') {
            Search::Pending scratch[5*512]={};
            s.pending=scratch;
            s.visit(0,1);
            s.pending=nullptr;
        } else
#endif
#ifndef R393
        s.visit(0,1);
#endif
        auto built=elapsed(tick);
        for(int i=0;i<128;i++) {
            int h=0;
            for(Byte x:words[i]) h=s.winner[2*h+x];
            labels[i]=(s.winner[10]>>h)&1;
        }
        auto total=elapsed(tick);
        write381(retrieval); write381(acquisition); write381(built); write381(total);
#ifdef R383
        write381(seeded); write381(idx); write381(upper); write381(scored);
        write381(s.visited); write381(s.leaves);
#endif
        write381(trace381); write381(bank); write381(s.winner); write381(s.best); write381(labels);
    }
    write381(peak381());
}
