#include "r339.cpp"

// One group per answer signature on the current, still unanswered batch.
extern "C" int batch340(const unsigned char* rows, int* order, int count,
                         int schedule, int diverse, int (*ask)(int)) {
    // Negative codes reserve a singleton. -2 restricts its vote to ties.
    if ((schedule!=4 && schedule!=12 && schedule!=3 && schedule!=-1 && schedule!=-2) || count<12 || count>511) return -1;
    std::vector<unsigned char> votes(1024*512);
    int loss[1024];
    for (int i=0; i<1024; ++i) {
        auto t = rows+12*i;
        loss[i] = t[0];
        unsigned char h[511] = {};
        for (int q=0; q<511; ++q) {
            if (q) h[q] = t[1+2*h[(q-1)/2]+(q-1)%2];
            votes[512*i+q] = (t[11]>>h[q])&1;
        }
    }
    int width;
    for (int offset=0; offset<12; offset+=width) {
        width = schedule>0 ? schedule : (offset<8 ? 4 : offset==8 ? 3 : 1);
        int best = *std::min_element(loss,loss+1024);
        bool ties = schedule==-2 && offset==11 && std::count(loss,loss+1024,best)>1;
        std::vector<std::vector<int>> groups(1);
        for (int i=0; i<1024; ++i)
            if (loss[i]<=best+int(!ties)) groups[0].push_back(i);
        int questions[12], single[512] = {};
        for (int j=0; j<width; ++j) {
            int gain[512] = {};
            for (const auto& group:groups) {
                if (group.size()<2) continue;
                int yes[512] = {}, total = 0;
                for (int i:group) {
                    int weight = loss[i]==best ? 19 : 1;
                    total += weight;
                    for (int q=0; q<512; ++q) yes[q] += weight*votes[512*i+q];
                }
                for (int q=0; q<512; ++q) gain[q] += yes[q]*(total-yes[q]);
            }
            if (!j) std::copy(gain,gain+512,single);
            int chosen = -1;
            for (int k=0; k<count; ++k) {
                int q = order[k];
                if (q<0) continue;
                if (chosen<0 || gain[q]>gain[order[chosen]] ||
                    (gain[q]==gain[order[chosen]] && single[q]>single[order[chosen]]))
                    chosen = k;
            }
            int q = questions[j] = order[chosen];
            order[chosen] = -1;
            if (diverse && j+1<width) {
                auto n = groups.size();
                for (size_t k=0; k<n; ++k) {
                    auto& g = groups[k];
                    auto mid = std::partition(g.begin(),g.end(),
                        [&](int i){return !votes[i*512+q];});
                    if (mid==g.begin() || mid==g.end()) continue;
                    std::vector<int> ones(mid,g.end());
                    g.erase(mid,g.end());
                    groups.push_back(std::move(ones));
                }
            }
        }
        for (int j=0; j<width; ++j) {
            int q = questions[j], y = ask(q);
            for (int i=0; i<1024; ++i) loss[i] += votes[i*512+q]!=y;
        }
    }
    return std::min_element(loss,loss+1024)-loss;
}
