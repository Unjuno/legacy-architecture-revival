#define R423_LIBRARY
#include "r422.cpp"

constexpr int header423=54;
Buffer pack423(const Buffer& src,bool align){
    assert(get<uint32_t>(src,0)==16);
    auto base=get<uint32_t>(src,4);
    Buffer dst(header423);
    int stride=0;
    for(int j=0;j<10;j++){
        auto end=j==9?src.size():get<uint32_t>(src,8+j*4);
        unsigned count=(end-get<uint32_t>(src,4+j*4))/16;
        assert(count>1 && count<=65536);
        dst[44+j]=32-__builtin_clz(count-1);
        stride+=dst[44+j];
    }
    if(align) stride=(stride+7)/8*8;
    put<uint32_t>(dst,0,stride);
    size_t tail=header423+(stride*count420+7)/8;
    dst.resize(tail+src.size()-base);
    for(int j=0;j<10;j++)
        put<uint32_t>(dst,4+j*4,tail+(get<uint32_t>(src,4+j*4)-base));
    for(int i=0;i<count420;i++){
        int bit=i*stride;
        for(int j=0;j<10;j++){
            unsigned k=get<uint16_t>(src,44+2*(i*10+j));
            assert(k<(1u<<dst[44+j]));
            auto pos=header423+bit/8;
            put<uint32_t>(dst,pos,get<uint32_t>(dst,pos)|(k<<(bit%8)));
            bit+=dst[44+j];
        }
    }
    copy(src.begin()+base,src.end(),dst.begin()+tail);
    return dst;
}

__attribute__((noinline)) void lookup423(Spec t,Policy& out,const Buffer& data){
    int bit=address(t)*get<uint32_t>(data,0);
    for(int j=0;j<10;j++){
        unsigned width=data[44+j];
        auto word=get<uint32_t>(data,header423+bit/8);
        unsigned k=(word>>(bit%8))&((1u<<width)-1);
        size_t pos=get<uint32_t>(data,4+j*4)+16*k;
        assert(pos+16<=data.size());
        memcpy(out.data()+16*j,data.data()+pos,j==9?14:16);
        bit+=width;
    }
    for(int n=0;n<80;++n) for(int e=(n==79);e<=min(1,n);++e){
        int k=out[slot(n,e,80)];
        assert(k>=1 && k<=80-n);
    }
}
#ifndef R424_LIBRARY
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
    Buffer src;
    restore(prefix+"S",src,stoul(argv[1]));
    vector<Policy> exact(count420);
    for(auto t:grid) lookup422(t,exact[address(t)],src);
    size_t sizes[256]={};
    sizes['S']=src.size();
    for(int a:{'P','B'}){
        auto start=Clock::now();
        auto data=pack423(src,a=='B');
        auto conversion=elapsed(start);
        start=Clock::now();
        save(prefix+char(a),data);
        cout<<char(a)<<" "<<data.size()<<" "<<conversion<<" "<<elapsed(start)<<"\n";
        sizes[a]=data.size();
        for(auto t:grid){
            Policy out;
            lookup423(t,out,data);
            assert(out==exact[address(t)]);
        }
    }
    mt19937 rng(stoi(argv[3]));
    vector<Policy> output(1000);
    for(int rep=0;rep<7;rep++){
        vector<int> jobs(12);
        iota(jobs.begin(),jobs.end(),0);
        shuffle(jobs.begin(),jobs.end(),rng);
        for(int job:jobs){
            const auto& stream=streams[job/3];
            char a="SPB"[job%3];
            auto start=Clock::now();
            Buffer data;
            restore(prefix+a,data,sizes[int(a)]);
            auto setup=elapsed(start);
            long long ns=0;
            for(int i=0;i<30000;i+=1000){
                start=Clock::now();
                for(int j=0;j<1000;j++){
                    auto t=grid[stream[i+j]];
                    if(a=='S') lookup422(t,output[j],data);
                    else lookup423(t,output[j],data);
                }
                ns+=elapsed(start);
                for(int j=0;j<1000;j++)
                    assert(output[j]==exact[stream[i+j]]);
            }
            cout<<rep<<" "<<job/3<<" "<<a<<" "<<setup<<" "<<ns<<"\n";
        }
    }
}
#endif
