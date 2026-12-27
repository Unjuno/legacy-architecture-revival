// Exact mismatch decoding. Input is restricted to query IDs and response bits.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using Byte = unsigned char;
struct Graph {
    array<Byte,10> t{};
    array<Byte,511> endpoint{};
    vector<int> masks;
};
vector<Graph> graphs;
long long languages;

void generate(Graph& g, int pos, int seen) {
    if (pos == 10) {
        if (seen != 5) return;
        for (int q=1; q<511; ++q)
            g.endpoint[q] = g.t[2*g.endpoint[(q-1)/2]+(q-1)%2];
        g.masks.clear();
        for (int m=1; m<31; ++m) {
            // Distinguish every pair by a suffix of length <= 4.
            bool ok = true;
            for (int i=0; i<5 && ok; ++i) for (int j=0; j<i && ok; ++j) {
                int a[31]={i}, b[31]={j};
                ok=false;
                for (int q=0; q<31; ++q) {
                    if (q) {
                        a[q]=g.t[2*a[(q-1)/2]+(q-1)%2];
                        b[q]=g.t[2*b[(q-1)/2]+(q-1)%2];
                    }
                    if (((m>>a[q])^(m>>b[q]))&1) {ok=true; break;}
                }
            }
            if (ok) g.masks.push_back(m);
        }
        languages += g.masks.size();
        graphs.push_back(g);
        return;
    }
    if (pos/2 >= seen) return;
    for (int v=0; v<=min(seen,4); ++v) {
        g.t[pos]=v;
        generate(g,pos+1,max(seen,v+1));
    }
}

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
