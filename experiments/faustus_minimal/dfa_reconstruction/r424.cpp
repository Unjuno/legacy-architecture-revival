#define R424_LIBRARY
#include "r423.cpp"

using Tape=array<uint8_t,80>;
using Trace=array<uint8_t,3>;
__attribute__((noinline)) Trace execute424(const Policy& p,const Tape& x){
    int n=0,e=0,r=0;
    while(e<2 && n-e<79){
        int end=n+p[slot(n,e,80)];
        while(n<end) e+=x[n++];
        ++r;
    }
    return {uint8_t(n),uint8_t(r),uint8_t(e>=2)};
}
#ifndef R425_LIBRARY
int main(int argc,char** argv){
    assert(argc==4);
    string base=argv[2];
    vector<Spec> grid;
    for(int s=1;s<=35;s++) for(int l=1;l<=35;l++) if(s!=l)
        for(int p=1;p<=30;p++) grid.push_back({s,l,p});
    vector<int> ids(20000);
    for(auto& i:ids){ cin>>i; assert(cin && i>=0 && i<count420); }
    vector<Tape> tapes;
    vector<Policy> ref;
    restore(base+"x",tapes,ids.size());
    restore(base+"ref",ref,2*count420);
    auto start=Clock::now();
    auto model=load(argv[1]);
    save(base+"tree",model);
    cout<<elapsed(start)<<"\n";
    mt19937 rng(stoi(argv[3]));
    vector<Policy> out(ids.size());
    vector<Trace> trace(ids.size());
    for(int rep=0;rep<5;rep++){
        string jobs="DLPT";
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            start=Clock::now();
            vector<Node> tree;
            vector<Policy> cache;
            Buffer data;
            if(a=='T') restore(base+"tree",tree,model.size());
            if(a=='P') restore(base+"P",data,1014411);
            if(a=='L') cache.resize(count420);
            auto setup=elapsed(start);
            start=Clock::now();
            for(size_t i=0;i<ids.size();i++){
                auto t=grid[ids[i]];
                if(a=='L') lookup(t,out[i],cache);
                else if(a=='P') lookup423(t,out[i],data);
                else build(80,t,out[i],tree);
                trace[i]=execute424(out[i],tapes[i]);
            }
            auto ns=elapsed(start);
            for(size_t i=0;i<ids.size();i++)
                assert(out[i]==ref[2*ids[i]+(a=='T')]);
            save(base+a+to_string(rep),trace);
            cout<<rep<<" "<<a<<" "<<setup<<" "<<ns<<"\n";
        }
    }
}
#endif
