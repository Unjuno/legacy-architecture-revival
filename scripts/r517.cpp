// Full clean acquisition, with the R510/R515/R516 question module.
#define R514
#define R515
#define R517
#include "r510.cpp"
using Byte=unsigned char;
using Rule=array<Byte,8>;
#ifdef R519
#include "nibbles_r519.hpp"
#endif
#ifdef R524
#include "survivors_r524.hpp"
#endif
struct Task {
    X rank,sign;
#ifdef R518
    Rule recorded;
#endif
    array<pair<int,int>,14> pairs;
    array<vector<Byte>,8> groups;
    int ask(int i,int j) const {
        return j<0?sign[i]:(rank[i]<rank[j]?1:-1);
    }
};
struct Output {
    Rule rule;
    Byte question;
    array<Byte,8> winners{};
};
static_assert(sizeof(Output)==17);

Output acquire_rule(const Task& t,int k,int arm){
    X sign;
    Graph g{};
    for(int i=0;i<8;i++) sign[i]=t.ask(i,-1);
    auto reveal=[&](int i,int j){
        if(t.ask(i,j)<0) swap(i,j);
        g.edges[i]|=1<<j;
    };
    for(auto [i,j]:t.pairs) reveal(i,j);
    Output out{};
#ifdef R530
#if !defined(R529) || defined(R518)
#error R530 requires R529 and live question selection
#endif
    X a;
    out.question=choose(g,k,arm,&a);
#else
#ifdef R518
    if(arm==4) out.question=t.recorded[k];
    else
#endif
        out.question=choose(g,k,arm);
#endif
    int q=out.question;
    for(int i=0;i<8 && q>=0;i++) for(int j=i+1;j<8;j++){
        if((g.edges[i]>>j|g.edges[j]>>i)&1) continue;
        if(q--==0){
#ifdef R530
            if(t.ask(i,j)>0) insert_edge(a,i,j);
            else insert_edge(a,j,i);
#else
            reveal(i,j);
#endif
            break;
        }
    }
    assert(q==-1);
#ifndef R530
    auto& a=g.edges;
#ifdef R529
    close_rows(a);
#else
    for(int i=0;i<8;i++) for(int j=0;j<8;j++) if(a[j]>>i&1) a[j]|=a[i];
#endif
#endif
    X key;
    for(int i=0;i<8;i++){
        int score=-pop(a[i]);
        for(int j=0;j<8;j++) score+=a[j]>>i&1;
        key[i]=8*score+i;
    }
    sort(key.begin(),key.end());
    for(int j=0;j<8;j++){
        int i=unsigned(key[j])&7;
        out.rule[j]=2*i+(sign[i]>0);
    }
    return out;
}

Output run(const Task& t,int k,int arm,int repeats){
    auto out=acquire_rule(t,k,arm);
#ifdef R519
    Nibbles table(out.rule);
#endif
    const Byte* v=t.groups[k].data();
#ifdef R524
    for(int j=0;j<repeats;j++) out.winners[j]=mask_winner(out.rule,v+j*sizes[k],sizes[k]);
    return out;
#endif
#ifdef R520
    if(sizes[k]>=16){
        VectorScores vec(table);
        for(int j=0;j<repeats;j++) out.winners[j]=vec.winner(v+j*sizes[k],sizes[k]);
        return out;
    }
#endif
    for(int j=0;j<repeats;j++){
        int best=-1;
        for(int l=0;l<sizes[k];l++){
            int candidate=*v++,score=0;
#ifdef R519
            score=table.score(candidate);
#else
            for(int b:out.rule)
                score=score*2+(((candidate>>(b>>1))&1)==(b&1));
#endif
            if(score>best){best=score;out.winners[j]=candidate;}
        }
    }
    return out;
}

#ifndef R526
int main(int argc,char** argv){
    assert(argc==6);
    int arm=stoi(argv[1]),seed=stoi(argv[3]),repeats=stoi(argv[4]);
    assert(repeats==1 || repeats==2 || repeats==4 || repeats==8);
    for(int i=0;i<8;i++) logs[i]=log2(sizes[i]);
    ifstream f(argv[2],ios::binary|ios::ate);
    if(arm==3){
        assert(f && f.tellg()>0);
        payload.resize(f.tellg());
        f.seekg(0);f.read(reinterpret_cast<char*>(payload.data()),payload.size());
        assert(f && payload.capacity()==payload.size());
    }else if(arm==0){
        assert(size_t(f.tellg())==sizeof(m));
        f.seekg(0);f.read(reinterpret_cast<char*>(&m),sizeof(m));assert(f);
    }else {
#ifdef R518
        assert(arm==4);
#else
        assert(arm==2);
#endif
    }
    vector<Task> tasks(512);
    ifstream input(argv[5],ios::binary);
    for(auto& t:tasks){
        for(auto& r:t.rank) r=input.get();
        for(auto& s:t.sign) s=2*input.get()-1;
        for(auto& [i,j]:t.pairs){i=input.get();j=input.get();assert(i<j);}
        for(int k=0;k<8;k++){
            auto& group=t.groups[k];
            group.resize(sizes[k]*8);
            input.read(reinterpret_cast<char*>(group.data()),group.size());
        }
        assert(input);
    }
#ifdef R518
    for(auto& t:tasks) for(Byte& q:t.recorded){
        int v=input.get();
        assert(v>=0 && v<14);
        q=v;
    }
#endif
    assert(input.get()==EOF);
    for(auto& t:tasks) for(int k=0;k<8;k++){
        auto result=run(t,k,arm,repeats);
#ifdef R519
        Nibbles check(result.rule);
#ifdef R520
        VectorScores vec(check);
        for(int base=0;base<256;base+=16){
            Byte input16[16],output16[16];
            for(int j=0;j<16;j++) input16[j]=base+j;
            _mm_storeu_si128(reinterpret_cast<__m128i*>(output16),vec.score(input16));
            for(int j=0;j<16;j++) assert(output16[j]==check.score(input16[j]));
        }
#endif
        for(int v=0;v<256;v++){
            int score=0;
            for(int b:result.rule) score=score*2+(((v>>(b>>1))&1)==(b&1));
            assert(score==check.score(v));
        }
#endif
        cout.write(reinterpret_cast<char*>(&result),sizeof(result));
    }
    cout.flush();
    if(seed==0) return 0;
    mt19937 rng(seed);
    shuffle(tasks.begin(),tasks.end(),rng);
#ifdef R525
    X strata={0,1,2,3,4,5,6,7};
    shuffle(strata.begin(),strata.end(),rng);
    for(int k:strata){
        auto start=chrono::steady_clock::now();
        uint64_t sum=0;
        for(int rep=0;rep<32;rep++) for(auto& t:tasks){
            auto result=run(t,k,arm,repeats);
            for(int j=0;j<repeats;j++) sum+=result.winners[j];
        }
        auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
        cerr<<sizes[k]<<" "<<ns<<" "<<sum<<"\n";
    }
#else
    auto start=chrono::steady_clock::now();
    uint64_t sum=0;
    for(int rep=0;rep<4;rep++) for(auto& t:tasks) for(int k=0;k<8;k++){
        auto result=run(t,k,arm,repeats);
        for(int j=0;j<repeats;j++) sum+=result.winners[j];
    }
    auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
    ifstream status("/proc/self/status");
    string name;
    int peak=0;
    while(status>>name){
        if(name=="VmHWM:"){status>>peak;break;}
        string rest;getline(status,rest);
    }
    assert(peak>0);
    cerr<<ns<<" "<<peak<<" "<<sum<<"\n";
#endif
}
#endif
