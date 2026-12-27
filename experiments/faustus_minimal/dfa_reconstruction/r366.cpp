// Separate native processes for bank construction, MLP replay and deployment.
#include "r364.cpp"
#include <memory>
#include <chrono>
#include <fstream>
#include <sstream>

using Timer=chrono::steady_clock;
using Table=array<Byte,11>;
using Words=array<Byte,128*70>;
using Labels=array<Byte,128>;
static long long ns(Timer::time_point t) {
    return chrono::duration_cast<chrono::nanoseconds>(Timer::now()-t).count();
}
static int memory(string field) {
    ifstream f("/proc/self/status");
    string s;
    while(getline(f,s)) if(s.find(field)==0) {
        int value;
        istringstream(s.substr(field.size()))>>value;
        return value;
    }
    abort();
}
template<class T> void read_data(T& x) {
    cin.read(reinterpret_cast<char*>(&x),sizeof x);
    assert(cin);
}
template<class T> void hex_data(const T& a) {
    const char* digits="0123456789abcdef";
    for(auto x:a) cout<<digits[x>>4]<<digits[x&15];
}
static int trace366[96],pos;
static int reply366(int q) {
    assert(pos<48 && trace366[2*pos]==q);
    return trace366[2*(pos++)+1];
}
struct Net {
    float w[511][128],v[128][55],b[128],c[55];
    Table decode() const {
        float x[511]={},h[128],y[55];
        for(int j=0;j<48;j++) x[trace366[2*j]]=2*trace366[2*j+1]-1;
        copy_n(b,128,h);
        for(int i=0;i<511;i++) if(x[i])
            for(int j=0;j<128;j++) h[j]+=x[i]*w[i][j];
        copy_n(c,55,y);
        for(int j=0;j<128;j++)
            for(int k=0;k<55;k++) y[k]+=max(0.f,h[j])*v[j][k];
        Table t{};
        int seen=1;
        for(int j=0;j<10;j++) {
            int need=max(5-(9-j),j<9?1+(j+1)/2:5);
            float best=-1;
            for(int k=0;k<5;k++) if(k<=seen && seen+(k==seen)>=need) {
                float p=max(1e-7f,1.f/(1.f+exp(-y[5*j+k])));
                if(p>best) { best=p; t[j]=k; }
            }
            seen+=t[j]==seen;
        }
        assert(seen==5);
        for(int j=0;j<5;j++) if(y[50+j]>=0) t[10]|=1<<j;
        return t;
    }
};
struct Recurrent { float w[2][5][5],out[5]; };
template<bool neural>
__attribute__((noinline)) Labels execute(const Table& t,const Recurrent& n,const Words& words) {
    Labels labels{};
    for(int i=0;i<128;i++) {
        if constexpr(neural) {
            float h[5]={1};
            for(int j=0;j<70;j++) {
                const auto& w=n.w[words[i*70+j]];
                float y[5]={};
                for(int a=0;a<5;a++) for(int b=0;b<5;b++) y[b]+=h[a]*w[a][b];
                copy_n(y,5,h);
            }
            float z=0;
            for(int a=0;a<5;a++) z+=h[a]*n.out[a];
            labels[i]=z>=.5f;
        } else {
            int h=0;
            for(int j=0;j<70;j++) h=t[2*h+words[i*70+j]];
            labels[i]=(t[10]>>h)&1;
        }
    }
    return labels;
}
int main(int argc,char** argv) {
    assert(argc==2);
    char mode=argv[1][0];
    int initial=memory("VmRSS:");
    auto tick=Timer::now();
    size_t bytes=0;
    unique_ptr<Net> net;
    if(mode=='C') {
        int fixed[24]; read_data(fixed);
        bytes=transposed::build314(fixed);
        assert(bytes==24276524);
    } else if(mode=='M') {
        net=make_unique<Net>();
        read_data(*net);
        bytes=sizeof(Net);
    } else bytes=mode=='T'?sizeof(Table):sizeof(Recurrent);
    auto setup=ns(tick);
    cout<<bytes<<" "<<setup<<" "<<initial<<" "<<memory("VmRSS:")<<"\n";
    for(int i=0;i<128;i++) {
        Table t{};
        Recurrent n{};
        long long retrieval=0,acquire=0,build=0;
        if(mode=='C') {
            int order[475],weight[9],factor[9],stats[6]={},count,visits;
            Byte bank[1024*12];
            read_data(trace366); read_data(order); read_data(weight); read_data(factor);
            tick=Timer::now();
            assert(decode364(36,trace366,bank,stats)==1024);
            retrieval=ns(tick);
            tick=Timer::now();
            pos=36;
            acquire361(bank,order,reply366,factor,trace366,weight,&count);
            assert(pos==48);
            acquire=ns(tick);
            tick=Timer::now();
            int k=select348(bank,trace366,weight,&visits);
            assert(k>=0 && k<1024);
            copy_n(bank+12*k+1,11,t.begin());
            build=ns(tick);
        } else if(mode=='M') {
            read_data(trace366);
            tick=Timer::now();
            t=net->decode();
            build=ns(tick);
        } else if(mode=='T') read_data(t);
        else read_data(n);
        Words words;
        read_data(words);
        cout<<retrieval<<" "<<acquire<<" "<<build<<" ";
        hex_data(t);
        Labels labels;
        for(int j=0;j<7;j++) {
            asm volatile("" ::: "memory");
            tick=Timer::now();
            auto result=mode=='N'?execute<true>(t,n,words):execute<false>(t,n,words);
            auto dt=ns(tick);
            if(j) assert(labels==result);
            labels=result;
            cout<<" "<<dt;
        }
        cout<<" "; hex_data(labels); cout<<"\n";
    }
    cout<<memory("VmHWM:")<<"\n";
}
