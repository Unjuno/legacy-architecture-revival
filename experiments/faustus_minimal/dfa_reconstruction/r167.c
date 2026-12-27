#include <stdint.h>
#include <stddef.h>

// Stable by increasing catalogue ID. Caller supplies min(n,16) bounded slots or n full slots.
void rank16(const uint8_t *loss, uint32_t n, uint32_t *ids, int bounded) {
    if (!bounded) {
        uint32_t start[257] = {0};
        for (uint32_t i=0; i<n; ++i) ++start[loss[i]+1];
        for (unsigned j=1; j<256; ++j) start[j] += start[j-1];
        for (uint32_t i=0; i<n; ++i) ids[start[loss[i]]++] = i;
        return;
    }
    unsigned used = 0;
    for (uint32_t i=0; i<n; ++i) {
        if (used==16 && loss[i]>=loss[ids[15]]) continue;
        unsigned j = used<16 ? used++ : 15;
        while (j && loss[i]<loss[ids[j-1]]) {
            ids[j] = ids[j-1];
            --j;
        }
        ids[j] = i;
    }
}
