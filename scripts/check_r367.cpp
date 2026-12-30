// Audit only: exhaustive precomputed R177 catalogue, independent minimality test.
#include "r177_catalog.hpp"
extern "C" void init367() {
    Graph g;
    generate(g,0,1);
}
extern "C" int check367(int* trace,int* weights,Byte* result) {
    int best=1000000000;
    for(const auto& g:graphs) {
        int c[2][5]={};
        for(int j=0;j<48;j++) c[trace[2*j+1]][g.endpoint[trace[2*j]]]+=weights[j];
        for(int mask:g.masks) {
            int cost=0;
            for(int h=0;h<5;h++) cost+=c[1-((mask>>h)&1)][h];
            if(cost<best) {
                best=cost;
                copy(g.t.begin(),g.t.end(),result);
                result[10]=mask;
            }
        }
    }
    return best;
}
