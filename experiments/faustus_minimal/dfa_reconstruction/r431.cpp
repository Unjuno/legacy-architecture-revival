#define R427_LIBRARY
#include "r426.cpp"

// Prefix rows retain the exact R420 address. Other rows use a compact lattice.
int representative(Spec& t,int bins,char arm){
    if(t[0]<=3) return address(t);
    if(t[0]==4){
        if(arm=='W') return address(t);
        if(arm=='S' && t[1]<=3) return 4980+address(t)-small426;
    }
    int b=bins==2 ? int(t[1]>17) : (t[1]-1)/5;
    t[1]=bins==2 ? 9+17*b : 3+5*b;
    if(t[1]==t[0]) ++t[1];
    if(arm=='W') return 4080+((t[0]-5)*2+b)*30+t[2]-1;
    return small426+((t[0]-4)*bins+b)*30+t[2]-1;
}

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
#ifdef R432
        string jobs="ABQGWS";
#else
        string jobs="ABQG";
#endif
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            int bins=a=='G'?7:(a=='Q'||a=='W'||a=='S')?2:0;
            int rows=a=='A'?count420:small426+32*bins*30;
            if(a=='W') rows=4080+31*2*30;
            if(a=='S') rows+=90;
            vector<Policy> cache;
            for(int s=0;s<8;s++){
                start=Clock::now();
                vector<Node> tree;
                if(a=='B') restore(base+"tree",tree,model.size());
                if(!s) cache.resize(rows);
                auto setup=elapsed(start);
                start=Clock::now();
                int misses=0;
                for(int j=0;j<N;j++){
                    int i=s*N+j;
                    auto t=grid[ids[i]];
                    if(bins && t[0]>3){
                        int key=representative(t,bins,a);
                        assert(key>=small426 && key<rows);
                        auto& p=cache[key];
                        if(!p[0]){
                            ++misses;
                            build(80,t,p,{});
                        }
                        out[j]=p;
                        for(int n=0;n<80;n++) for(int e=(n==79);e<=min(1,n);e++){
                            int k=out[j][slot(n,e,80)];
                            assert(k>=1 && k<=80-n);
                        }
                    }else if(a=='B' && t[0]>3) build(80,t,out[j],tree);
                    else{
                        misses+=!cache[address(t)][0];
                        lookup(t,out[j],cache);
                    }
                    trace[j]=execute424(out[j],tapes[i]);
                }
                auto online=elapsed(start);
                for(int j=0;j<N;j++){
                    auto t=grid[ids[s*N+j]];
                    if(bins) representative(t,bins,a);
                    assert(out[j]==ref[2*address(t)+(a=='B' && t[0]>3)]);
                }
                string own=base+a+"trace"+to_string(s);
                if(!rep) save(own,trace);
                vector<Trace> check;
                restore(own,check,N);
                assert(check==trace);
                cout<<rep<<" "<<a<<" "<<s<<" "<<0<<" "<<setup<<" "
                    <<online<<" "<<0<<" "<<misses<<"\n";
            }
        }
    }
}
