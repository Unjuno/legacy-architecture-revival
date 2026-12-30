// Integer backward induction. Each state records the flip mask for each target.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using ll = long long;
using State = array<int,48>;
struct Plan {
    ll value=0;
    int id=-1;
    array<int,31> nodes{};
};
int vote[13][48], pairw[1024], prefixq[511];
ll gain[1024], penalty[1024];
long long leaves;

Plan search(const State& state,int depth) {
    Plan best;
    if(depth==10) {
        ++leaves;
        ll total=0;
        for(int i=0;i<48;i++) {
            int m=state[i];
            total+=penalty[m];
            if(gain[m]>best.value) {
                best.value=gain[m];
                best.id=i;
            }
        }
        best.value = total > best.value/99 ? 0 : best.value-99LL*total;
        if(best.value<=0) {best.value=0; best.id=-1;}
        best.nodes[0]=best.id;
        return best;
    }
    for(int q=0;q<13;q++) {
        State a,b;
        for(int i=0;i<48;i++) {
            a[i]=state[i]+(vote[q][i]<<depth);
            b[i]=a[i]^(1<<depth);
        }
        auto l=search(a,depth+1);
        auto r=search(b,depth+1);
        if(!q || l.value+r.value>best.value) {
            best.value=l.value+r.value;
            best.nodes[0]=q;
            int n=(1<<(10-depth))-1;
            copy_n(l.nodes.begin(),n,best.nodes.begin()+1);
            copy_n(r.nodes.begin(),n,best.nodes.begin()+1+n);
        }
    }
    return best;
}

int main(int argc,char** argv) {
    for(auto &v:vote) for(auto &x:v) {cin>>x; assert(x==0 || x==1);}
    for(auto &x:prefixq) {cin>>x; assert(x>=0 && x<13);}
    for(int m=0;m<1024;m++) {
        if(argc==2) {
            cin>>gain[m]>>penalty[m];
            assert(gain[m]>=0 && penalty[m]>=0 && penalty[m]<=40000000000000000LL);
            continue;
        }
        cin>>pairw[m];
        penalty[m]=pairw[m]*5120000000LL;
        ll w=1;
        for(int i=0;i<10-__builtin_popcount(m);i++) w*=19;
        gain[m]=w+100LL*pairw[m]*5120000000LL;
    }
    assert(cin);
    for(int k=1;k<=4;k++) {
        if(argc==2 && k!=stoi(argv[1])) continue;
        int fixed=10-k;
        leaves=0;
        ll total=0;
        for(int b=0;b<(1<<fixed);b++) {
            State state{};
            int key=0;
            for(int t=0;t<fixed;t++) {
                int y=(b>>(fixed-1-t))&1;
                for(int i=0;i<48;i++) state[i]+=(vote[prefixq[key]][i]^y)<<t;
                key=key*2+1+y;
            }
            auto plan=search(state,fixed);
            total+=plan.value;
            cout<<k<<" "<<b<<" "<<plan.value;
            for(int j=0;j<(1<<(k+1))-1;j++) cout<<" "<<plan.nodes[j];
            cout<<"\n";
        }
        cerr<<k<<" "<<leaves<<" "<<total<<"\n";
    }
}
