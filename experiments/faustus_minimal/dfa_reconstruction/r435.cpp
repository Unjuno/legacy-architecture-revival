#define R435_LIBRARY
#include "r434.cpp"

Rates quantize(Rates t,char a){
    auto k=project(t,a=='A'?'A':'K');
    if((a=='H'||a=='F') && t[0]>3){
        int scale=a=='H'?2:4;
        for(int j:{0,2}) k[j]=round(t[j]*scale)/scale;
    }
    return k;
}

int construct(const vector<Rates>& x,char a,vector<Policy>& out){
    int scale=a=='H'?2:a=='F'?4:0;
    int prices=29*scale+1;
    vector<Policy> cache(scale?3*(32*scale+1)*prices:0);
    int solves=0;
    for(size_t i=0;i<x.size();i++){
        Rates k=quantize(x[i],a);
        if(!scale || x[i][0]<=3 || k[1]==10 || k[1]==27){
            ++solves;
            build_rates(80,k,out[i],{});
            continue;
        }
        int bin=k[1]==2?0:k[1]==9?1:2;
        assert(k[1]==2||k[1]==9||k[1]==26);
        int key=(int((k[0]-3)*scale)*3+bin)*prices+int((k[2]-1)*scale);
        auto& row=cache.at(key);
        if(!row[0]){
            ++solves;
            build_rates(80,k,row,{});
        }
        out[i]=row;
        for(int n=0;n<80;n++) for(int e=(n==79);e<=min(1,n);e++)
            assert(out[i][slot(n,e,80)]>=1 && out[i][slot(n,e,80)]<=80-n);
    }
    return solves;
}
#ifndef R436_LIBRARY
int main(int argc,char** argv){
    assert(argc==2);
    mt19937 rng(stoi(argv[1]));
    for(int size:{20000,5000}){
        vector<Rates> x(size);
        cin.read(reinterpret_cast<char*>(x.data()),size*sizeof(Rates));
        assert(cin);
        vector<Policy> out(size);
        for(auto t:x){
            auto v=oracle(t);
            cout.write(reinterpret_cast<char*>(&v),sizeof(v));
        }
        string arms="AKHF";
        for(char a:arms){
            for(auto t:x){
                auto key=quantize(t,a);
                cout.write(reinterpret_cast<char*>(&key),sizeof(key));
            }
            for(int j=0;j<size;j++) build_rates(80,quantize(x[j],a),out[j],{});
            cout.write(reinterpret_cast<char*>(out.data()),size*sizeof(Policy));
        }
        for(int rep=0;rep<5;rep++){
            shuffle(arms.begin(),arms.end(),rng);
            for(char a:arms){
                auto start=Clock::now();
                int solves=construct(x,a,out);
                auto ns=elapsed(start);
                cerr<<size<<" "<<rep<<" "<<a<<" "<<ns<<" "<<solves<<"\n";
                cout.write(reinterpret_cast<char*>(out.data()),size*sizeof(Policy));
            }
        }
    }
}
#endif
