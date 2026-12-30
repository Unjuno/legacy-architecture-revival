#define R422_LIBRARY
#include "r421.cpp"
#include <unordered_map>
#include <cstring>

// Same-host byte buffer: width, chunk offsets, row-major indices, dictionaries.
using Buffer=vector<uint8_t>;
template<class T> T get(const Buffer& data,size_t pos){
    assert(pos+sizeof(T)<=data.size());
    T v; memcpy(&v,data.data()+pos,sizeof(T)); return v;
}
template<class T> void put(Buffer& data,size_t pos,T v){
    assert(pos+sizeof(T)<=data.size());
    memcpy(data.data()+pos,&v,sizeof(T));
}
Buffer compress420(const vector<Policy>& grid,int w){
    int chunks=(158+w-1)/w, header=4*(chunks+1);
    Buffer data(header+2*chunks*count420);
    put<uint32_t>(data,0,w);
    for(int j=0;j<chunks;j++){
        put<uint32_t>(data,4*(j+1),data.size());
        unordered_map<string,uint16_t> index;
        for(int i=0;i<count420;i++){
            string key(w,0);
            memcpy(key.data(),grid[i].data()+j*w,min(w,158-j*w));
            auto entry=index.emplace(key,index.size());
            if(entry.second) data.insert(data.end(),key.begin(),key.end());
            put<uint16_t>(data,header+2*(i*chunks+j),entry.first->second);
        }
    }
    return data;
}
template<int W> void decode(const Buffer& data,int id,Policy& out){
    constexpr int chunks=(158+W-1)/W;
    for(int j=0;j<chunks;++j){
        auto offset=get<uint32_t>(data,4*(j+1));
        auto k=get<uint16_t>(data,4*(chunks+1)+2*(id*chunks+j));
        size_t pos=size_t(offset)+W*k;
        assert(pos+W<=data.size());
        memcpy(out.data()+j*W,data.data()+pos,min(W,158-j*W));
    }
}
__attribute__((noinline)) void lookup422(Spec t,Policy& out,const Buffer& data){
    int id=address(t);
    switch(get<uint32_t>(data,0)){
        case 8: decode<8>(data,id,out); break;
        case 16: decode<16>(data,id,out); break;
        case 32: decode<32>(data,id,out); break;
        case 158: decode<158>(data,id,out); break;
        default: abort();
    }
    for(int n=0;n<80;++n) for(int e=(n==79);e<=min(1,n);++e){
        int k=out[slot(n,e,80)];
        assert(k>=1 && k<=80-n);
    }
}
#ifndef R423_LIBRARY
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
    int selected=0;
    size_t sizes[159]={};
    for(int w:{8,16,32,158}){
        start=Clock::now();
        auto data=compress420(exact,w);
        auto construct=elapsed(start);
        start=Clock::now();
        save(prefix+to_string(w),data);
        auto write=elapsed(start);
        sizes[w]=data.size();
        if(!selected || sizes[w]<sizes[selected]) selected=w;
        cout<<w<<" "<<sizes[w]<<" "<<construct<<" "<<write<<"\n";
        for(auto t:grid){
            Policy out;
            lookup422(t,out,data);
            assert(out==exact[address(t)]);
        }
    }
    mt19937 rng(stoi(argv[3]));
    vector<Policy> output(1000);
    for(int rep=0;rep<7;rep++){
        vector<int> jobs(16);
        iota(jobs.begin(),jobs.end(),0);
        shuffle(jobs.begin(),jobs.end(),rng);
        for(int job:jobs){
            const auto& stream=streams[job/4];
            char a="EWST"[job%4];
            start=Clock::now();
            vector<Node> net;
            vector<Policy> cache;
            if(a=='T') restore(prefix+".tree",net,model.size());
            if(a=='E') restore(prefix+".dp",cache,count420);
            Buffer data;
            int width=a=='W'?158:selected;
            if(a=='W'||a=='S') restore(prefix+to_string(width),data,sizes[width]);
            auto setup=elapsed(start);
            long long ns=0;
            for(int i=0;i<30000;i+=1000){
                start=Clock::now();
                for(int j=0;j<1000;j++){
                    auto t=grid[stream[i+j]];
                    if(!data.empty()) lookup422(t,output[j],data);
                    else if(cache.empty()) build(80,t,output[j],net);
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
