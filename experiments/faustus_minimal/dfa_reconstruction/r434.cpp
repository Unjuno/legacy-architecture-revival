#define R434_LIBRARY
#include "r433.cpp"

Rates project(Rates t,char a){
    if(a=='A'||t[0]<=(a=='W'?4:3)) return t;
    t[1]=a=='K'&&t[1]<=4?2:t[1]<=17?9:26;
    if(t[1]==t[0]) ++t[1];
    return t;
}

#ifndef R435_LIBRARY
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
        string arms="AQKW";
        for(char a:arms){
            for(auto t:x){
                auto key=project(t,a);
                cout.write(reinterpret_cast<char*>(&key),sizeof(key));
            }
            for(int j=0;j<size;j++) build_rates(80,project(x[j],a),out[j],{});
            cout.write(reinterpret_cast<char*>(out.data()),size*sizeof(Policy));
        }
        for(int rep=0;rep<5;rep++){
            shuffle(arms.begin(),arms.end(),rng);
            for(char a:arms){
                auto start=Clock::now();
                for(int j=0;j<size;j++) build_rates(80,project(x[j],a),out[j],{});
                auto ns=elapsed(start);
                cerr<<size<<" "<<rep<<" "<<a<<" "<<ns<<"\n";
                cout.write(reinterpret_cast<char*>(out.data()),size*sizeof(Policy));
            }
        }
    }
}
#endif
