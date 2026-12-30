// Same-host binary round trip only. Files are created and consumed in this run.
#define R421_LIBRARY
#include "r420.cpp"

template<class V> void save(const string& path,const vector<V>& v){
    static_assert(is_trivially_copyable_v<V>);
    ofstream out(path,ios::binary);
    out.write(reinterpret_cast<const char*>(v.data()),sizeof(V)*v.size());
    out.close();
    assert(out);
}
template<class V> void restore(const string& path,vector<V>& v,size_t n){
    ifstream in(path,ios::binary);
    v.resize(n);
    in.read(reinterpret_cast<char*>(v.data()),sizeof(V)*n);
    assert(in && in.peek()==EOF);
}

#ifndef R422_LIBRARY
int main(int argc,char** argv){
    assert(argc==4);
    string prefix=argv[2];
    vector<Spec> grid;
    for(int s=1;s<=35;s++) for(int l=1;l<=35;l++) if(s!=l)
        for(int p=1;p<=30;p++) grid.push_back({s,l,p});
    vector<vector<int>> streams(4,vector<int>(30000));
    for(auto& stream:streams) for(auto& id:stream){
        cin>>id;
        assert(cin && id>=0 && id<count420);
    }
    auto start=Clock::now();
    vector<Policy> exact(count420);
    for(auto t:grid) build(80,t,exact[address(t)],{});
    auto compute=elapsed(start);
    start=Clock::now();
    save(prefix+".dp",exact);
    auto ew=elapsed(start);
    start=Clock::now();
    auto model=load(argv[1]);
    auto convert=elapsed(start);
    start=Clock::now();
    save(prefix+".tree",model);
    cout<<compute<<" "<<ew<<" "<<convert<<" "<<elapsed(start)<<" "<<sizeof(Node)*model.size()<<"\n";
    vector<Policy> predicted(count420);
    for(auto t:grid) build(80,t,predicted[address(t)],model);
    save(prefix+".pred",predicted);
    mt19937 rng(stoi(argv[3]));
    vector<Policy> output(1000);
    for(int rep=0;rep<3;rep++){
        vector<int> jobs(16);
        iota(jobs.begin(),jobs.end(),0);
        shuffle(jobs.begin(),jobs.end(),rng);
        for(int job:jobs){
            const auto& stream=streams[job/4];
            char a="DLET"[job%4];
            start=Clock::now();
            vector<Node> net;
            vector<Policy> cache;
            if(a=='T') restore(prefix+".tree",net,model.size());
            if(a=='E') restore(prefix+".dp",cache,count420);
            if(a=='L') cache.resize(count420);
            auto setup=elapsed(start);
            long long ns=0;
            for(int i=0;i<30000;i+=1000){
                start=Clock::now();
                for(int j=0;j<1000;j++){
                    auto t=grid[stream[i+j]];
                    if(cache.empty()) build(80,t,output[j],net);
                    else lookup(t,output[j],cache);
                }
                ns+=elapsed(start);
                for(int j=0;j<1000;j++)
                    assert(output[j]==(a=='T'?predicted:exact)[stream[i+j]]);
            }
            if(a=='E') assert(cache==exact);
            cout<<rep<<" "<<job/4<<" "<<a<<" "<<setup<<" "<<ns<<"\n";
        }
    }
}
#endif
