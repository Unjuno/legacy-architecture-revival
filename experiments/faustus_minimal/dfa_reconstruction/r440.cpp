#define R440_LIBRARY
#include "r439.cpp"

int main(int argc,char** argv){
    assert(argc==3);
    constexpr int n=20000, total=4*n;
    vector<Rates> grid(total);
    vector<Tape> tapes(total);
    cin.read(reinterpret_cast<char*>(grid.data()),total*sizeof(Rates));
    cin.read(reinterpret_cast<char*>(tapes.data()),total*sizeof(Tape));
    assert(cin);
    vector<double> opt(total);
    vector<Policy> exact(total),lazy(total),direct(total),out(n);
    vector<Trace> trace(n);
    auto model=load(argv[2]);
    for(int i=0;i<total;i++){
        opt[i]=oracle(grid[i]);
        build_rates(80,grid[i],exact[i],{});
        build_rates(80,quantize(grid[i],'H'),lazy[i],{});
        build_rates(80,grid[i],direct[i],model);
    }
    emit_rows(opt);
    emit_rows(exact);
    emit_rows(lazy);
    emit_rows(direct);
    for(int i=0;i<total;i++) opt[i]=oracle(quantize(grid[i],'H'));
    emit_rows(opt);
    mt19937 rng(stoi(argv[1]));
    string jobs="LTBC";
    for(int rep=0;rep<5;rep++){
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            auto start=Clock::now();
            vector<Node> tree;
            if(a=='T'||a=='B') tree=load(argv[2]);
            Trigger<'L'> cache;
            auto setup=elapsed(start);
            for(int s=0;s<4;s++){
                start=Clock::now();
                if(a=='C') cache=Trigger<'L'>();
                int solves=-cache.solves;
                for(int j=0;j<n;j++){
                    int i=s*n+j;
                    auto t=grid[i];
                    if(a=='L'||a=='C') cache.next(t,out[j]);
                    else if(a=='B' && t[0]<=3){
                        build_rates(80,t,out[j],{});
                        ++solves;
                    }else build_rates(80,t,out[j],tree);
                    trace[j]=execute424(out[j],tapes[i]);
                }
                solves+=cache.solves;
                if(s==3){
                    cache=Trigger<'L'>();
                    vector<Node>().swap(tree);
                }
                auto ns=elapsed(start);
                for(int j=0;j<n;j++){
                    int i=s*n+j;
                    const Policy& ref=(a=='L'||a=='C')?lazy[i]:
                        (a=='B'&&grid[i][0]<=3)?exact[i]:direct[i];
                    assert(out[j]==ref);
                }
                emit_rows(trace);
                cerr<<rep<<" "<<a<<" "<<s<<" "<<(s?0:setup)<<" "<<ns<<" "<<solves<<"\n";
            }
        }
    }
    assert(cout);
}
