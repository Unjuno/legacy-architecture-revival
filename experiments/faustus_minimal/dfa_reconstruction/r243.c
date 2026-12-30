#include <stdint.h>
#include <stddef.h>

// Fixed R242 format. Return integer numerator and denominator for Python division.
int minority(const uint8_t *bank, size_t size, const uint8_t *bits, size_t length,
             uint64_t *out) {
    if (size != 306 || length != 128*70 || !bank[0] || bank[0] > 16) return 1;
    for (size_t j=0; j<length; ++j) if (bits[j]>1) return 2;
    uint64_t total=0, yes[128]={0};
    for (int i=0; i<bank[0]; ++i) {
        const uint8_t *t=bank+2+19*i;
        for (int j=0; j<10; ++j) if (t[j]>=5) return 3;
        if (t[10]>=32) return 4;
        uint64_t w=0;
        for (int j=18; j>=11; --j) w=(w<<8)|t[j];
        // 128 * 16 * 19^12 fits uint64_t.
        if (!w || w>UINT64_C(2213314919066161)) return 5;
        total+=w;
        for (int j=0; j<128; ++j) {
            unsigned state=0;
            for (int k=0; k<70; ++k) state=t[2*state+bits[70*j+k]];
            if ((t[10]>>state)&1) yes[j]+=w;
        }
    }
    out[0]=0;
    for (int j=0; j<128; ++j)
        out[0]+=yes[j]<total-yes[j] ? yes[j] : total-yes[j];
    out[1]=128*total;
    return 0;
}
