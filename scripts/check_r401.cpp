#include "check_r367.cpp"
extern "C" int count401(int* trace,int* weights,int best) {
    int n=0;
    for(const auto& g:graphs) {
        int c[2][5]={};
        for(int j=0;j<48;j++) c[trace[2*j+1]][g.endpoint[trace[2*j]]]+=weights[j];
        for(int mask:g.masks) {
            int cost=0;
            for(int h=0;h<5;h++) cost+=c[1-((mask>>h)&1)][h];
            if(cost<best) return -1;
            n+=cost==best;
        }
    }
    return n;
}
