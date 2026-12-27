#include "check_r359.cpp"

// Reconstruct cutoff before each block by counting every valid mask.
extern "C" int histogram365(int* trace,int* hist) {
    int bins[37]={},limit=37;
    for(size_t start=0;start<graphs.size();start+=32) {
        int passed=0;
        for(size_t i=start;i<min(graphs.size(),start+32);i++) {
            auto& g=graphs[i];
            int count[2][5]={};
            for(int j=0;j<36;j++) {
                if(j==24) {
                    int bound=0;
                    for(int h=0;h<5;h++) bound+=min(count[0][h],count[1][h]);
                    passed+=bound<limit;
                }
                count[trace[2*j+1]][g.endpoint[trace[2*j]]]++;
            }
            for(int m:g.masks) {
                int loss=0;
                for(int h=0;h<5;h++) loss+=count[1-((m>>h)&1)][h];
                bins[loss]++;
            }
        }
        hist[passed]++;
        int n=0;
        for(int k=0;k<=36;k++) {
            n+=bins[k];
            if(n>=1024) { limit=k; break; }
        }
    }
    return int(graphs.size());
}
