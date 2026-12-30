#define R305_LIBRARY
#include "r305.cpp"

template<int K> int run_prefix() {
    int x[12][80];
    for(auto &trace:x) for(int i=0;i<80;i++)
        if(!(cin>>trace[i]) || unsigned(trace[i])>unsigned(i%2?1:510)) return 2;
    Byte out[12][1024*12];
    using stream303::Tick;
    Tick::time_point ticks[14];
    ticks[0]=Tick::now();
    vector<Entry> cache;
    cache.reserve(160675);
    Builder(x[0]).collect(cache);
    if(cache.size()!=160675) return 7;
    vector<array<Byte,K>> prefix;
    if constexpr(K) {
        prefix.resize(cache.size());
        for(size_t i=0;i<cache.size();i++) {
            auto &p=prefix[i];
            p[0]=0;
            for(int q=1;q<K;q++)
                p[q]=cache[i].edges[2*p[(q-1)/2]+(q-1)%2];
        }
    }
    ticks[1]=Tick::now();
    for(int j=0;j<12;j++) {
        stream303::Search<5> s(x[j]);
        int skip=0;
        while(skip<s.count && s.nodes[skip]<K) ++skip;
        for(size_t i=0;i<cache.size();i++) {
            s.t=cache[i].edges;
            if constexpr(K) s.score<K>(cache[i].mask,prefix[i].data(),skip);
            else s.score(cache[i].mask);
        }
        int n=0;
        for(auto &bin:s.bins) for(auto &r:bin) {
            if(n==1024) break;
            copy(r.begin(),r.end(),out[j]+n++*r.size());
        }
        if(n!=1024 || s.graphs!=160675 || s.languages!=3705306) return 5;
        ticks[2+j]=Tick::now();
    }
    string line;
    long peak=0;
    ifstream status("/proc/self/status");
    while(getline(status,line)) if(sscanf(line.c_str(),"VmHWM: %ld",&peak)==1) break;
    if(peak<=0) return 6;
    cerr<<peak;
    for(int i=0;i<13;i++)
        cerr<<" "<<chrono::duration_cast<chrono::nanoseconds>(ticks[i+1]-ticks[i]).count();
    cerr<<"\n";
    cout.write(reinterpret_cast<char*>(out),sizeof(out));
    return 0;
}

int main(int argc,char **argv) {
    if(argc!=2) return 1;
    if(string(argv[1])=="C") return run_prefix<0>();
    if(string(argv[1])=="P") return run_prefix<31>();
    if(string(argv[1])=="Q") return run_prefix<127>();
    return 1;
}
