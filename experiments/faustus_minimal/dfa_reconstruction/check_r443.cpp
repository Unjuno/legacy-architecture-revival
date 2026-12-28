#define R434_LIBRARY
#include "r433.cpp"

int main(){
    for(int i=6;i<=70;i++) for(int l:{2,9,26}) for(int p=2;p<=60;p++){
        Rates t={i*.5,double(l),p*.5};
        Policy row;
        build_rates(80,t,row,{});
        double optimum=oracle(t);
        cout.write(reinterpret_cast<char*>(row.data()),158);
        cout.write(reinterpret_cast<char*>(&optimum),sizeof(optimum));
    }
}
