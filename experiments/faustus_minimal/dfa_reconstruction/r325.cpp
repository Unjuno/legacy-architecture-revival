#include "r323.cpp"
#include <algorithm>
#include <vector>

// Internal binding. Rows contain initial loss, ten edges and mask.
// Heap indices enumerate words breadth first, left before right.
extern "C" int acquire325(int n, const unsigned char* rows, int* order,
                          int remaining, int rounds, int (*ask)(int)) {
    if (n<1 || n>1024 || rounds<1 || rounds>remaining || remaining>511)
        return -1;
    std::vector<unsigned char> votes(n*512);
    std::vector<int> loss(n);
    for (int i=0; i<n; ++i) {
        const auto* row = rows+12*i;
        loss[i] = row[0];
        unsigned char state[511] = {};
        for (int q=0; q<511; ++q) {
            if (q) state[q] = row[1+2*state[(q-1)/2]+(q-1)%2];
            votes[i*512+q] = (row[11]>>state[q])&1;
        }
    }
    while (rounds--) {
        int best = *std::min_element(loss.begin(),loss.end());
        int yes[512] = {}, total = 0;
        for (int i=0; i<n; ++i) {
            if (loss[i]>best+1) continue;
            int weight = loss[i]==best ? 19 : 1;
            total += weight;
            for (int q=0; q<512; ++q) yes[q] += weight*votes[i*512+q];
        }
        int chosen = -1, gap = total+1;
        for (int j=0; j<remaining; ++j) {
            if (order[j]<0) continue;
            int diff = std::abs(2*yes[order[j]]-total);
            if (diff<gap) {
                chosen = j;
                gap = diff;
            }
        }
        int q = order[chosen];
        order[chosen] = -1;
        int y = ask(q);
        for (int i=0; i<n; ++i) loss[i] += votes[i*512+q]!=y;
    }
    return std::min_element(loss.begin(),loss.end())-loss.begin();
}
