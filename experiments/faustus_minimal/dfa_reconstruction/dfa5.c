// One validated five-state table, ASCII a/b input, 64 fixed-length labels.
#include <stdint.h>
int classify5(const uint8_t *t, const char *input, unsigned length, uint8_t *out) {
    for (int i=0; i<10; ++i) if (t[i]>=5) return -1;
    if (t[10]>=32) return -1;
    for (int i=0; i<64; ++i) {
        unsigned h=0;
        for (unsigned j=0; j<length; ++j) {
            unsigned symbol=(unsigned char)*input++ - 'a';
            if (symbol>1) return -2;
            h=t[2*h+symbol];
        }
        out[i]=(t[10]>>h)&1;
    }
    return 0;
}
