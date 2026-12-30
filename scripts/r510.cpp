// Native R509 selector. Inputs are trusted little-endian research artifacts.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using X=array<int,8>;
struct Entry { uint32_t id; uint16_t rank[8]; };
#ifdef R516
using Real=float;
#else
using Real=double;
#endif
struct Model { Real a[9][32],w[32],b[32],c; };
static_assert(sizeof(Model)==353*sizeof(Real) && sizeof(Entry)==20);
struct Graph { X edges{}; };
Model m;
vector<Entry> table;
constexpr int sizes[]={2,6,16,64,4,12,32,128};
Real logs[8];
int pop(int x){return __builtin_popcount(unsigned(x));}
#ifdef R514
#include "levels_r514.hpp"
#endif
#ifdef R521
#include <xmmintrin.h>
#endif
double predict(const X& x,int k){
#ifdef R521
    static_assert(sizeof(Real)==sizeof(float));
    __m128 h[8]{};
    for(int i=0;i<9;i++){
        auto v=_mm_set1_ps(i==8?logs[k]:float(x[i]));
        for(int j=0;j<8;j++)
            h[j]=_mm_add_ps(h[j],_mm_mul_ps(v,_mm_loadu_ps(m.a[i]+4*j)));
    }
    Real y=m.c;
    for(int j=0;j<8;j++){
        auto a=_mm_max_ps(_mm_setzero_ps(),_mm_add_ps(h[j],_mm_loadu_ps(m.b+4*j)));
        float terms[4];
        _mm_storeu_ps(terms,_mm_mul_ps(a,_mm_loadu_ps(m.w+4*j)));
        for(float term:terms) y+=term;
    }
    return floor(y*1e10+.5);
#else
    Real y=m.c;
    for(int j=0;j<32;j++){
        Real h=0;
        for(int i=0;i<8;i++) h+=m.a[i][j]*x[i];
        h+=m.a[8][j]*logs[k];
        y+=max(Real(0),h+m.b[j])*m.w[j];
    }
    return floor(y*1e10+.5);
#endif
}
#ifdef R529
#include "graph_r529.hpp"
#endif
#ifdef R530
int choose(const Graph& g,int k,int arm,X* saved=nullptr){
#else
int choose(const Graph& g,int k,int arm){
#endif
    X out=g.edges,in{},s{};
#ifdef R529
    close_rows(out);
#ifdef R530
    if(saved) *saved=out;
#endif
    in=transpose_rows(out);
#else
    for(int i=0;i<8;i++) for(int j=0;j<8;j++)
        if(out[j]>>i&1) out[j]|=out[i];
    for(int i=0;i<8;i++) for(int j=0;j<8;j++)
        if(out[i]>>j&1) in[j]|=1<<i;
#endif
    for(int i=0;i<8;i++) s[i]=pop(in[i])-pop(out[i]);
    int idx=-1,n=0;
    double best=-1e100;
    for(int i=0;i<8;i++) for(int j=i+1;j<8;j++){
        if((g.edges[i]>>j|g.edges[j]>>i)&1) continue;
        int gap=abs(s[i]-s[j]),related=(out[i]>>j|out[j]>>i)&1;
        double score;
        if(arm==2){
            score=-gap;
            if(sizes[k]<=8) score-=32*(max(s[i],s[j])+16*related);
        }else{
            X x={gap,related,pop(in[i]|in[j]),pop(in[i]&in[j]),abs(pop(in[i])-pop(in[j])),
                 pop(out[i]|out[j]),pop(out[i]&out[j]),abs(pop(out[i])-pop(out[j]))};
            if(arm==0) score=predict(x,k);
#ifdef R514
            else if(arm==3) score=lookup_level(x,k);
#endif
            else{
                uint32_t key=0;
                for(int v:x) key=16*key+v;
                auto it=lower_bound(table.begin(),table.end(),key,
                                    [](const Entry& e,uint32_t id){return e.id<id;});
                assert(it!=table.end() && it->id==key);
                score=it->rank[k];
            }
        }
        if(score>best){best=score;idx=n;}
        n++;
    }
    assert(n==14);
    return idx;
}
#ifndef R517
int main(int argc,char** argv){
    assert(argc==4);
    int arm=stoi(argv[1]),seed=stoi(argv[3]);
    for(int i=0;i<8;i++) logs[i]=log2(sizes[i]);
    ifstream f(argv[2],ios::binary|ios::ate);
    if(arm==1){
        assert(f.tellg()>0 && long(f.tellg())%20==0);
        table.resize(long(f.tellg())/20);
        f.seekg(0);f.read(reinterpret_cast<char*>(table.data()),table.size()*20);
    }else if(arm==0){
        f.seekg(0);f.read(reinterpret_cast<char*>(&m),sizeof(m));assert(f);
    }
#ifdef R514
    if(arm==3){
        assert(f && f.tellg()>0);
        payload.resize(f.tellg());
        f.seekg(0);f.read(reinterpret_cast<char*>(payload.data()),payload.size());
        assert(f && payload.capacity()==payload.size());
        if(seed==0){
            X x;
            while(cin>>x[0]){
                for(int j=1;j<8;j++) cin>>x[j];
                for(int k=0;k<8;k++) cout<<lookup_level(x,k)<<' ';
                cout<<'\n';
            }
            return 0;
        }
    }
#endif
    if(seed==0){
        X x;
        while(cin>>x[0]){
            for(int j=1;j<8;j++) cin>>x[j];
            for(int k=0;k<8;k++) cout<<int64_t(predict(x,k))<<' ';
            cout<<'\n';
        }
        return 0;
    }
    vector<Graph> tasks(512);
    for(auto& g:tasks){
        for(auto& v:g.edges) cin>>v;
        for(int k=0;k<8;k++){
            int expected;
            cin>>expected;
            assert(cin && choose(g,k,arm)==expected);
        }
    }
    mt19937 rng(seed);
    shuffle(tasks.begin(),tasks.end(),rng);
    auto start=chrono::steady_clock::now();
    int check=0;
    for(int rep=0;rep<4;rep++) for(auto& g:tasks)
        for(int k=0;k<8;k++) check+=choose(g,k,arm);
    auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
    ifstream status("/proc/self/status");
    string key;
    int peak=0;
    while(status>>key){
        if(key=="VmHWM:"){status>>peak;break;}
        string rest;getline(status,rest);
    }
    assert(peak>0);
    cout<<ns<<" "<<peak<<" "<<check<<"\n";
}
#endif
