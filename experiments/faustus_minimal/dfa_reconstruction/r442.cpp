#define R440_LIBRARY
#include "r439.cpp"

struct Lru {
    // Entry zero is a sentinel. Newest follows zero, oldest precedes it.
    struct Entry { Policy policy; uint16_t key,prev,next; };
    uint16_t index[cap437]{};
    Entry entries[1801];
    int used=0,solves=0,evictions=0;
    Lru(){ entries[0].prev=entries[0].next=0; }
    void unlink(int id){
        auto& e=entries[id];
        entries[e.prev].next=e.next;
        entries[e.next].prev=e.prev;
    }
    void next(Rates x,Policy& out){
        auto k=quantize(x,'H');
        if(x[0]<=3 || k[1]==10 || k[1]==27){
            ++solves;
            build_rates(80,k,out,{});
            return;
        }
        int bin=k[1]==2?0:k[1]==9?1:2;
        int key=(int((k[0]-3)*2)*3+bin)*59+int((k[2]-1)*2);
        assert(key>=0 && key<cap437);
        int id=index[key];
        if(id) unlink(id);
        else{
            if(used==1800){
                id=entries[0].prev;
                assert(id && index[entries[id].key]==id);
                index[entries[id].key]=0;
                unlink(id);
                ++evictions;
            }else id=++used;
            index[key]=id;
            entries[id].key=key;
            build_rates(80,k,entries[id].policy,{});
            ++solves;
        }
        auto& e=entries[id];
        e.prev=0;
        e.next=entries[0].next;
        entries[e.next].prev=id;
        entries[0].next=id;
        out=e.policy;
        for(int n=0;n<80;n++) for(int j=(n==79);j<=min(1,n);j++)
            assert(out[slot(n,j,80)]>=1 && out[slot(n,j,80)]<=80-n);
    }
};

#ifndef R443_LIBRARY
int main(int argc,char** argv){
    assert(argc==3);
    constexpr int n=20000, total=4*n;
    vector<Rates> grid(total);
    vector<Tape> tapes(total);
    vector<Policy> lazy(total),direct(total),out(n);
    vector<Trace> lt(total),tt(total),trace(n);
    cin.read(reinterpret_cast<char*>(grid.data()),total*sizeof(Rates));
    cin.read(reinterpret_cast<char*>(tapes.data()),total*sizeof(Tape));
    for(auto v:{&lazy,&direct}) cin.read(reinterpret_cast<char*>(v->data()),total*sizeof(Policy));
    for(auto v:{&lt,&tt}) cin.read(reinterpret_cast<char*>(v->data()),total*sizeof(Trace));
    assert(cin);
    mt19937 rng(stoi(argv[1]));
    string jobs="LET";
    for(int rep=0;rep<3;rep++){
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            auto start=Clock::now();
            vector<Node> tree;
            unique_ptr<Lru> small;
            Trigger<'L'> full;
            if(a=='T') tree=load(argv[2]);
            if(a=='E') small.reset(new Lru);
            auto setup=elapsed(start);
            auto bytes=a=='T'?tree.size()*sizeof(Node):a=='E'?sizeof(Lru):
                sizeof(full)+cap437*(sizeof(Policy)+sizeof(uint16_t));
            for(int s=0;s<4;s++){
                start=Clock::now();
                for(int j=0;j<n;j++){
                    int i=s*n+j;
                    if(a=='T') build_rates(80,grid[i],out[j],tree);
                    else if(a=='E') small->next(grid[i],out[j]);
                    else full.next(grid[i],out[j]);
                    trace[j]=execute424(out[j],tapes[i]);
                }
                int solves=small?small->solves:full.solves;
                int evicted=small?small->evictions:0;
                if(s==3){
                    small.reset();
                    full=Trigger<'L'>();
                    vector<Node>().swap(tree);
                }
                auto ns=elapsed(start);
                assert(equal(out.begin(),out.end(),(a=='T'?direct:lazy).begin()+s*n));
                assert(equal(trace.begin(),trace.end(),(a=='T'?tt:lt).begin()+s*n));
                cout<<rep<<" "<<a<<" "<<s<<" "<<(s?0:setup)<<" "<<ns<<" "
                    <<solves<<" "<<evicted<<" "<<bytes<<"\n";
            }
        }
    }
}
#endif
