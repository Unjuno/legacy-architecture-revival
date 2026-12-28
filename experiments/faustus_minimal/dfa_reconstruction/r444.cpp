#ifdef R445_SAMPLE
#include <csignal>
static void checkpoint(){ std::raise(SIGSTOP); }
#else
static void checkpoint(){}
#endif
#define R444_LIBRARY
#include "r443.cpp"

long kib(string file,string field){
    ifstream input("/proc/self/"+file);
    string line;
    while(getline(input,line))
        if(line.find(field+":")==0) return stol(line.substr(field.size()+1));
    return -1;
}

int main(int argc,char** argv){
    #ifdef R447_ROUTE
    #ifdef R461_PREFIX
    assert(argc==6);
    #else
    assert(argc==5);
    #endif
    bool hybrid=argv[1][0]=='H', clamp=argv[1][0]=='C';
    #else
    assert(argc==4);
    constexpr bool hybrid=false, clamp=false;
    #endif
    char a=argv[1][0];
    auto start=Clock::now();
    if(a=='p'||a=='t'){
        if(a=='p') save(argv[2],pack443());
        else save(argv[2],load(argv[3]));
        cerr<<elapsed(start)<<" "<<kib("status","VmHWM")<<"\n";
        return 0;
    }
    assert(hybrid||clamp||a=='P'||a=='T'||a=='A');
    constexpr int n=250;
    #ifdef R461_PREFIX
    const int streams=stoi(argv[5]);
    assert(streams==1 || streams==2 || streams==4);
    #elif defined(R452_LONG)
    constexpr int streams=16;
    #elif defined(R446_RETAIN)
    constexpr int streams=4;
    #else
    constexpr int streams=1;
    #endif
    vector<Rates> grid(n);
    vector<Tape> tape(n);
    vector<Policy> out(n);
    vector<Trace> trace(n);
    vector<double> opt(n);
    vector<Node> tree;
    Buffer data;
    checkpoint();
    if(hybrid||clamp||a=='P') restore(argv[2],data,267754);
    if(hybrid||a=='T') restore(argv[hybrid?4:2],tree,stoi(argv[3]));
    auto setup=elapsed(start);
    checkpoint();
    long long ns=0;
    int bypass=0;
    const int blocks=320*streams;
    for(int block=0;block<blocks;block++){
        cin.read(reinterpret_cast<char*>(grid.data()),sizeof(Rates)*n);
        cin.read(reinterpret_cast<char*>(tape.data()),sizeof(Tape)*n);
        assert(cin);
        start=Clock::now();
        for(int i=0;i<n;i++){
            auto t=grid[i];
            if(a=='T'||(hybrid&&t[0]<=3)) build_rates(80,t,out[i],tree);
            else {
                auto k=quantize(t,'H');
                if(a=='A') opt[i]=oracle(t);
                if(clamp&&t[0]<=3)
                    k=Rates{3,t[1]<=4?2.:t[1]<=17?9.:26.,round(t[2]*2)/2};
                if(a=='A'||(!clamp&&t[0]<=3)||k[1]==10||k[1]==27){
                    ++bypass;
                    build_rates(80,k,out[i],{});
                }else{
                    int bin=k[1]==2?0:k[1]==9?1:2;
                    decode443(data,(int((k[0]-3)*2)*3+bin)*59+int((k[2]-1)*2),out[i]);
                }
            }
            trace[i]=execute424(out[i],tape[i]);
        }
        ns+=elapsed(start);
        emit_rows(out);
        emit_rows(trace);
        checkpoint();
        if(a=='A') emit_rows(opt);
    }
    auto rss=kib("smaps_rollup","Rss");
    auto priv=kib("smaps_rollup","Private_Dirty");
    start=Clock::now();
    Buffer().swap(data);
    vector<Node>().swap(tree);
    checkpoint();
    ns+=elapsed(start);
    cerr<<setup<<" "<<ns<<" "<<bypass<<" "<<rss<<" "<<priv<<" "<<kib("status","VmHWM")<<"\n";
}
