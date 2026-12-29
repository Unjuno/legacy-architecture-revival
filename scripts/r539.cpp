#define R539
#include "r538.cpp"

struct Graph {
    Byte q[3];
    uint16_t offsets[5];
    vector<Record> rows;
};
array<Graph,512> graphs;
array<Record,648> scratch;

__attribute__((noinline)) void acquire(Task& t){
    auto& g=graphs[t.graph];
    int a=g.q[0],u=t.ask(a),b=g.q[1+u],v=t.ask(b);
#ifdef BUCKET
    int leaf=u*2+v;
    t.view={g.rows.data()+g.offsets[leaf],g.rows.data()+g.offsets[leaf+1]};
#else
    int mask=(1<<a)|(1<<b),key=(u<<a)|(v<<b);
    auto end=scratch.data();
    for(const auto& row:g.rows)
        if((row.answers&mask)==key) *end++=row;
    t.view={scratch.data(),end};
#endif
#ifndef R548
    assert(t.view.first<t.view.second);
#endif
}

int main(int argc,char** argv){
#ifdef R545
    assert(argc==5);
    ifstream model(argv[4],ios::binary);
    model.read(reinterpret_cast<char*>(weights),sizeof(weights));
    assert(model && model.get()==EOF);
#ifdef R547
    int index=0;
    for(int n=1;n<=7;n++) for(int s=0;s<=n/2;s++)
        for(int a=(s>0);a<=s;a++) for(int b=(2*s==n?a:1);b<=n-s;b++){
            assert(weights[16*n+4*s+a]+b-1==index);
            int expected=16*(a+b)+weights[128+index++];
            assert(learned_score(n,s,a,b)==expected);
            assert(learned_score(n,n-s,b,a)==expected);
        }
    assert(index==94);
#endif
#else
    assert(argc==4);
#endif
    ifstream in(argv[1],ios::binary);
    int bytes=0;
    for(auto& g:graphs){
        uint16_t n;
        in.read(reinterpret_cast<char*>(&n),2);
        assert(in && n>0 && n<=648);
        g.rows.resize(n);
        in.read(reinterpret_cast<char*>(g.q),3);
        in.read(reinterpret_cast<char*>(g.rows.data()),10*n);
        assert(in);
        for(auto q:g.q) assert(q<14);
        bytes+=5+10*n;
    }
#ifdef R545
    bytes+=sizeof(weights);
#endif
    auto setup=chrono::steady_clock::now();
#ifdef BUCKET
    for(auto& g:graphs){
        auto leaf=[&](const Record& r){
            int u=(r.answers>>g.q[0])&1;
            return 2*u+((r.answers>>g.q[1+u])&1);
        };
        memset(g.offsets,0,sizeof(g.offsets));
        for(const auto& r:g.rows) ++g.offsets[leaf(r)+1];
        for(int i=1;i<=4;i++) g.offsets[i]+=g.offsets[i-1];
        uint16_t pos[4];
        memcpy(pos,g.offsets,sizeof(pos));
        for(const auto& r:g.rows) scratch[pos[leaf(r)]++]=r;
        copy_n(scratch.begin(),g.rows.size(),g.rows.begin());
    }
#endif
    auto packing=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-setup).count();
    vector<Task> tasks(4096);
    for(auto& t:tasks){
        in.read(reinterpret_cast<char*>(&t.graph),2);
        in.read(reinterpret_cast<char*>(&t.oracle),2);
        in.read(reinterpret_cast<char*>(t.groups),sizeof(t.groups));
        assert(in && t.graph<512);
        acquire(t);
        for(auto& p:t.groups){
            auto out=serve(t,p);
            cout.write(reinterpret_cast<char*>(&out),2);
        }
    }
    assert(in.get()==EOF);
    cout.flush();
    mt19937 rng(stoi(argv[2]));
    shuffle(tasks.begin(),tasks.end(),rng);
    int uses=stoi(argv[3]);
    assert(uses==1 || uses==8);
    auto start=chrono::steady_clock::now();
    uint64_t sum=0;
    for(int rep=0;rep<4;rep++) for(auto& t:tasks){
        acquire(t);
        for(int i=0;i<uses;i++){
            auto out=serve(t,t.groups[i]);
            sum+=256*out.question+out.winner;
        }
    }
    auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
    ifstream status("/proc/self/status");
    string key,tail;
    int peak=0;
    while(status>>key){
        if(key=="VmHWM:"){status>>peak;break;}
        getline(status,tail);
    }
    assert(peak>0);
    cerr<<ns<<" "<<peak<<" "<<sum<<" "<<packing<<" "<<bytes<<"\n";
}
