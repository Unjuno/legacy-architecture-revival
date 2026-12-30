#include <stdint.h>
#include <stddef.h>
#include <string.h>

// Initialize once before use. Byte order follows NumPy packbits (MSB first).
static uint64_t expanded[256];

void init_lookup(void) {
    for (unsigned v=0; v<256; ++v) {
        uint8_t bytes[8];
        for (unsigned i=0; i<8; ++i) bytes[i] = (v>>(7-i))&1;
        memcpy(&expanded[v],bytes,8);
    }
}

// Costs never exceed 28, so integer addition cannot carry between lanes.
void accumulate(uint8_t *loss, const uint8_t *bits, size_t n, unsigned answer) {
    unsigned flip = answer ? 255 : 0;
    for (size_t j=0; j<n/8; ++j) {
        uint64_t x;
        memcpy(&x,loss+8*j,8);
        x += expanded[bits[j]^flip];
        memcpy(loss+8*j,&x,8);
    }
    for (size_t i=n-n%8; i<n; ++i)
        loss[i] += ((bits[i/8]^flip)>>(7-i%8))&1;
}
