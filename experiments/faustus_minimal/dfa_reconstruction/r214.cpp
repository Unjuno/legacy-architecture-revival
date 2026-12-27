#include <cstdint>
#include <array>

// With 1024 candidates and 256 probes the largest score is 262144.
extern "C" int medoid(const uint8_t *tables, int n, const uint8_t *words, int length,
                      int *scores) {
    if (n<1 || n>1024 || (length!=8 && length!=68)) return -1;
    std::array<int,256> ones{};
    uint8_t votes[1024][256];
    for (int i=0;i<n;++i) {
        const auto *t=tables+11*i;
        for (int k=0;k<10;++k) if (t[k]>=5) return -2;
        if (t[10]>=32) return -2;
        for (int j=0;j<256;++j) {
            int state=0;
            for (int k=0;k<length;++k) {
                int bit=words[j*length+k];
                if (bit>1) return -3;
                state=t[2*state+bit];
            }
            votes[i][j]=(t[10]>>state)&1;
            ones[j]+=votes[i][j];
        }
    }
    int winner=0;
    for (int i=0;i<n;++i) {
        scores[i]=0;
        for (int j=0;j<256;++j)
            scores[i]+=votes[i][j] ? ones[j] : n-ones[j];
        if (scores[i]>scores[winner]) winner=i;
    }
    return winner;
}
