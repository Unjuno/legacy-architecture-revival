#include "r177_catalog.hpp"
int main() {
    Graph tmp;
    generate(tmp,0,1);
    cout << graphs.size() << ' ' << languages << ' ' << clock() << ' ' << CLOCKS_PER_SEC << '\n';
    for (int task=0; task<384; ++task) {
        int q[48], y;
        unsigned long long labels=0;
        for (int i=0; i<48; ++i) {
            if (!(cin >> q[i] >> y) || q[i]<0 || q[i]>=511 || (y!=0 && y!=1)) return 2;
            labels |= (1ULL*y)<<i;
        }
        auto start=clock();
        int best=49, count=0, mask=0;
        array<Byte,10> winner{};
        for (const auto& g:graphs) {
            unsigned long long bits[5]={}, pred[32]={};
            for (int i=0; i<48; ++i) bits[g.endpoint[q[i]]] |= 1ULL<<i;
            for (int m=1; m<31; ++m) pred[m]=pred[m&(m-1)] | bits[__builtin_ctz(m)];
            for (int m:g.masks) {
                int loss=__builtin_popcountll(pred[m]^labels);
                if (loss<best) {best=loss; count=0; winner=g.t; mask=m;}
                count += loss==best;
            }
        }
        cout << best << ' ' << count << ' ' << clock()-start;
        for (auto v:winner) cout << ' ' << int(v);
        cout << ' ' << mask << '\n';
        assert(clock() < 300.0*CLOCKS_PER_SEC);
    }
}
