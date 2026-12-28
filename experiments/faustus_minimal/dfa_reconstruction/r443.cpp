#define R443_LIBRARY
#include "r442.cpp"

constexpr int header443=40+2*cap437;
Buffer pack443(){
    Buffer data(header443);
    unordered_map<string,int> rows;
    vector<Policy> unique;
    int key=0;
    for(int i=6;i<=70;i++) for(int l:{2,9,26}) for(int p=2;p<=60;p++){
        Policy row;
        build_rates(80,Rates{i*.5,double(l),p*.5},row,{});
        auto entry=rows.emplace(string(row.begin(),row.end()),rows.size());
        if(entry.second) unique.push_back(row);
        put<uint16_t>(data,40+2*key++,entry.first->second);
    }
    assert(key==cap437);
    data.resize(header443+15*unique.size());
    for(int j=0;j<10;j++){
        put<uint32_t>(data,4*j,data.size());
        unordered_map<string,int> chunks;
        for(size_t i=0;i<unique.size();i++){
            string bytes;
            for(int b=0;b<16;b+=4){
                unsigned word=0;
                for(int q=0;q<4;q++){
                    int k=16*j+b+q;
                    unsigned v=k<158?unique[i][k]-1:0;
                    assert(v<64);
                    word|=v<<(6*q);
                }
                for(int q=0;q<3;q++) bytes.push_back(char(word>>(8*q)));
            }
            auto entry=chunks.emplace(bytes,chunks.size());
            if(entry.second) data.insert(data.end(),bytes.begin(),bytes.end());
            unsigned id=entry.first->second;
            assert(id<4096);
            size_t pos=header443+15*i+j*12/8;
            put<uint16_t>(data,pos,get<uint16_t>(data,pos)|(id<<(4*(j%2))));
        }
    }
    return Buffer(data.begin(),data.end());
}

void decode443(const Buffer& data,int key,Policy& out){
    int row=get<uint16_t>(data,40+key*2);
    for(int j=0;j<10;j++){
        int ref=(get<uint16_t>(data,header443+15*row+j*12/8)>>(4*(j%2)))&4095;
        int pos=get<uint32_t>(data,4*j)+12*ref;
        assert(size_t(pos+12)<=data.size());
        for(int b=0;b<4;b++,pos+=3){
            unsigned word=data[pos]|(data[pos+1]<<8)|(data[pos+2]<<16);
            for(int q=0;q<4;q++){
                int k=16*j+4*b+q;
                if(k<158) out[k]=1+((word>>(6*q))&63);
            }
        }
    }
    for(int n=0;n<80;n++) for(int j=(n==79);j<=min(1,n);j++)
        assert(out[slot(n,j,80)]>=1 && out[slot(n,j,80)]<=80-n);
}
#ifndef R444_LIBRARY
int main(int argc,char** argv){
    assert(argc==4);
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
    string jobs="PET";
    for(int rep=0;rep<3;rep++){
        shuffle(jobs.begin(),jobs.end(),rng);
        for(char a:jobs){
            auto start=Clock::now();
            vector<Node> tree;
            unique_ptr<Lru> small;
            Buffer data; int bypass=0;
            if(a=='P') data=pack443();
            if(a=='T') tree=load(argv[2]);
            if(a=='E') small.reset(new Lru);
            auto setup=elapsed(start);
            auto bytes=a=='T'?tree.size()*sizeof(Node):a=='E'?sizeof(Lru):
                sizeof(data)+data.capacity();
            if(a=='P') save(argv[3],data);
            for(int s=0;s<4;s++){
                start=Clock::now();
                for(int j=0;j<n;j++){
                    int i=s*n+j;
                    if(a=='T') build_rates(80,grid[i],out[j],tree);
                    else if(a=='E') small->next(grid[i],out[j]);
                    else {
                        auto k=quantize(grid[i],'H');
                        if(grid[i][0]<=3 || k[1]==10 || k[1]==27){
                            ++bypass;
                            build_rates(80,k,out[j],{});
                        }else{
                            int bin=k[1]==2?0:k[1]==9?1:2;
                            decode443(data,(int((k[0]-3)*2)*3+bin)*59+int((k[2]-1)*2),out[j]);
                        }
                    }
                    trace[j]=execute424(out[j],tapes[i]);
                }
                int solves=small?small->solves:bypass;
                int evicted=small?small->evictions:0;
                if(s==3){
                    small.reset();
                    Buffer().swap(data);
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
