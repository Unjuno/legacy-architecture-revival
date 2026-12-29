#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
#include <sys/resource.h>
using namespace std;
using Byte=unsigned char;
using Rule=array<Byte,8>;
#include "survivors_r524.hpp"

struct Record {Rule rule; uint16_t answers;};
static_assert(sizeof(Record)==10);
struct Task {
#ifdef R539
    pair<const Record*,const Record*> view;
    uint16_t graph;
#else
    vector<Record> state;
#endif
    uint16_t oracle;
    Byte groups[8][64];
    bool ask(int q) const {return (oracle>>q)&1;}
};
struct Output {Byte question,winner;};
static_assert(sizeof(Output)==2);

struct Prefix {
    uint64_t preferred[8],live[9],last=0;
    int depth=0;
    explicit Prefix(const Byte* p,const Rule& first){
        live[0]=~uint64_t(0);
        auto v=_mm512_loadu_si512(p);
        for(int b:first){
            int i=b>>1;
            uint64_t bits=_mm512_test_epi8_mask(v,_mm512_set1_epi8(1<<i));
            preferred[i]=(b&1)?bits:~bits;
        }
    }
    int index(const Rule& rule){
        uint64_t word;
        memcpy(&word,rule.data(),8);
        int common=word==last?8:__builtin_ctzll(word^last)/8;
        last=word;
        depth=min(depth,common);
        uint64_t active=live[depth];
        while(depth<8 && (active&(active-1))){
            if(auto next=active&preferred[rule[depth]>>1]) active=next;
            live[++depth]=active;
        }
        return __builtin_ctzll(active);
    }
};

#ifdef R545
#include "score_r545.hpp"
#endif
struct Votes {
    __m256i sums[64];
    uint64_t seen=0;
    void add(int idx,unsigned answers){
        // Lanes 0..13 count forward answers. Lane 14 counts all orders.
        auto v=_mm256_maskz_set1_epi16(answers|16384,1);
        if(seen>>idx&1) v=_mm256_add_epi16(v,sums[idx]);
        sums[idx]=v;
        seen|=uint64_t(1)<<idx;
    }
    Output decide(const Task& t,const Byte* p) const {
        if(!(seen&(seen-1))) return {0,p[__builtin_ctzll(seen)]};
        alignas(32) uint16_t yes[16]{},no[16]{};
        int a[16]{},b[16]{};
#ifdef R545
        auto counts=_mm256_setzero_si256();
#endif
        for(uint64_t s=seen;s;s&=s-1){
            int j=__builtin_ctzll(s);
#ifdef R545
            counts=_mm256_add_epi16(counts,sums[j]);
#endif
            alignas(32) uint16_t row[16];
            _mm256_store_si256(reinterpret_cast<__m256i*>(row),sums[j]);
            for(int k=0;k<=14;k++){
                if(row[k]>yes[k]){yes[k]=row[k];a[k]=j;}
                int reverse=row[14]-row[k];
                if(reverse>no[k]){no[k]=reverse;b[k]=j;}
            }
        }
#ifdef R545
        uint16_t totals[16];
        _mm256_storeu_si256(reinterpret_cast<__m256i*>(totals),counts);
        int n=totals[14],q=-1;
        float top=learned_score(n,0,0,yes[14]);
        for(int k=0;k<14;k++){
            float value=learned_score(n,totals[k],yes[k],no[k]);
            if(value>top){top=value;q=k;}
        }
#else
        int top=yes[14],q=-1;
        for(int k=0;k<14;k++) if(yes[k]+no[k]>top){
            top=yes[k]+no[k];q=k;
        }
#endif
        int idx=q<0?a[14]:(t.ask(q)?a[q]:b[q]);
        return {Byte(q+1),p[idx]};
    }
};

__attribute__((noinline)) Output serve(const Task& t,const Byte* p){
#ifdef R548
    if(t.view.first==t.view.second) return {255,0};
#endif
    Votes votes;
#ifdef SHARED
    Prefix prefix(p,t.state.front().rule);
#endif
#ifdef R539
    for(auto ptr=t.view.first;ptr!=t.view.second;++ptr){
        const Record& r=*ptr;
#else
    for(const auto& r:t.state){
#endif
#ifdef SHARED
        int idx=prefix.index(r.rule);
#else
        int idx=chunk_index(r.rule,p,64);
#endif
        votes.add(idx,r.answers);
    }
    return votes.decide(t,p);
}

#ifndef R539
int main(int argc,char** argv){
    assert(argc==3);
    ifstream in(argv[1],ios::binary);
    vector<Task> tasks(4096);
    for(auto& t:tasks){
        uint16_t n;
        in.read(reinterpret_cast<char*>(&n),2);
        assert(in && n>0 && n<=648);
        in.read(reinterpret_cast<char*>(&t.oracle),2);
        t.state.resize(n);
        in.read(reinterpret_cast<char*>(t.state.data()),n*sizeof(Record));
        in.read(reinterpret_cast<char*>(t.groups),sizeof(t.groups));
        assert(in);
        for(auto& r:t.state){
            int used=0;
            for(int b:r.rule){
                assert(b<16);
                used|=1<<(b>>1);
            }
            assert(used==255 && r.answers<16384);
        }
        for(auto& p:t.groups){
            auto out=serve(t,p);
            cout.write(reinterpret_cast<char*>(&out),2);
        }
    }
    assert(in.get()==EOF);
    cout.flush();
    mt19937 rng(stoi(argv[2]));
    shuffle(tasks.begin(),tasks.end(),rng);
    uint64_t sum=0;
    auto start=chrono::steady_clock::now();
    for(int rep=0;rep<4;rep++) for(auto& t:tasks) for(auto& p:t.groups){
        auto out=serve(t,p);
        sum+=256*out.question+out.winner;
    }
    auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
    ifstream status("/proc/self/status");
    string key,tail;
    int peak=0;
    while(status>>key){
        if(key=="VmHWM:"){status>>peak;break;}
        getline(status,tail);
    }
    assert(peak>0);
    cerr<<ns<<" "<<peak<<" "<<sum<<"\n";
}
#endif
