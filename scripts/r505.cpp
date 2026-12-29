// Native replay of the frozen R504 acquisition and intervention.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
bool stable=false;
using Row=array<int,8>;
struct Graph { Row out{},in{}; };
struct Task {
    Graph g;
    array<pair<int,int>,14> pairs;
    Row rank,d;
    int picks[5],wins[5],groups[64][6],truth[64];
};
struct Model { double a[8][16],b[16],w[16],bias; } models[3];
int pop(int m){return __builtin_popcount(m);}
Graph close(Graph g){
    for(int k=0;k<8;k++) for(int i=0;i<8;i++)
        if(g.out[i]>>k&1) g.out[i]|=g.out[k];
    for(int i=0;i<8;i++) for(int j=0;j<8;j++)
        if(g.out[i]>>j&1) g.in[j]|=1<<i;
    return g;
}
Row balance(const Graph& g){
    Row s;
    for(int i=0;i<8;i++) s[i]=pop(g.in[i])-pop(g.out[i]);
    return s;
}
int dp(const Task& t){
    int f[256]={1},b[256]={},ways[8][8]={};
    b[255]=1;
    for(int mask=0;mask<255;mask++) if(f[mask])
        for(int i=0;i<8;i++) if(!(mask>>i&1) && !(t.g.in[i]&~mask))
            f[mask|1<<i]+=f[mask];
    for(int mask=254;mask>=0;mask--) if(f[mask])
        for(int i=0;i<8;i++) if(!(mask>>i&1) && !(t.g.in[i]&~mask)){
            int n=mask|1<<i;
            b[mask]+=b[n];
            for(int j=i+1;j<8;j++) if(!(n>>j&1)) ways[i][j]+=f[mask]*b[n];
        }
    int best=100000,idx=-1;
    for(int k=0;k<14;k++){
        auto [i,j]=t.pairs[k];
        int v=abs(2*ways[i][j]-b[0]);
        if(v<best){best=v;idx=k;}
    }
    return idx;
}
int choose(const Task& t,int arm){
    if(arm==0) return dp(t);
    auto g=close(t.g);
    auto s=balance(g);
    double best=1e20;
    int idx=-1;
    for(int k=0;k<14;k++){
        auto [i,j]=t.pairs[k];
        double v=abs(s[i]-s[j]);
        if(arm>=2){
            auto& net=models[arm-2];
            int x[8]={int(v),(g.out[i]>>j|g.out[j]>>i)&1};
            int h=2;
            for(auto r:{&g.in,&g.out}){
                int a=(*r)[i],b=(*r)[j];
                x[h++]=pop(a|b); x[h++]=pop(a&b); x[h++]=abs(pop(a)-pop(b));
            }
            v=net.bias;
            for(int l=0;l<16;l++){
                double z=0;
                for(int m=0;m<8;m++) z+=x[m]*net.a[m][l];
                v+=max(0.,z+net.b[l])*net.w[l];
            }
            if(stable) v=floor(v*1e10+0.5);
        }
        if(v<best){best=v;idx=k;}
    }
    return idx;
}
int serve(const Task& t,int idx){
    auto [i,j]=t.pairs[idx];
    if(t.rank[i]>t.rank[j]) swap(i,j);
    auto g=t.g;
    g.out[i]|=1<<j;
    auto s=balance(close(g));
    Row p={0,1,2,3,4,5,6,7};
    sort(p.begin(),p.end(),[&](int a,int b){return s[a]==s[b]?a<b:s[a]<s[b];});
    int wins=0;
    for(int k=0;k<64;k++){
        int top=-1,w=-1;
        for(int v:t.groups[k]){
            int score=0;
            for(int a:p) score=score*2+(((v>>a)&1)==(t.d[a]>0));
            if(score>top){top=score;w=v;}
        }
        wins+=w==t.truth[k];
    }
    return wins;
}
int main(int argc,char**){
    stable=argc==2;
    for(auto& m:models){
        for(auto& r:m.a) for(double& v:r) cin>>v;
        for(double& v:m.b) cin>>v;
        for(double& v:m.w) cin>>v;
        cin>>m.bias;
    }
    vector<Task> tasks(512);
    for(auto& t:tasks){
        for(int k=0;k<14;k++){
            int i,j; cin>>i>>j;
            t.g.out[i]|=1<<j;t.g.in[j]|=1<<i;
        }
        for(auto& [i,j]:t.pairs) cin>>i>>j;
        for(int& r:t.rank) cin>>r;
        for(int& d:t.d) cin>>d;
        for(int& a:t.picks) cin>>a;
        for(int& w:t.wins) cin>>w;
        for(auto& group:t.groups) for(int& v:group) cin>>v;
        for(int& y:t.truth) cin>>y;
        assert(cin);
        for(int a=0;a<5;a++){
            int k=choose(t,a);
            if(k!=t.picks[a] || serve(t,k)!=t.wins[a]) cerr<<(&t-tasks.data())<<" "<<a<<" "<<k<<" "<<t.picks[a]<<" "<<serve(t,k)<<" "<<t.wins[a]<<endl;
            assert(k==t.picks[a] && serve(t,k)==t.wins[a]);
        }
    }
    using Clock=chrono::steady_clock;
    for(int seed=50500;seed<=50521;seed++){
        mt19937 gen(seed);
        shuffle(tasks.begin(),tasks.end(),gen);
        array<int,6> jobs={0,1,2,3,4,5};
        shuffle(jobs.begin(),jobs.end(),gen);
        for(int job:jobs){
            int a=job%3;
            if(a==2) a+=(seed-50500+2)%3;
            auto start=Clock::now();
            int total=0;
            for(auto& t:tasks){
                int idx=choose(t,a);
                total+=job<3?idx:serve(t,idx);
            }
            auto ns=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-start).count();
            cout<<seed<<' '<<job<<' '<<a<<' '<<ns<<' '<<total<<'\n';
        }
    }
}
