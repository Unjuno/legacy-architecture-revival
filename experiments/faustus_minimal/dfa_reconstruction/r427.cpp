#define R427_LIBRARY
#include "r426.cpp"

int main(int argc,char** argv){
    assert(argc==4);
    string base=argv[2];
    vector<Spec> grid;
    for(int s=1;s<=35;s++) for(int l=1;l<=35;l++) if(s!=l)
        for(int p=1;p<=30;p++) grid.push_back({s,l,p});
    constexpr int N=20000;
    vector<int> ids(N*8);
    for(auto& i:ids){ cin>>i; assert(cin && i>=0 && i<count420); }
    vector<Tape> tapes;
    vector<Policy> ref,out(N);
    vector<Trace> trace(N);
    restore(base+"x",tapes,ids.size());
    restore(base+"ref",ref,2*count420);
    auto start=Clock::now();
    auto model=load(argv[1]);
    save(base+"tree",model);
    cout<<elapsed(start)<<"\n";
    mt19937 rng(stoi(argv[3]));
    for(int rep=0;rep<5;rep++){
#ifdef R430
        string jobs="LPTAB";
#elif defined(R429)
        string jobs="LPT";
#elif defined(R428)
        string jobs="CEPTLF";
#else
        string jobs="CEPT";
#endif
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            bool exact=a=='L'||a=='F'||a=='A';
            bool resident=a=='A'||a=='B';
            bool eager=a=='E'||a=='F';
            bool persist=a=='P'||a=='L';
            int rows=exact?count420:small426;
            long long create=0;
            if(eager){
                start=Clock::now();
                vector<Policy> all(rows);
                for(int j=0;j<rows;j++) build(80,grid[j],all[j],{});
                save(base+a,all);
                create=elapsed(start);
                for(int j=0;j<rows;j++) assert(all[j]==ref[2*j]);
            }
            vector<Policy> retained;
            for(int s=0;s<8;s++){
                start=Clock::now();
                vector<Node> tree;
                vector<Policy> local;
                auto& cache=resident?retained:local;
                if(!exact) restore(base+"tree",tree,model.size());
                if(eager||(persist&&s)) restore(base+a,cache,rows);
                else if(a!='T' && (!resident||!s)) cache.resize(rows);
                auto setup=elapsed(start);
                start=Clock::now();
                int misses=0;
                for(int j=0;j<N;j++){
                    int i=s*N+j;
                    auto t=grid[ids[i]];
                    if(exact || (a!='T' && exact425('H',t))){
                        misses+=!cache[address(t)][0];
                        lookup(t,out[j],cache);
                    }else build(80,t,out[j],tree);
                    trace[j]=execute424(out[j],tapes[i]);
                }
                auto online=elapsed(start);
                long long write=0;
                if(persist && (misses||!s)){
                    start=Clock::now();
                    save(base+a,cache);
                    write=elapsed(start);
                }
                for(int j=0;j<N;j++){
                    int id=ids[s*N+j];
                    assert(out[j]==ref[2*id+(!exact && (a=='T'||id>=small426))]);
                }
                // Archive every arm on pass zero, then compare within arm.
                string own=base+a+"trace"+to_string(s);
                if(!rep) save(own,trace);
                vector<Trace> check;
                restore(own,check,N);
                assert(check==trace);
                cout<<rep<<" "<<a<<" "<<s<<" "<<(s?0:create)<<" "<<setup<<" "
                    <<online<<" "<<write<<" "<<misses<<"\n";
            }
        }
    }
}
