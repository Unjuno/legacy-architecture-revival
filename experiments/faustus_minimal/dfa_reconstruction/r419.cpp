#ifndef R419_INCLUDED
#define R419_INCLUDED
// Both builders emit the same count-indexed schedule, without heap expansion.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using Spec=array<int,3>;
using Policy=array<unsigned char,158>;
struct Node {int col,left,right; double cut; Policy leaf;};
int slot(int n,int e,int N){return !n?0:n==N-1?2*N-3:2*n-1+e;}

template<class Rates>
__attribute__((noinline)) void build_rates(int N,Rates t,Policy& out,const vector<Node>& tree){
    assert(t[0]>0 && t[0]<=35 && t[1]>0 && t[1]<=35 && t[2]>0 && t[2]<=30);
    if(tree.empty()){
        double v[81][3]={};
        double p[]={t[0]*.01,t[1]*.01};
        for(int n=N-1;n>=0;--n){
            double zero=1,one=0;
            for(int k=1;k<=N-n;++k){
                double rate=p[n+k>4*N/5];
                one=one*(1-rate)+zero*rate;
                zero*=1-rate;
                for(int e=(n==N-1);e<=min(1,n);++e){
                    double cost=k+.1*t[2]+zero*v[n+k][e]+one*v[n+k][e+1];
                    if(k==1 || cost<v[n][e]){
                        v[n][e]=cost;
                        out[slot(n,e,N)]=k;
                    }
                }
            }
        }
    }else{
        int i=0;
        while(tree[i].col>=0){
            const auto& u=tree[i];
            i=t[u.col]<=u.cut?u.left:u.right;
        }
        copy_n(tree[i].leaf.begin(),2*N-2,out.begin());
    }
    for(int n=0;n<N;++n) for(int e=(n==N-1);e<=min(1,n);++e){
        int k=out[slot(n,e,N)];
        assert(1<=k && k<=N-n);
    }
}
inline void build(int N,Spec t,Policy& out,const vector<Node>& tree){
    build_rates(N,t,out,tree);
}
long long elapsed(Clock::time_point t){
    return chrono::duration_cast<chrono::nanoseconds>(Clock::now()-t).count();
}
void emit(int N,const Policy& out){
    for(int j=0;j<2*N-2;++j) cout<<int(out[j])<<" ";
    cout<<"\n";
}
#ifndef R420_LIBRARY
int main(){
    int N,size,seed;
    cin>>N>>size>>seed;
    assert(N==10||N==20||N==40||N==80);
    vector<Spec> specs(size);
    for(auto& t:specs) cin>>t[0]>>t[1]>>t[2];
    assert(cin);
    const vector<Node> empty;
    if(seed==0){
        vector<Policy> y(size);
        auto start=Clock::now();
        for(int i=0;i<size;++i) build(N,specs[i],y[i],empty);
        cout<<elapsed(start)<<"\n";
        for(auto& p:y) emit(N,p);
        return 0;
    }
    int count;
    cin>>count;
    assert(count>0 && count<=4095);
    vector<Node> tree(count);
    for(int i=0;i<count;++i){
        auto& u=tree[i];
        cin>>u.col>>u.left>>u.right>>u.cut;
        if(u.col<0){
            for(int j=0;j<2*N-2;++j){
                int k; cin>>k; assert(k>=1 && k<=N); u.leaf[j]=k;
            }
        }else assert(u.col<3 && u.left>i && u.right>i && u.left<count && u.right<count);
    }
    assert(cin);
    cout<<sizeof(Node)*count<<"\n";
    vector<array<Policy,2>> saved(size);
    vector<int> order(size);
    iota(order.begin(),order.end(),0);
    mt19937 rng(seed);
    for(int rep=0;rep<7;++rep){
        shuffle(order.begin(),order.end(),rng);
        for(int i:order){
            int first=rng()%2;
            long long ns[2];
            for(int j=0;j<2;++j){
                int a=first^j;
                Policy out;
                auto start=Clock::now();
                build(N,specs[i],out,a?tree:empty);
                ns[a]=elapsed(start);
                if(!rep) copy_n(out.begin(),2*N-2,saved[i][a].begin());
                else assert(equal(out.begin(),out.begin()+2*N-2,saved[i][a].begin()));
            }
            cout<<i<<" "<<first<<" "<<ns[0]<<" "<<ns[1]<<"\n";
        }
    }
    for(auto& pair:saved) for(auto& p:pair) emit(N,p);
}
#endif
#endif
