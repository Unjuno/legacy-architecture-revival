#include "check247.cpp"
#include "r238.h"

// Fixed 256-word bank, 16 hypotheses maximum, sorted loss levels.
extern "C" int grouped272(const Byte tables[][11],const Byte *loss,int n,
                          const char *words,uint64_t *parts) {
    if(n<1 || n>16) return -1;
    uint64_t masks[16][4]={}, weight[16];
    for(int i=0;i<n;i++) {
        if(loss[n-1]-loss[i]>12 || (i && loss[i]<loss[i-1])) return -2;
        weight[i]=1;
        for(int k=loss[i];k<loss[n-1];k++) weight[i]*=19;
        for(int j=0;j<4;j++) {
            Byte labels[64];
            if(single238(tables[i],words+j*64*70,labels)) return -3;
            for(int b=0;b<64;b++) masks[i][j]|=uint64_t(labels[b])<<b;
        }
    }
    __uint128_t risk[16]={};
    for(int i=0;i<n;i++) for(int k=0;k<i;k++) {
        unsigned d=0;
        for(int j=0;j<4;j++)
            d+=__builtin_popcountll(masks[i][j]^masks[k][j]);
        risk[i]+=__uint128_t(weight[k])*d;
        risk[k]+=__uint128_t(weight[i])*d;
    }
    for(int i=0;i<n;i++) {
        parts[2*i]=uint64_t(risk[i]);
        parts[2*i+1]=uint64_t(risk[i]>>64);
    }
    return 0;
}
