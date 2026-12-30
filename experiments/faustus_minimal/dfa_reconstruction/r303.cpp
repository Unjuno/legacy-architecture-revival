// Ordered streaming top-k over reachable BFS machines. No persistent endpoints.
#include "r225.cpp"
#include <chrono>
#include <iostream>
#include <fstream>

namespace stream303 {
using Tick = std::chrono::steady_clock;
using U = uint64_t;
template<int N> struct Search {
    static constexpr int M=1<<N;
    using Row=array<Byte,2*N+2>;
    array<Byte,2*N> t{};
    array<vector<Row>,41> bins;
    U labels[N]={}, graphs=0, languages=0;
    int *obs, nodes[511], count=0;
    explicit Search(int *x):obs(x) {
        for(int i=0;i<N;i++) for(int m=0;m<M;m++)
            if(m&(1<<i)) labels[i]|=U(1)<<m;
        bool used[511]={};
        for(int i=0;i<40;i++)
            for(int q=obs[2*i];q;q=(q-1)/2) used[q]=true;
        for(int q=1;q<511;q++) if(used[q]) nodes[count++]=q;
    }
    U minimal() const {
        U pairs[2][N][N];
        for(int i=0;i<N;i++) for(int j=0;j<N;j++)
            pairs[0][i][j]=labels[i]^labels[j];
        for(int k=0;k<N-2;k++) {
            auto &s=pairs[k%2], &d=pairs[1-k%2];
            for(int i=0;i<N;i++) for(int j=0;j<N;j++)
                d[i][j]=s[i][j]|s[t[2*i]][t[2*j]]|s[t[2*i+1]][t[2*j+1]];
        }
        U bits=~U(0);
        for(int i=0;i<N;i++) for(int j=0;j<i;j++) bits&=pairs[(N-2)%2][i][j];
        return bits;
    }
    void emit() {
        score(minimal());
    }
    template<int K=0> void score(U bits,const Byte* prefix=nullptr,int skip=0) {
        graphs++;
        languages+=__builtin_popcountll(bits);
        if(!bits) return;
        Byte end[511];
        if constexpr(K) copy_n(prefix,K,end);
        else end[0]=0;
        for(int k=skip;k<count;k++) {
            int q=nodes[k];
            end[q]=t[2*end[(q-1)/2]+(q-1)%2];
        }
        int delta[N]={},loss[M]={};
        for(int i=0;i<40;i++) {
            int y=obs[2*i+1];
            delta[end[obs[2*i]]]+=1-2*y;
            loss[0]+=y;
        }
        for(int m=1;m<M;m++) loss[m]=loss[m&(m-1)]+delta[__builtin_ctz(m)];
        for(;bits;bits&=bits-1) {
            int m=__builtin_ctzll(bits),k=loss[m];
            if(bins[k].size()==1024) continue;
            Row r;
            r[0]=k;
            copy(t.begin(),t.end(),r.begin()+1);
            r.back()=m;
            bins[k].push_back(r);
        }
    }
    void visit(int pos,int seen) {
        if(pos==2*N) { if(seen==N) emit(); return; }
        if(pos/2>=seen || seen+2*N-pos<N) return;
        for(int x=0;x<=min(seen,N-1);x++) {
            t[pos]=x;
            visit(pos+1,max(seen,x+1));
        }
    }
};
template<int N> void run(int *x,bool resident) {
    auto start=Tick::now();
    Search<N> s(x);
    if(resident) assert(transposed::build223(1)==84723248);
    auto ready=Tick::now();
    Byte out[1024*(2*N+2)];
    if(resident) {
        int stats[6]={};
        assert(transposed::decode225(3,0,x,out,stats)==1024);
    } else {
        s.visit(0,1);
        int n=0;
        for(auto &bin:s.bins) for(auto &r:bin) {
            if(n==1024) break;
            copy(r.begin(),r.end(),out+n++*r.size());
        }
        assert(n==1024);
    }
    auto finish=Tick::now();
    string line;
    long peak=0;
    ifstream status("/proc/self/status");
    while(getline(status,line)) if(sscanf(line.c_str(),"VmHWM: %ld",&peak)==1) break;
    assert(peak>0);
    using ns=std::chrono::nanoseconds;
    cerr<<chrono::duration_cast<ns>(ready-start).count()<<" "
        <<chrono::duration_cast<ns>(finish-ready).count()<<" "
        <<peak<<" "<<s.graphs<<" "<<s.languages<<"\n";
    cout.write(reinterpret_cast<char*>(out),sizeof(out));
}
}
#ifndef R303_LIBRARY
int main(int argc,char **argv) {
    int x[80];
    if(argc!=2) return 1;
    for(int i=0;i<80;i++) if(!(cin>>x[i]) || unsigned(x[i])>unsigned(i%2?1:510)) return 2;
    using stream303::run;
    switch(argv[1][0]) {
        case 'R':run<5>(x,true);break;
        case '4':run<4>(x,false);break;
        case '5':run<5>(x,false);break;
        case '6':run<6>(x,false);break;
        default:return 3;
    }
}
#endif
