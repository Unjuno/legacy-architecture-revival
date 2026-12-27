#include "r325.cpp"

// Rows are sorted by initial loss. Only admitted rows allocate votes.
template<bool repeats, bool intervene=false, int stride=512, bool calibrated=false>
static int acquire_lazy(int n, const unsigned char* rows, int* order,
                          int remaining, int rounds, int (*ask)(int), int* sizes, int* used, int* instruction=nullptr, const uint16_t* extra=nullptr, const int* factors=nullptr) {
    if (n<1 || n>1024 || rounds<1 || rounds>remaining || remaining>=stride)
        return -1;
    std::vector<unsigned char> votes;
    votes.reserve(n*stride);
    std::vector<int> loss;
    loss.reserve(n);
    int questions[511], answers[511];
    for (int step=0; step<rounds; ++step) {
        int best = step ? *std::min_element(loss.begin(),loss.end()) : rows[0];
        while (int(loss.size())<n && rows[12*loss.size()]<=best+1) {
            const auto* row = rows+12*loss.size();
            auto offset = votes.size();
            votes.resize(offset+stride);
            unsigned char state[511] = {};
            for (int q=0; q<511; ++q) {
                if (q) state[q] = row[1+2*state[(q-1)/2]+(q-1)%2];
                votes[offset+q] = (row[11]>>state[q])&1;
            }
            if constexpr(stride==1024) {
                // IDs 511..985 use a second, length-16 panel.
                for(int j=0;j<475;++j) {
                    int h=state[255+(extra[j]>>8)];
                    for(int bit=7;bit>=0;--bit)
                        h=row[1+2*h+((extra[j]>>bit)&1)];
                    votes[offset+511+j]=(row[11]>>h)&1;
                }
            }
            int value = row[0];
            for (int j=0; j<step; ++j)
                value += votes[offset+questions[j]]!=answers[j];
            loss.push_back(value);
        }
        sizes[step] = int(loss.size());
        int yes[stride] = {}, total = 0;
        for (int i=0; i<sizes[step]; ++i) {
            if (loss[i]>best+1) continue;
            int weight = loss[i]==best ? 19 : 1;
            total += weight;
            for (int q=0; q<stride; ++q) yes[q] += weight*votes[i*stride+q];
        }
        // -1 normal, -2 unused only, otherwise force that word once.
        int command = intervene ? *instruction : -1;
        int chosen = -1, gap = total+1;
        long long maximum = -1;
        for (int j=0; j<remaining; ++j) {
            if (order[j]<0) continue;
            if (repeats && used[order[j]]>=2) continue;
            if (command==-2 && used[order[j]]) continue;
            if constexpr(calibrated) {
                int q = order[j], length = 31-__builtin_clz(unsigned(q+1));
                long long score = 1LL*yes[q]*(total-yes[q])*factors[length];
                if (score>maximum || (repeats && score==maximum &&
                    used[q]<used[order[chosen]])) { maximum=score; chosen=j; }
                continue;
            }
            int diff = std::abs(2*yes[order[j]]-total);
            if (diff<gap || (repeats && diff==gap &&
                             used[order[j]]<used[order[chosen]])) {
                chosen = j;
                gap = diff;
            }
        }
        int q = command>=0 ? command : order[chosen];
        if (repeats) ++used[q];
        else order[chosen] = -1;
        questions[step] = q;
        answers[step] = ask(q);
        for (int i=0; i<sizes[step]; ++i)
            loss[i] += votes[i*stride+q]!=answers[step];
    }
    return std::min_element(loss.begin(),loss.end())-loss.begin();
}

extern "C" int acquire336(int n, const unsigned char* rows, int* order,
                          int remaining, int rounds, int (*ask)(int), int* sizes) {
    return acquire_lazy<false>(n,rows,order,remaining,rounds,ask,sizes,nullptr);
}

extern "C" int acquire337(int n, const unsigned char* rows, int* order,
                          int remaining, int rounds, int (*ask)(int), int* sizes,
                          int* used) {
    return acquire_lazy<true>(n,rows,order,remaining,rounds,ask,sizes,used);
}

extern "C" int acquire338(int n, const unsigned char* rows, int* order,
                          int remaining, int rounds, int (*ask)(int), int* sizes,
                          int* used, int* instruction) {
    return acquire_lazy<true,true>(n,rows,order,remaining,rounds,ask,sizes,used,instruction);
}
