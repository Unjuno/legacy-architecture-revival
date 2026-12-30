#include <cstdint>

// q encodes a binary word with a leading one. Each suffix retains
// that length marker. Slots 0..4 denote resolved terminal states.
extern "C" int bound294(int n, int depth, int extended, const uint8_t *tables,
                        const int32_t *trace, int32_t *out) {
    if (n<1 || n>1020 || depth<1 || depth>9) return -1;
    int8_t balance[5+10*256]={};
    for(int i=0;i<n;i++) {
        const auto *t=tables+10*i;
        int touched[40], used=0, loss=0;
        for(int j=0;j<40;j++) {
            unsigned q=trace[2*j];
            int y=trace[2*j+1];
            if(!q || q>511 || unsigned(y)>1) return -2;
            int state=0;
            for(int k=30-__builtin_clz(q);k>=0;k--) {
                int edge=2*state+((q>>k)&1);
                if(edge>=depth) {
                    int marker=1<<k;
                    state=extended ? 5+256*edge+marker+int(q&(marker-1)) : -1;
                    break;
                }
                state=t[edge];
                if(state>=5) return -3;
            }
            if(state<0) continue;
            int sign=2*y-1;
            if(balance[state]*sign<0) loss++;
            balance[state]+=sign;
            touched[used++]=state;
        }
        out[i]=loss;
        while(used) balance[touched[--used]]=0;
    }
    return 0;
}
