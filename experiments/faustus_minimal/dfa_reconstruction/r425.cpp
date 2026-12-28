#define R425_LIBRARY
#include "r424.cpp"

bool exact425(char a,Spec t){
    return a=='L' || (a=='H' && t[0]<=3) || (a=='M' && t[0]>=17 && t[0]<=19);
}
#ifndef R426_LIBRARY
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
        string jobs="LTHM";
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            start=Clock::now();
            vector<Node> tree;
            vector<Policy> cache;
            if(a!='L') restore(base+"tree",tree,model.size());
            if(a!='T') cache.resize(count420);
            auto setup=elapsed(start);
            start=Clock::now();
            for(size_t i=0;i<ids.size();i++){
                auto t=grid[ids[i]];
                if(exact425(a,t)) lookup(t,out[i],cache);
                else build(80,t,out[i],tree);
                trace[i]=execute424(out[i],tapes[i]);
            }
            auto ns=elapsed(start);
            for(size_t i=0;i<ids.size();i++)
                assert(out[i]==ref[2*ids[i]+(!exact425(a,grid[ids[i]]))]);
            save(base+a+to_string(rep),trace);
            cout<<rep<<" "<<a<<" "<<setup<<" "<<ns<<"\n";
        }
    }
}
#endif
