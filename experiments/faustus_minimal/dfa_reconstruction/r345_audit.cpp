// Separate scalar catalogue, no compressed endpoints or SIMD pruning.
#include "r177_catalog.hpp"
#include <cstdint>

int main() {
    Graph tmp;
    generate(tmp,0,1);
    int target[11], q[48], y[48];
    while (cin >> target[0]) {
        for(int j=1;j<11;j++) cin >> target[j];
        int total=0;
        for(int j=0;j<48;j++) {
            cin >> q[j] >> y[j];
            assert(cin && unsigned(q[j])<511 && unsigned(y[j])<2);
            total+=y[j];
        }
        int counts[49]={}, best=49, rank=-1, gold=-1;
        const Graph *winner=nullptr;
        int mask=-1;
        for(const Graph& g:graphs) {
            int d[5]={}, loss[32];
            for(int j=0;j<48;j++) d[g.endpoint[q[j]]]+=1-2*y[j];
            loss[0]=total;
            for(int j=1;j<31;j++) loss[j]=loss[j&(j-1)]+d[__builtin_ctz(j)];
            bool same=equal(g.t.begin(),g.t.end(),target);
            for(int m:g.masks) {
                int v=loss[m];
                if(v<best) {winner=&g; best=v; mask=m;}
                if(same && m==target[10]) {gold=v; rank=counts[v]+1;}
                counts[v]++;
            }
        }
        assert(gold>=0 && winner);
        for(int j=0;j<gold;j++) rank+=counts[j];
        cout<<rank<<" "<<gold<<" "<<best<<" "<<counts[best];
        for(int x:winner->t) cout<<" "<<x;
        cout<<" "<<mask<<"\n";
    }
}
