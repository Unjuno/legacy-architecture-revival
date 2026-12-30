// Evaluate the fixed schedules outside the deployment worker.
#define R420_LIBRARY
#include "r419.cpp"
int main(){
    array<double,3> x;
    Policy policy;
    while(cin.read(reinterpret_cast<char*>(&x),sizeof(x))){
        cin.read(reinterpret_cast<char*>(&policy),sizeof(policy));
        assert(cin);
        double p=x[0]/100,q=x[1]/100;
        double a[81]={1},b[17]={1},v[81][3]={};
        for(int i=1;i<=80;i++) a[i]=a[i-1]*(1-p);
        for(int i=1;i<=16;i++) b[i]=b[i-1]*(1-q);
        for(int n=79;n>=0;n--) for(int e=(n==79);e<=min(n,1);e++){
            int k=policy[slot(n,e,80)];
            assert(k>=1 && k<=80-n);
            int u=min(k,max(0,64-n)),w=k-u;
            double zero=a[u]*b[w],one=zero*(u*p/(1-p)+w*q/(1-q));
            v[n][e]=k+x[2]/10+zero*v[n+k][e]+one*v[n+k][e+1];
        }
        cout.write(reinterpret_cast<char*>(&v[0][0]),sizeof(double));
    }
    assert(cin.eof()&&!cin.gcount());
}
