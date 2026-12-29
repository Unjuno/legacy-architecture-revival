// Trusted R500 compiler outputs and R501 little-endian float32 weights.
#include <memory>
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using Byte = unsigned char;
using Bytes = vector<Byte>;
using Probe = array<int,3>;
using Clock = chrono::steady_clock;
long long since(Clock::time_point t){
    return chrono::duration_cast<chrono::nanoseconds>(Clock::now()-t).count();
}
struct Net {
    float a[105][96], b[16][96], w[96][49];
    int predict(int r,int s) const {
        float z[49]={};
        for(int j=0;j<96;j++){
            float h=max(0.f,a[r][j]+b[s][j]);
            for(int k=0;k<49;k++) z[k]+=h*w[j][k];
        }
        return int(max_element(z,z+49)-z);
    }
};
static_assert(sizeof(Net)==170*96*4);
struct Order {
    Probe axes,sign;
    int eval(Probe q) const {
        for(int i=0;i<3;i++) if(q[axes[i]]) return q[axes[i]]*sign[i];
        return 0;
    }
};
array<Order,49> orders;
unsigned readnum(const Byte* p,int width){
    unsigned v=0;
    for(int j=0;j<width;j++) v|=unsigned(p[j])<<(8*j);
    return v;
}
Probe decode(int v){return {v/9-1,v/3%3-1,v%3-1};}

template<class Ask>
int acquire(const Byte* d,const Net* net,unsigned ticket,Ask ask){
    int i=0;
    for(int k=0;k<6;k++) i=2*i+1+ask(decode(d[1+i]))/2;
    int r=readnum(d+64+2*(i-63),2)/35;
    int end=readnum(d+66+2*(i-63),2)/35;
    int stride=net?19:35;
    while(r<end && ticket>=readnum(d+194+stride*r,4)) ++r;
    if(r==end){
        for(int k=0;k<4;k++) ask(Probe{-1,0,0});
        ask(Probe{});
        return 0;
    }
    const Byte* row=d+194+stride*r;
    i=0;
    for(int k=0;k<4;k++) i=2*i+1+ask(decode(row[4+i]))/2;
    if(ask(Probe{})!=1) return 0;
    return net?net->predict(r,i-15):row[4+i];
}

int main(int argc,char** argv){
    assert(argc==3);
    auto t=Clock::now();
    ifstream f(argv[1],ios::binary);
    Bytes d((istreambuf_iterator<char>(f)),{});
    unique_ptr<Net> net;
    if(d.size()==2189+sizeof(Net)){
        net=make_unique<Net>();
        memcpy(net.get(),d.data()+2189,sizeof(Net));
        d.resize(2189);
        d.shrink_to_fit();
    }else assert(d.size()==3869);
    auto load=since(t);
    if(string(argv[2])=="compile"){
        assert(net);
        t=Clock::now();
        Bytes result(d.begin(),d.begin()+194);
        for(int r=0;r<105;r++){
            auto row=d.begin()+194+19*r;
            result.insert(result.end(),row,row+19);
            for(int s=0;s<16;s++) result.push_back(net->predict(r,s));
        }
        cerr<<since(t)<<'\n';
        cout.write(reinterpret_cast<char*>(result.data()),result.size());
        return 0;
    }
    if(string(argv[2])=="check"){
        for(int b=0;b<1024;b++){
            unsigned start=0;
            int off=64+2*(b/16);
            int first=readnum(d.data()+off,2)/35,last=readnum(d.data()+off+2,2)/35;
            for(int j=first;j<=last;j++){
                unsigned stop=j==last?10000000:readnum(d.data()+194+j*(net?19:35),4);
                if(stop>start) for(unsigned ticket:{start,stop-1}){
                    int k=0;
                    int action=acquire(d.data(),net.get(),ticket,[&](Probe q){
                        cout.put(char(13+9*q[0]+3*q[1]+q[2]));
                        return k++==10?1:2*((b>>(10-k))&1);
                    });
                    assert(k==11);
                    cout.put(char(action));
                }
                start=stop;
            }
        }
        return 0;
    }
    Probe axes{0,1,2};
    int id=0;
    do{
        for(int s=0;s<8;s++) orders[++id]={axes,{(s&4)?1:-1,(s&2)?1:-1,(s&1)?1:-1}};
    }while(next_permutation(axes.begin(),axes.end()));
    int seed=stoi(argv[2]);
    mt19937 data(seed),rng(seed+100000);
    uniform_int_distribution<int> target(1,48),flip(0,19),draw(0,9999999);
    struct Case {int id,mask;};
    vector<Case> cases(65536+2048);
    for(auto& c:cases){
        c.id=target(data);
        for(int i=0;i<11;i++) c.mask|=(flip(data)==0)<<i;
    }
    uint64_t checksum=0;
    int good=0,bad=0,down=0;
    for(int j=0;j<int(cases.size());j++){
        if(j==2048) t=Clock::now();
        auto c=cases[j];
        int k=0;
        int a=acquire(d.data(),net.get(),draw(rng),[&](Probe q){
            int v=orders[c.id].eval(q);
            return 1+((c.mask>>k++)&1?-v:v);
        });
        assert(k==11);
        Probe q=decode(j%13);
        int y=a?orders[a].eval(q):0;
        checksum=checksum*257+3*a+y+1;
        if(j>=2048){
            good+=a==c.id;
            bad+=a && a!=c.id;
            down+=y==orders[c.id].eval(q);
        }
    }
    auto ns=since(t);
    ifstream status("/proc/self/status");
    string key;
    int peak=0;
    while(status>>key){
        if(key=="VmHWM:"){status>>peak;break;}
        string rest;getline(status,rest);
    }
    assert(peak>0);
    cout<<ns<<' '<<load<<' '<<peak<<' '<<good<<' '<<bad<<' '<<down<<' '<<checksum<<'\n';
}
