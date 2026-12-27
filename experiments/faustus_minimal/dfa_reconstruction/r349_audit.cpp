// Independent R177 scalar traversal, exhaustive score histogram.
#include "r177_catalog.hpp"
#include <map>

int main() {
    Graph tmp;
    generate(tmp,0,1);
    int w[9],q[36],y[36];
    while(cin>>w[0]) {
        for(int j=1;j<9;j++) cin>>w[j];
        for(int j=0;j<36;j++) cin>>q[j]>>y[j];
        assert(cin);
        map<int,vector<array<Byte,11>>> bins;
        int kept=0;
        for(const auto& g:graphs) {
            int score[5][2]={};
            for(int j=0;j<36;j++)
                score[g.endpoint[q[j]]][1-y[j]]+=w[31-__builtin_clz(q[j]+1)];
            for(int m:g.masks) {
                int cost=0;
                for(int s=0;s<5;s++) cost+=score[s][(m>>s)&1];
                if(kept>=1024 && cost>=bins.rbegin()->first) continue;
                array<Byte,11> row;
                copy(g.t.begin(),g.t.end(),row.begin());
                row[10]=m;
                bins[cost].push_back(row);
                if(++kept>1024) {
                    auto last=prev(bins.end());
                    last->second.pop_back();
                    if(last->second.empty()) bins.erase(last);
                    --kept;
                }
            }
        }
        assert(kept==1024);
        for(const auto& bin:bins)
            for(const auto& row:bin.second)
                cout.write(reinterpret_cast<const char*>(row.data()),11);
    }
}
