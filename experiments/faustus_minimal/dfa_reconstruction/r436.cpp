#define R436_LIBRARY
#include "r435.cpp"
#include <memory>

// Value zero denotes absence. Only written payload slots may be read.
int directory(const vector<Rates>& x,vector<Policy>& out){
    constexpr int capacity=65*3*59;
    vector<uint16_t> slots(capacity);
    unique_ptr<Policy[]> rows(new Policy[min(x.size(),size_t(capacity))]);
    int used=0,solves=0;
    for(size_t i=0;i<x.size();i++){
        auto k=quantize(x[i],'H');
        if(x[i][0]<=3 || k[1]==10 || k[1]==27){
            ++solves;
            build_rates(80,k,out[i],{});
            continue;
        }
        int bin=k[1]==2?0:k[1]==9?1:2;
        assert(k[1]==2||k[1]==9||k[1]==26);
        auto& slot_id=slots.at((int((k[0]-3)*2)*3+bin)*59+int((k[2]-1)*2));
        if(!slot_id){
            assert(used<capacity && size_t(used)<x.size());
            build_rates(80,k,rows[used],{});
            slot_id=++used;
            ++solves;
        }
        out[i]=rows[slot_id-1];
        for(int n=0;n<80;n++) for(int e=(n==79);e<=min(1,n);e++)
            assert(out[i][slot(n,e,80)]>=1 && out[i][slot(n,e,80)]<=80-n);
    }
    return solves;
}

int main(int argc,char** argv){
    assert(argc==2);
    mt19937 rng(stoi(argv[1]));
    for(int size:{20000,5000}){
        vector<Rates> x(size);
        vector<Policy> exact(size),half(size),out(size);
        cin.read(reinterpret_cast<char*>(x.data()),size*sizeof(Rates));
        cin.read(reinterpret_cast<char*>(exact.data()),size*sizeof(Policy));
        cin.read(reinterpret_cast<char*>(half.data()),size*sizeof(Policy));
        assert(cin);
        vector<pair<int,char>> jobs;
        for(int n:{1,16,64,256,1024,4096,8192,size}) if(n<=size)
            for(char a:string("AHD")) jobs.emplace_back(n,a);
        for(int rep=0;rep<5;rep++){
            shuffle(jobs.begin(),jobs.end(),rng);
            for(auto [n,a]:jobs){
                vector<Rates> prefix(x.begin(),x.begin()+n);
                auto start=Clock::now();
                int solves=a=='D'?directory(prefix,out):construct(prefix,a,out);
                auto ns=elapsed(start);
                assert(equal(out.begin(),out.begin()+n,(a=='A'?exact:half).begin()));
                cout<<size<<" "<<rep<<" "<<n<<" "<<a<<" "<<ns<<" "<<solves<<"\n";
            }
        }
    }
}
