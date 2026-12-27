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
