#define R436_LIBRARY
#include "r435.cpp"
#include <bitset>
#include <memory>

constexpr int cap437=65*3*59;
struct Stream {
    char arm;
    bitset<cap437> seen;
    unique_ptr<uint16_t[]> ids;
    unique_ptr<Policy[]> rows;
    int count=0,used=0,solves=0,at=0;
    explicit Stream(char a):arm(a){
        if(a=='D') activate();
    }
    void activate(){
        ids.reset(new uint16_t[cap437]());
        rows.reset(new Policy[cap437]);
        at=count+1;
    }
    void next(Rates x,Policy& out){
        if(arm=='N' && count==64) activate();
        if(arm=='A'||(arm=='N'&&!at)){
            ++count;
            ++solves;
            build_rates(80,x,out,{});
            return;
        }
        auto k=quantize(x,'H');
        if(x[0]<=3 || k[1]==10 || k[1]==27){
            ++count;
            ++solves;
            build_rates(80,at?k:x,out,{});
            return;
        }
        int bin=k[1]==2?0:k[1]==9?1:2;
        int key=(int((k[0]-3)*2)*3+bin)*59+int((k[2]-1)*2);
        assert(key>=0 && key<cap437);
        if(!at && seen.test(key)) activate();
        ++count;
        if(!at){
            seen.set(key);
            ++solves;
            build_rates(80,x,out,{});
            return;
        }
        auto& id=ids[key];
        if(!id){
            assert(used<cap437);
            build_rates(80,k,rows[used],{});
            id=++used;
            ++solves;
        }
        out=rows[id-1];
        for(int n=0;n<80;n++) for(int e=(n==79);e<=min(1,n);e++)
            assert(out[slot(n,e,80)]>=1 && out[slot(n,e,80)]<=80-n);
    }
};

#ifndef R438_LIBRARY
int main(int argc,char** argv){
    assert(argc==2);
    mt19937 rng(stoi(argv[1]));
    for(int group=0;group<3;group++){
        vector<Rates> x(10000);
        vector<Policy> a(10000),d(10000),out(10000);
        cin.read(reinterpret_cast<char*>(x.data()),x.size()*sizeof(Rates));
        assert(cin);
        for(int i=0;i<10000;i++){
            build_rates(80,x[i],a[i],{});
            build_rates(80,quantize(x[i],'H'),d[i],{});
            double opt=oracle(x[i]);
            cout.write(reinterpret_cast<char*>(&opt),sizeof(opt));
        }
        for(auto v:{&a,&d}) cout.write(reinterpret_cast<char*>(v->data()),158*x.size());
        vector<pair<int,char>> jobs;
        for(int n:{32,512,4096,10000}) for(char arm:string("ADNR")) jobs.emplace_back(n,arm);
        for(int rep=0;rep<5;rep++){
            shuffle(jobs.begin(),jobs.end(),rng);
            for(auto [n,arm]:jobs){
                int at,solves;
                auto start=Clock::now();
                {
                    Stream stream(arm);
                    for(int i=0;i<n;i++) stream.next(x[i],out[i]);
                    at=stream.at;
                    solves=stream.solves;
                }
                auto ns=elapsed(start);
                for(int i=0;i<n;i++) assert(out[i]==((at && i+1>=at)?d:a)[i]);
                cerr<<group<<" "<<rep<<" "<<n<<" "<<arm<<" "<<ns<<" "<<at<<" "<<solves<<"\n";
            }
        }
    }
}
#endif
