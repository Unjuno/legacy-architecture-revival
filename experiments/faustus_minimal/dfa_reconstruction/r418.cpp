// Single-call construction benchmark. All paths emit a full R415 table.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using Wide=unsigned __int128;
using Slots=array<uint8_t,18>;
using Table=array<uint8_t,1024>;
using Clock=chrono::steady_clock;
struct Spec { int s,l,p; };
struct Net { double a[3][64],b[64][100],c[64],d[100]; };
Wide scale[11]={1};
int slot(int n,int e){return n==0?0:n==9?17:2*n-1+e;}
const Slots cap={10,9,9,8,8,7,7,6,6,5,5,4,4,3,3,2,2,1};

Slots exact(Spec t){
    Wide value[11][3]={};
    Slots out{};
    for(int n=9;n>=0;--n){
        Wide zero=1,one=0;
        for(int k=1;k<=10-n;++k){
            int rate=n+k<=8?t.s:t.l;
            one=one*(100-rate)+zero*rate;
            zero*=100-rate;
            Wide base=(10*k+t.p)*scale[10-n];
            for(int e=(n==9);e<=min(n,1);++e){
                Wide v=base+zero*value[n+k][e]+one*value[n+k][e+1];
                if(k==1 || v<value[n][e]){
                    value[n][e]=v;
                    out[slot(n,e)]=k;
                }
            }
        }
    }
    return out;
}

Slots predict(Spec t,const Net& net){
    double x[]={t.s/35.,t.l/35.,t.p/30.};
    double scores[100];
    copy_n(net.d,100,scores);
    for(int i=0;i<64;++i){
        double h=net.c[i];
        for(int j=0;j<3;++j) h+=x[j]*net.a[j][i];
        if(h>0) for(int j=0;j<100;++j) scores[j]+=h*net.b[i][j];
    }
    Slots out{};
    int offset=0;
    for(int i=0;i<18;++i){
        auto first=scores+offset;
        out[i]=1+(max_element(first,first+cap[i])-first);
        offset+=cap[i];
    }
    assert(offset==99);
    return out;
}

struct Result { Slots slots; Table table; };
__attribute__((noinline)) void construct(Spec t,int arm,const Net& net,vector<Slots>& cache,Result& out){
    assert(1<=t.s && t.s<=35 && 1<=t.l && t.l<=35 && t.p>=1 && t.p<=30);
    if(arm==0) out.slots=exact(t);
    else if(arm==1) out.slots=predict(t,net);
    else {
        auto& entry=cache[((t.s-1)*35+t.l-1)*30+t.p-1];
        if(!entry[0]) entry=exact(t);
        out.slots=entry;
    }
    for(int i=0;i<18;++i) assert(out.slots[i]>=1 && out.slots[i]<=cap[i]);
    out.table.fill(0);
    for(int n=0;n<10;++n){
        if(n<9) out.table[1<<n]=out.slots[slot(n,0)];
        for(int b=0;b<n;++b) out.table[(1<<n)+(1<<b)]=out.slots[slot(n,1)];
    }
}

long long elapsed(Clock::time_point start){
    return chrono::duration_cast<chrono::nanoseconds>(Clock::now()-start).count();
}
int main(){
    for(int i=1;i<=10;++i) scale[i]=scale[i-1]*100;
    array<Spec,384> tasks;
    for(auto& t:tasks) cin>>t.s>>t.l>>t.p;
    Net net;
    static_assert(sizeof(Net)==6756*sizeof(double));
    for(auto& r:net.a) for(auto& z:r) cin>>z;
    for(auto& r:net.b) for(auto& z:r) cin>>z;
    for(auto& z:net.c) cin>>z;
    for(auto& z:net.d) cin>>z;
    int seed;
    cin>>seed;
    assert(cin);
    mt19937 rng(seed);
    array<int,384> order;
    iota(order.begin(),order.end(),0);
    array<array<Result,4>,384> saved;
    for(int rep=0;rep<7;++rep){
        auto start=Clock::now();
        vector<Slots> cache(35*35*30);
        cout<<"setup "<<elapsed(start)<<"\n";
        shuffle(order.begin(),order.end(),rng);
        for(int i:order){
            array<int,3> arms={0,1,2};
            shuffle(arms.begin(),arms.end(),rng);
            array<long long,4> ns{};
            array<Result,4> output;
            for(int a:arms){
                auto tick=Clock::now();
                construct(tasks[i],a,net,cache,output[a]);
                ns[a]=elapsed(tick);
            }
            auto tick=Clock::now();
            construct(tasks[i],2,net,cache,output[3]);
            ns[3]=elapsed(tick);
            if(!rep) saved[i]=output;
            for(int a=0;a<4;++a){
                assert(saved[i][a].table==output[a].table);
                if(a>=2) assert(output[a].table==output[0].table);
            }
            cout<<i;
            for(int a:arms) cout<<" "<<a;
            for(auto v:ns) cout<<" "<<v;
            cout<<"\n";
        }
    }
    for(auto& r:saved) for(int a=0;a<2;++a){
        for(auto x:r[a].slots) cout<<int(x)<<" ";
        for(auto x:r[a].table) cout<<char('A'+x);
        cout<<"\n";
    }
}
