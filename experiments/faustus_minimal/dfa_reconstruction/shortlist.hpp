#include "r177_catalog.hpp"
template<int calls, int width> int decode() {
    Graph tmp;
    generate(tmp,0,1);
    cout << graphs.size() << ' ' << languages << ' ' << clock() << ' ' << CLOCKS_PER_SEC << '\n';
    for (int task=0; task<384; ++task) {
        int q[calls], y;
        unsigned long long labels=0;
        for (int i=0; i<calls; ++i) {
            if (!(cin >> q[i] >> y) || q[i]<0 || q[i]>=511 || (y!=0 && y!=1)) return 2;
            labels |= (1ULL*y)<<i;
        }
        auto start=clock();
        array<vector<pair<const Graph*,int>>,calls+1> buckets;
        int cutoff=calls, retained=0;
        for (const auto& g:graphs) {
            unsigned long long bits[5]={}, pred[32]={};
            for (int i=0; i<calls; ++i) bits[g.endpoint[q[i]]] |= 1ULL<<i;
            for (int m=1; m<31; ++m) pred[m]=pred[m&(m-1)] | bits[__builtin_ctz(m)];
            for (int m:g.masks) {
                int loss=__builtin_popcountll(pred[m]^labels);
                if (loss>cutoff || buckets[loss].size()==width) continue;
                buckets[loss].emplace_back(&g,m);
                ++retained;
                while (cutoff && retained-int(buckets[cutoff].size())>=width) {
                    retained -= buckets[cutoff].size();
                    --cutoff;
                }
            }
        }
        int left=width;
        cout << clock()-start;
        for (int loss=0; loss<=cutoff && left; ++loss) {
            for (auto [g,m]:buckets[loss]) {
                cout << ' ' << loss;
                for (auto v:g->t) cout << ' ' << int(v);
                cout << ' ' << m;
                if (--left==0) break;
            }
        }
        assert(!left && clock()<300.0*CLOCKS_PER_SEC);
        cout << '\n';
    }
    return 0;
}
