// Independent R177 scalar shortlist enumeration, in canonical order.
#include "check_r367.cpp"
extern "C" int top381(const Byte* keep,const int* trace,Byte* out) {
    assert(graphs.size()==160675);
    array<vector<array<Byte,12>>,37> rows;
    for(size_t i=0;i<graphs.size();i++) if(keep[i]) {
        const auto& g=graphs[i];
        int counts[5][2]={};
        for(int j=0;j<36;j++) counts[g.endpoint[trace[2*j]]][trace[2*j+1]]++;
        for(int mask:g.masks) {
            int loss=0;
            for(int h=0;h<5;h++) loss+=counts[h][1-((mask>>h)&1)];
            if(rows[loss].size()>=1024) continue;
            array<Byte,12> record{};
            record[0]=loss;
            copy(g.t.begin(),g.t.end(),record.begin()+1);
            record[11]=mask;
            rows[loss].push_back(record);
        }
    }
    int n=0;
    for(const auto& bucket:rows) for(const auto& record:bucket) {
        out=copy(record.begin(),record.end(),out);
        if(++n==1024) return n;
    }
    return n;
}
