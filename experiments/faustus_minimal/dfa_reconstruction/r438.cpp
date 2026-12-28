#define R438_LIBRARY
#include "r437.cpp"

// Specialize the trigger so L and D require no repeat-tracking bitmap.
struct Empty {};
template<char Arm> struct Trigger {
    conditional_t<Arm=='R',bitset<cap437>,Empty> seen;
    unique_ptr<uint16_t[]> ids;
    unique_ptr<Policy[]> rows;
    int count=0,used=0,solves=0,at=0;
    Trigger(){ if constexpr(Arm=='D') activate(); }
    void activate(){
        assert(!ids && !rows);
        ids.reset(new uint16_t[cap437]());
        rows.reset(new Policy[cap437]);
        at=count+1;
    }
    void next(Rates x,Policy& out){
        auto k=quantize(x,'H');
        if(x[0]<=3 || k[1]==10 || k[1]==27){
            ++count;
            ++solves;
            build_rates(80,Arm=='R'&&!at?x:k,out,{});
            return;
        }
        int bin=k[1]==2?0:k[1]==9?1:2;
        int key=(int((k[0]-3)*2)*3+bin)*59+int((k[2]-1)*2);
        assert(key>=0 && key<cap437);
        if constexpr(Arm=='R'){
            if(!at && !seen.test(key)){
                seen.set(key);
                ++count;
                ++solves;
                build_rates(80,x,out,{});
                return;
            }
        }
        if(!at) activate();
        ++count;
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

template<char Arm> void run(const vector<Rates>& x,vector<Policy>& out,int n,int& at,int& solves){
    Trigger<Arm> stream;
    for(int i=0;i<n;i++) stream.next(x[i],out[i]);
    at=stream.at;
    solves=stream.solves;
    assert(bool(stream.ids)==bool(at) && bool(stream.rows)==bool(at));
}

#ifndef R439_LIBRARY
int main(int argc,char** argv){
    assert(argc==2);
    mt19937 rng(stoi(argv[1]));
    vector<Rates> x(10000);
    vector<Policy> a(10000),d(10000),out(10000);
    for(int g=0;g<4;g++){
        cin.read(reinterpret_cast<char*>(x.data()),x.size()*sizeof(Rates));
        cin.read(reinterpret_cast<char*>(a.data()),a.size()*sizeof(Policy));
        cin.read(reinterpret_cast<char*>(d.data()),d.size()*sizeof(Policy));
        assert(cin);
        vector<pair<int,char>> jobs;
        for(int n:{32,512,4096,10000}) for(char arm:string("DLR")) jobs.emplace_back(n,arm);
        for(int rep=0;rep<5;rep++){
            shuffle(jobs.begin(),jobs.end(),rng);
            for(auto [n,arm]:jobs){
                int at,solves;
                auto start=Clock::now();
                if(arm=='L') run<'L'>(x,out,n,at,solves);
                else if(arm=='D') run<'D'>(x,out,n,at,solves);
                else run<'R'>(x,out,n,at,solves);
                auto ns=elapsed(start);
                for(int i=0;i<n;i++) assert(out[i]==((arm=='R'&&(!at||i+1<at))?a:d)[i]);
                cout<<g<<" "<<rep<<" "<<n<<" "<<arm<<" "<<ns<<" "<<at<<" "<<solves<<"\n";
            }
        }
    }
}
#endif
