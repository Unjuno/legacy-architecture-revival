#define R439_LIBRARY
#include "r438.cpp"
#define R425_LIBRARY
#include "r424.cpp"

template<class T> void emit_rows(const vector<T>& v){
    cout.write(reinterpret_cast<const char*>(v.data()),sizeof(T)*v.size());
}

#ifndef R440_LIBRARY
int main(int argc,char** argv){
    assert(argc==3);
    mt19937 rng(stoi(argv[1]));
    for(int n:{20000,5000}){
        vector<Rates> grid(n);
        vector<Tape> tapes(n);
        cin.read(reinterpret_cast<char*>(grid.data()),sizeof(Rates)*n);
        cin.read(reinterpret_cast<char*>(tapes.data()),sizeof(Tape)*n);
        assert(cin);
        vector<double> values(n);
        for(int i=0;i<n;i++) values[i]=oracle(grid[i]);
        emit_rows(values);
        for(int i=0;i<n;i++) values[i]=oracle(quantize(grid[i],'H'));
        emit_rows(values);
        vector<Policy> p(n);
        vector<Trace> traces(n);
        string jobs="ALTB";
        for(int rep=0;rep<5;rep++){
            shuffle(jobs.begin(),jobs.end(),rng);
            for(char a:jobs){
                auto start=Clock::now();
                long long setup;
                int solves=0;
                {
                    vector<Node> tree;
                    if(a=='T'||a=='B') tree=load(argv[2]);
                    Trigger<'L'> cache;
                    setup=elapsed(start);
                    for(int i=0;i<n;i++){
                        auto t=grid[i];
                        if(a=='L') cache.next(t,p[i]);
                        else if(a=='A'||(a=='B' && t[0]<=3)){
                            build_rates(80,t,p[i],{});
                            ++solves;
                        }else build_rates(80,t,p[i],tree);
                        traces[i]=execute424(p[i],tapes[i]);
                    }
                    solves+=cache.solves;
                }
                auto total=elapsed(start);
                cerr<<n<<" "<<rep<<" "<<a<<" "<<setup<<" "<<total<<" "<<solves<<"\n";
                emit_rows(p);
                emit_rows(traces);
            }
        }
    }
    assert(cout);
}
#endif
