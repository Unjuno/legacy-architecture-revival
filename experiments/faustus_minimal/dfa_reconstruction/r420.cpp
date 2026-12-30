#define R420_LIBRARY
#include "r419.cpp"
#include <fstream>

constexpr int count420=35700;
int address(Spec t){
    assert(t[0]!=t[1] && t[0]>=1 && t[0]<=35 && t[1]>=1 && t[1]<=35 && t[2]>=1 && t[2]<=30);
    return ((t[0]-1)*34+t[1]-1-(t[1]>t[0]))*30+t[2]-1;
}
vector<Node> load(const char* path){
    ifstream in(path);
    int n=0; in>>n;
    assert(n>0 && n<=4095);
    vector<Node> nodes(n);
    for(int i=0;i<n;++i){
        auto& u=nodes[i];
        in>>u.col>>u.left>>u.right>>u.cut;
        if(u.col<0){
            for(auto& z:u.leaf){
                int k=0; in>>k;
                assert(k>=1 && k<=80); z=k;
            }
        }else assert(u.col<3 && u.left>i && u.right>i && u.left<n && u.right<n);
    }
    assert(in);
    return nodes;
}
__attribute__((noinline)) void lookup(Spec t,Policy& out,vector<Policy>& cache){
    auto& p=cache[address(t)];
    if(!p[0]) build(80,t,p,{});
    out=p;
    for(int n=0;n<80;++n) for(int e=(n==79);e<=min(1,n);++e){
        int k=out[slot(n,e,80)];
        assert(k>=1 && k<=80-n);
    }
}
#ifndef R421_LIBRARY
int main(int argc,char** argv){
    assert(argc==4);
    vector<Spec> grid;
    for(int s=1;s<=35;++s) for(int l=1;l<=35;++l) if(s!=l)
        for(int p=1;p<=30;++p){
            Spec t={s,l,p};
            assert(address(t)==int(grid.size()));
            grid.push_back(t);
        }
    assert(grid.size()==count420);
    vector<Spec> stream(count420);
    for(auto& t:stream) cin>>t[0]>>t[1]>>t[2];
    assert(cin);
    vector<Policy> exact(count420),direct(count420);
    auto reference=load(argv[1]);
    ofstream file(argv[2],ios::binary);
    for(int i=0;i<count420;++i){
        build(80,grid[i],exact[i],{});
        build(80,grid[i],direct[i],reference);
        file.write((char*)exact[i].data(),158);
        file.write((char*)direct[i].data(),158);
    }
    file.close();
    assert(file);
    mt19937 rng(stoi(argv[3]));
    vector<Policy> output(1000);
    for(int rep=0;rep<3;++rep){
        string jobs="DTELdtel";
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char job:jobs){
            int period=islower(job)?256:count420;
            char a=toupper(job);
            auto tick=Clock::now();
            vector<Node> net;
            vector<Policy> cache;
            if(a=='T') net=load(argv[1]);
            if(a=='E'||a=='L') cache.resize(count420);
            auto setup=elapsed(tick);
            tick=Clock::now();
            if(a=='E') for(auto t:grid) build(80,t,cache[address(t)],{});
            long long populate=a=='E'?elapsed(tick):0;
            long long online=0;
            for(int i=0;i<100000;i+=1000){
                tick=Clock::now();
                for(int j=0;j<1000;++j){
                    auto t=stream[(i+j)%period];
                    if(cache.empty()) build(80,t,output[j],net);
                    else lookup(t,output[j],cache);
                }
                online+=elapsed(tick);
                for(int j=0;j<1000;++j){
                    int k=address(stream[(i+j)%period]);
                    assert(output[j]==(a=='T'?direct[k]:exact[k]));
                }
                cout<<rep<<" "<<job<<" "<<i+1000<<" "<<setup<<" "<<populate<<" "<<online<<"\n";
            }
        }
    }
}
#endif
