#include "r237.h"
// Included only in R236 builds of the R199 dispatcher.
int execute235(int,const void *,const char *,unsigned,uint8_t *);

static int interleaved236(int arm,const uint8_t *p,const char *input,uint8_t *out) {
    if(arm=='D'||arm=='C') return execute235('B',p,input,70,out);
    int n=p[0];
    if(n<1 || n>16 || p[1]>1) return -1;
    if(p[1]) return execute235('B',p+2,input,70,out);
    if(arm=='P') return pairs('t',p,input,out);
    if(arm=='G') return triples237(p,input,out);
    int64_t w[16],total=0;
    for(int i=0;i<n;i++) {
        const uint8_t *t=p+2+19*i;
        for(int j=0;j<10;j++) if(t[j]>=5) return -1;
        if(t[10]>=32) return -1;
        memcpy(w+i,t+11,8);
        if(w[i]<1 || w[i]>2213314919066161LL) return -1;
        total+=w[i];
    }
    for(int base=0;base<64;base+=8) {
        int64_t margin[8]={0},remaining=total;
        unsigned first[8];
        for(int i=0;i<n;i++) {
            const uint8_t *t=p+2+19*i;
            unsigned h[8]={0};
            for(int j=0;j<70;j++) {
                for(int k=0;k<8;k++) {
                    unsigned s=(unsigned char)input[(base+k)*70+j]-'a';
                    if(s>1) return -2;
                    h[k]=t[2*h[k]+s];
                }
            }
            remaining-=w[i];
            int done=1;
            for(int k=0;k<8;k++) {
                unsigned yes=(t[10]>>h[k])&1;
                if(!i) first[k]=yes;
                margin[k]+=yes?w[i]:-w[i];
                int64_t v=margin[k];
                if(v>remaining || (v==remaining && first[k])) out[base+k]=1;
                else if(v< -remaining || (v== -remaining && !first[k])) out[base+k]=0;
                else done=0;
            }
            if(done) break;
        }
    }
    return 0;
}
