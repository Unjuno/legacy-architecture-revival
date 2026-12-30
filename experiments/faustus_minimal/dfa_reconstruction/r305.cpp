#define R303_LIBRARY
#include "r303.cpp"

struct Entry { array<Byte,10> edges; uint32_t mask; };
struct Builder : stream303::Search<5> {
    using Search::Search;
    void collect(vector<Entry>& cache,int pos=0,int seen=1) {
        if(pos==10) {
            if(seen==5) cache.push_back({t,uint32_t(minimal())});
            return;
        }
        if(pos/2>=seen || seen+10-pos<5) return;
        for(int x=0;x<=min(seen,4);x++) {
            t[pos]=x;
            collect(cache,pos+1,max(seen,x+1));
        }
    }
};

#ifndef R305_LIBRARY
int main(int argc,char **argv) {
    if(argc!=2 || (string(argv[1])!="C" && string(argv[1])!="S" && string(argv[1])!="R")) return 1;
    bool resident=argv[1][0]=='R';
    int x[12][80];
    for(auto &trace:x) for(int i=0;i<80;i++)
        if(!(cin>>trace[i]) || unsigned(trace[i])>unsigned(i%2?1:510)) return 2;
    Byte out[12][1024*12];
    using stream303::Tick;
    Tick::time_point ticks[14];
    ticks[0]=Tick::now();
    vector<Entry> cache;
    if(argv[1][0]=='C') {
        cache.reserve(160675);
        Builder(x[0]).collect(cache);
        if(cache.size()!=160675) return 7;
    }
    if(resident && transposed::build223(1)!=84723248) return 3;
    ticks[1]=Tick::now();
    for(int j=0;j<12;j++) {
        if(resident) {
            int stats[6]={};
            if(transposed::decode225(3,0,x[j],out[j],stats)!=1024) return 4;
        } else {
            stream303::Search<5> s(x[j]);
            if(cache.empty()) s.visit(0,1);
            else for(const auto &e:cache) {
                s.t=e.edges;
                s.score(e.mask);
            }
            int n=0;
            for(auto &bin:s.bins) for(auto &r:bin) {
                if(n==1024) break;
                copy(r.begin(),r.end(),out[j]+n++*r.size());
            }
            if(n!=1024 || s.graphs!=160675 || s.languages!=3705306) return 5;
        }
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
}
#endif
