#include <stdint.h>
#include <stdlib.h>

// Fixed R161 table layout. IDs come from R129's bounded catalogue shortlist.
int vote(const uint8_t *table, const uint32_t *ids, int sparse) {
    enum { WIDTH = 511, K = 128 };
    unsigned selected[WIDTH], n = 0;
    uint16_t counts[WIDTH] = {0};
    for (unsigned j = 0; j < WIDTH; ++j)
        if (table[ids[0]*WIDTH+j] != table[ids[1]*WIDTH+j])
            selected[n++] = j;
    for (unsigned i = 0; i < K; ++i) {
        const uint8_t *row = table + ids[i]*WIDTH;
        if (sparse) {
            for (unsigned j = 0; j < n; ++j) counts[j] += row[selected[j]];
        } else {
            for (unsigned j = 0; j < WIDTH; ++j) counts[j] += row[j];
        }
    }
    int answer = -1, best = K+1;
    for (unsigned j = 0; j < n; ++j) {
        int gap = abs(2*counts[sparse ? j : selected[j]] - K);
        if (gap < best) {
            best = gap;
            answer = selected[j];
        }
    }
    return answer;
}
