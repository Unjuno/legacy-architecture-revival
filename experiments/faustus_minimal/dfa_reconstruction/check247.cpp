#include "check245.cpp"

// Independent scalar probe execution, then weighted pairwise distances.
extern "C" void costs247(const Byte tables[][11], const Byte *loss, int n,
                         const Byte *words, uint64_t *parts) {
    uint64_t bits[1024][4]={}, w[1024];
    for(int i=0;i<n;i++) {
        w[i]=1;
        for(int j=loss[i];j<loss[n-1];j++) w[i]*=19;
        for(int j=0;j<256;j++)
            bits[i][j/64]|=uint64_t(accept(tables[i],words+70*j,70))<<(j%64);
    }
    for(int i=0;i<n;i++) {
        __uint128_t cost=0;
        for(int k=0;k<n;k++) {
            int diff=0;
            for(int b=0;b<4;b++)
                diff+=__builtin_popcountll(bits[i][b]^bits[k][b]);
            cost+=__uint128_t(w[k])*diff;
        }
        parts[2*i]=uint64_t(cost);
        parts[2*i+1]=uint64_t(cost>>64);
    }
}
