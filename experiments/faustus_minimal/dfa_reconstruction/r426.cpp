#define R426_LIBRARY
#include "r425.cpp"

// The first three short rates form a contiguous prefix in address().
constexpr int small426=3*34*30;
#ifndef R427_LIBRARY
int main(int argc,char** argv){
    assert(argc==4);
    string base=argv[2];
    vector<Spec> grid;
    for(int s=1;s<=35;s++) for(int l=1;l<=35;l++) if(s!=l)
        for(int p=1;p<=30;p++) grid.push_back({s,l,p});
    vector<int> ids(20000);
    for(auto& i:ids){ cin>>i; assert(cin && i>=0 && i<count420); }
    for(int j=0;j<count420;j++){
        assert(address(grid[j])==j);
        assert(exact425('H',grid[j])==(j<small426));
    }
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
        string jobs="LTHMCO";
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            bool small=a=='C' || a=='O';
            char route=small?'H':a;
            start=Clock::now();
            vector<Node> tree;
            vector<Policy> cache;
            if(a!='L') restore(base+"tree",tree,model.size());
            auto tick=Clock::now();
            if(a!='T') cache.resize(small?small426:count420);
            auto resize=elapsed(tick);
            auto setup=elapsed(start);
            if(a=='O') for(int j=0;j<small426;j++) cache[j]=ref[2*j];
            start=Clock::now();
            for(size_t i=0;i<ids.size();i++){
                auto t=grid[ids[i]];
                if(exact425(route,t)) lookup(t,out[i],cache);
                else build(80,t,out[i],tree);
                trace[i]=execute424(out[i],tapes[i]);
            }
            auto ns=elapsed(start);
            for(size_t i=0;i<ids.size();i++)
                assert(out[i]==ref[2*ids[i]+(!exact425(route,grid[ids[i]]))]);
            cerr<<rep<<" "<<a<<" "<<resize<<"\n";
            save(base+a+to_string(rep),trace);
            cout<<rep<<" "<<a<<" "<<setup<<" "<<ns<<"\n";
        }
    }
}
#endif
