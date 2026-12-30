// Reuse the exact R184 traversal and ordered buckets in all three modes.
#include "r184.cpp"

static vector<Panel> masks;
static array<int,24> panel;

extern "C" size_t build_panel(const int *words) {
    if(groups.empty() || !masks.empty()) return 0;
    for(int i=0;i<24;i++) if(unsigned(words[i])>=511) return 0;
    copy(words,words+24,panel.begin());
    masks.resize(graphs.size(),Panel{});
    for(size_t j=0;j<graphs.size();j++)
        for(int i=0;i<24;i++)
            masks[j][graphs[j].endpoint[panel[i]]] |= uint32_t(1)<<i;
    return masks.capacity()*sizeof(Panel);
}

extern "C" int decode185(int mode,const int *trace,Byte *out,int *stats) {
    if(groups.empty()) return -2;
    fill(stats,stats+6,0);
    if(mode==0) return run<true>(trace,out,stats);
    if(masks.empty()) return -2;
    for(int i=0;i<24;i++) if(trace[2*i]!=panel[i]) return -2;
    if(mode==1) return run<true,true>(trace,out,stats,masks.data());
    if(mode==2) return run<true,true,true>(trace,out,stats,masks.data());
    return -2;
}
