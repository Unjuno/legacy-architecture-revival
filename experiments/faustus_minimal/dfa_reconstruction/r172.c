#include <stdint.h>

// Right-aligned complete suffix. Caller guarantees n >= 8.
void mlp(const double *w,const char *x,unsigned n,uint8_t *out) {
    for (int i=0;i<64;i++,x+=n) {
        double h[16];
        for (int k=0;k<16;k++) h[k]=w[256+k];
        for (int j=0;j<8;j++) {
            const double *row=w+16*(2*j+(x[n-8+j]=='b'));
            for (int k=0;k<16;k++) h[k]+=row[k];
        }
        double y=w[288];
        for (int k=0;k<16;k++) if (h[k]>0) y+=h[k]*w[272+k];
        out[i]=y>0;
    }
}

void lookup(const uint8_t *table,const char *x,unsigned n,uint8_t *out) {
    for (int i=0;i<64;i++,x+=n) {
        unsigned code=0;
        for (int j=0;j<8;j++) code=2*code+(x[n-8+j]=='b');
        out[i]=table[code];
    }
}
