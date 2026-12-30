// Width-specialized R519 block scoring and R520 byte control.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using Byte=unsigned char;
using Rule=array<Byte,8>;
#define R520
#include "nibbles_r519.hpp"

template<class T> struct Task {
    static constexpr int width=8*sizeof(T);
    array<Byte,width> rule;
    T x[2][8][64];
    Byte truth[2][8];
};
#ifdef R523
#include "mask_r523.hpp"
#endif
template<class T> struct Blocks {
    T table[2*sizeof(T)][16];
    explicit Blocks(const Task<T>& t){
        T toggle[8*sizeof(T)]{},base=0;
        int j=t.width;
        for(int b:t.rule){
            T bit=T(1)<<(--j);
            toggle[b>>1]=bit;
            if(!(b&1)) base|=bit;
        }
        for(int i=0;i<int(2*sizeof(T));i++){
            table[i][0]=i?0:base;
            for(unsigned m=1;m<16;m++)
                table[i][m]=table[i][m&(m-1)]^toggle[4*i+__builtin_ctz(m)];
        }
    }
    T score(T v) const {
        T y=0;
        for(int i=0;i<int(2*sizeof(T));i++) y^=table[i][v>>(4*i)&15];
        return y;
    }
};
template<class T> inline bool better(T x,T y,const Task<T>& task){
    for(int b:task.rule) if((x^y)>>(b>>1)&1)
        return ((x>>(b>>1))&1)==(b&1);
    return false;
}
template<int mode,class T>
__attribute__((noinline)) array<Byte,8> run(const Task<T>& task,int stress,int uses){
    array<Byte,8> result{};
#ifdef R523
    if constexpr(mode==4){
        for(int j=0;j<uses;j++) result[j]=filter(task,task.x[stress][j]);
    }else
#endif
    if constexpr(mode==3){
        Nibbles t(task.rule);
        VectorScores vec(t);
        for(int j=0;j<uses;j++){
            auto p=task.x[stress][j];
#ifdef R527
            result[j]=vec.winner_index(p,64);
#else
            Byte winner=vec.winner(p,64);
            result[j]=find(p,p+64,winner)-p;
#endif
        }
    }else if constexpr(mode==1){
        for(int j=0;j<uses;j++){
            auto p=task.x[stress][j];
            int top=0;
            for(int i=1;i<64;i++) if(better(p[i],p[top],task)) top=i;
            result[j]=top;
        }
    }else{
        struct Empty { explicit Empty(const Task<T>&){} };
        conditional_t<mode==2,Blocks<T>,Empty> block(task);
        for(int j=0;j<uses;j++){
            T best=0;
            for(int i=0;i<64;i++){
                T v=task.x[stress][j][i],score=0;
                if constexpr(mode==2) score=block.score(v);
                else for(int b:task.rule)
                    score=T((score<<1)|(((v>>(b>>1))&1)==(b&1)));
                if(score>best){best=score;result[j]=i;}
            }
        }
    }
    return result;
}
template<class T> void bench(istream& f,mt19937& rng,int seed){
    vector<Task<T>> tasks(128);
    for(auto& t:tasks){
        f.read(reinterpret_cast<char*>(t.rule.data()),t.width);
        f.read(reinterpret_cast<char*>(t.x),sizeof(t.x));
        f.read(reinterpret_cast<char*>(t.truth),sizeof(t.truth));
        assert(f);
    }
    using Fn=array<Byte,8>(*)(const Task<T>&,int,int);
    vector<Fn> methods={run<0,T>,run<1,T>,run<2,T>};
    if constexpr(sizeof(T)==1) methods.push_back(run<3,T>);
#ifdef R523
    methods.push_back(run<4,T>);
#endif
    vector<array<int,3>> jobs;
    for(int m=0;m<int(methods.size());m++) for(int s:{0,1}) for(int u:{1,8})
        jobs.push_back({m,s,u});
    shuffle(jobs.begin(),jobs.end(),rng);
    for(auto [m,s,u]:jobs){
        auto fn=methods[m];
        unsigned expected=0;
        for(auto& t:tasks){
            auto w=fn(t,s,u);
            for(int j=0;j<u;j++){
                assert(w[j]==t.truth[s][j]);
                expected+=w[j];
            }
        }
        unsigned sum=0;
        auto start=chrono::steady_clock::now();
        for(int rep=0;rep<4;rep++) for(auto& t:tasks){
            auto w=fn(t,s,u);
            for(int j=0;j<u;j++) sum+=w[j];
        }
        auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
        assert(sum==4*expected);
        cout<<seed<<' '<<sizeof(T)*8<<' '<<m<<' '<<s<<' '<<u<<' '<<ns<<' '<<sum<<'\n';
    }
}
int main(int argc,char** argv){
    assert(argc==3);
    int seed=stoi(argv[2]);
    mt19937 rng(seed);
    ifstream f(argv[1],ios::binary);
    bench<uint8_t>(f,rng,seed);
    bench<uint16_t>(f,rng,seed);
    bench<uint32_t>(f,rng,seed);
    bench<uint64_t>(f,rng,seed);
    assert(f.get()==EOF);
    ifstream status("/proc/self/status");
    string key;
    while(status>>key){
        if(key=="VmHWM:"){int peak;status>>peak;cerr<<peak<<"\n";return 0;}
        string line;getline(status,line);
    }
    return 1;
}
