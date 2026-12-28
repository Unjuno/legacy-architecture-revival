#define R420_LIBRARY
#include "r419.cpp"

using Rates=array<double,3>;

// Closed-form batch probabilities, independently minimizing each state.
double oracle(Rates t) {
    double v[81][3]={},power[2][81],odds[2];
    for(int j=0;j<2;j++){
        double p=t[j]/100;
        odds[j]=p/(1-p);
        power[j][0]=1;
        for(int k=1;k<=80;k++) power[j][k]=power[j][k-1]*(1-p);
    }
    for(int n=79;n>=0;n--){
        double best0=1e9,best1=1e9;
        for(int end=n+1;end<=80;end++){
            int a=min(64,end)-min(64,n),b=end-n-a;
            double z=power[0][a]*power[1][b];
            double one=z*(a*odds[0]+b*odds[1]);
            double c=end-n+t[2]/10;
            best0=min(best0,c+z*v[end][0]+one*v[end][1]);
            best1=min(best1,c+z*v[end][1]);
        }
        if(n<79) v[n][0]=best0;
        if(n>0) v[n][1]=best1;
    }
    return v[0][0];
}

#ifndef R434_LIBRARY
int main(){
    for(int s=2;s<=70;s++) for(int l=2;l<=70;l++) if(s!=l)
        for(int p=2;p<=60;p++){
            Rates t={s*.5,l*.5,p*.5};
            Policy policy;
            build_rates(80,t,policy,{});
            double optimum=oracle(t);
            cout.write(reinterpret_cast<char*>(&optimum),sizeof(optimum));
            cout.write(reinterpret_cast<char*>(policy.data()),policy.size());
        }
    assert(cout);
}
#endif
