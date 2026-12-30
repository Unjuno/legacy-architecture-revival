// Independent probability products and long-double value audit.
#include <cassert>
#include <cmath>
#include <iostream>
#include <algorithm>
#include <iomanip>
using namespace std;
int main(){
    cout<<setprecision(18);
    for(int s=1;s<=35;s++) for(int l=1;l<=35;l++) if(s!=l){
        long double a[81]={1},b[81]={1};
        for(int i=1;i<=80;i++){
            a[i]=a[i-1]*(100-s)/100;
            b[i]=b[i-1]*(100-l)/100;
        }
        for(int price=1;price<=30;price++){
            unsigned char policy[2][158];
            cin.read((char*)policy,sizeof policy);
            assert(cin);
            long double value[3][81][3]={};
            int slot=158;
            for(int n=79;n>=0;n--) for(int e=min(n,1);e>=int(n==79);e--){
                --slot;
                long double best=1e9L;
                for(int k=1;k<=80-n;k++){
                    int u=min(k,max(0,64-n)),v=k-u;
                    long double zero=a[u]*b[v];
                    long double one=zero*(u*s/(100.L-s)+v*l/(100.L-l));
                    for(int m=0;m<3;++m){
                        if(m<2 && policy[m][slot]!=k) continue;
                        long double cost=k+price/10.L+zero*value[m][n+k][e]+one*value[m][n+k][e+1];
                        if(m==2) best=min(best,cost);
                        else value[m][n][e]=cost;
                    }
                }
                value[2][n][e]=best;
                assert(abs(value[0][n][e]-best)<1e-10L && value[1][n][e]+1e-10L>=best);
            }
            assert(!slot);
            cout<<value[2][0][0]<<" "<<value[1][0][0]<<"\n";
        }
    }
    assert(cin.peek()==EOF);
}
